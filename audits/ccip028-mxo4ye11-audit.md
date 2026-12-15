# Audit CCIP-028 fixes (mxo4ye11ae4591e192b3) — tested at d843fa2

Scope tested: PR #11 head `d843fa2` (refactor(ccd015): drop the one-time cross delay).
Baseline design notes and README-audit-bounty-mxjgk5iw.md read first; findings below are
not in that table and not in the bounty's "Not paid" list.

## F1 (main): the fuel lock's 3-day notice can be pre-started with 1 uSTX of dust

`note-fuel` starts the 432-block lock on the first reported fuel, and a fuel that lands
while a lock is open "joins it without extending it" (ccd015 `note-fuel`). The amount that
starts the clock has no minimum, and starting it is permissionless in practice:

- STX transfers to the vault are permissionless, and `ccd016.fuel-fair-book` is
  permissionless ("anyone"; it flushes the whole balance and calls `note-fuel(amount)`).
  So anyone can donate `pyth-fee-budget + 1` uSTX to the vault (the budget is set to 0 at
  activation, so 1 uSTX at launch) and call `fuel-fair-book` to start a lock at a
  time of their choosing, 3 days before the real budget is expected.
- When the real fuel lands near the end of that pre-started lock, it joins the lock and
  becomes crossable almost immediately — the 3 days of notice the lock exists to give
  sellers ("sellers get CROSS_DELAY to see the budget and place offers before it is
  spent") collapses to as little as 1 block.
- A competing seller who reacts to the real fuel cannot be filled at that first cross:
  regular offers need `MIN_OFFER_AGE` (2 burn blocks) before `fillable?` is true. A
  pre-aged offer (the attacker's, placed during the dust lock) fills first even at a
  worse price.

This is not the documented "vault fuels about every 2-day batch" cadence: no vault fuel
needs to exist at all — the clock is started by an attacker's 1 uSTX, at a chosen time,
specifically so the real budget gets ~no notice period.

### Executed PoC (Clarinet simnet, repo harness, d843fa2)

`tests/book/poc-mxo.test.ts` added to the repo's book suite; both tests pass:

```
POC fuel-clock cross: (ok {acquired: u100000, spent: u1000})
POC fuel-clock PASS
```

Trace with numbers:

1. Book funded 1 uSTX, `note-fuel(1)` at height T → `get-locked-fuel = u1`,
   unlocks at T+432.
2. Attacker (alice) places offer 100,000 uMIA @ 1,000 uSTX; it ages.
3. Mine 431 burn blocks. Real budget lands: book funded 1,000,000 uSTX,
   `note-fuel(1000000)` → `get-locked-fuel = u1000001` (joined, not extended).
4. Competitor (bob) reacts immediately with a cheaper offer 100,000 uMIA @ 900 uSTX →
   `fillable?(bob) = false` (age < 2).
5. Mine 1 block (T+432): `get-locked-fuel = u0`, bob still not fillable.
6. `cross-book` → `(ok {acquired: u100000, spent: u1000})`: alice's worse-priced
   pre-aged offer is filled in full; bob's cheaper offer is skipped, still seated.

So a 1,000,000 uSTX budget was crossable 1 block after it was reported, and the only
sellers who could take it were those positioned before it existed — exactly what the
3-day lock was added to prevent. Cost to set up: 1 uSTX + two tx fees, ~3 days ahead
(the vault's batch cadence is public/predictable; even without prediction, keeping a
dust lock perpetually open costs 1 uSTX per 432 blocks and caps every real fuel's
notice at whatever remains of the current dust lock).

Suggested fix directions: per-tranche unlock times (a queue of (amount, unlocks-at)),
or extend the lock when a joining fuel is material relative to the locked amount, or a
minimum fuel size for starting a lock. Any of these keeps "repeated small fuels cannot
freeze already-unlocked budget" while restoring notice for the bulk of a budget.

## F2: an evictor can keep its offer unfillable indefinitely (seat griefing)

The evictor lock is keyed to `offer-placed-at`, and `change-offer` rewrites
`offer-placed-at` to the current height on every call — including a same-price change,
which the evictor check explicitly allows. So after evicting the worst offer, the
evictor reprices at the same price once per block: `fillable?` (age >= 2) never turns
true, `evictor-locked?` never expires, and the seat stays occupied by an offer that can
never be crossed, for as long as the evictor pays gas. The evicted seller stays out
(re-entry must beat the new worst offer), and the book effectively runs with 39 regular
seats. This defeats the stated guarantee that the evictor's offer "is fillable for at
least one cross slot before it can be cancelled" — it is fillable for zero cross slots.

Executed PoC (same file, second test, passes): full 40-offer book, maker39 evicts the
worst offer, then same-price `change-offer` + 1 block, six rounds — after every round
`fillable?(maker39) = false` and `evictor-locked?(maker39) = true`, 6 blocks after the
eviction (lock was supposed to end at 4).

Suggested fix: don't reset `offer-placed-at` on a change that doesn't worsen the price
for the book (or track eviction height separately from offer age), so an evictor's
offer becomes fillable at eviction+2 regardless of repricing.

## Checked, no finding

- ccd013 off: activation `set-extension ccd013 false` is atomic with the rest of
  `execute` (try! chain); a failure leaves ccd013 on but also leaves the book
  uninitialized/unpaused-off, so there is no half-activated state. `ccd013.redeem-mia`
  itself doesn't check extension status, but it pays via
  `ccd002-treasury-mia-rewards-v3.withdraw-stx`, which checks
  `is-dao-or-extension` on contract-caller — with ccd013 disabled that fails and the
  whole redeem (including the burn) reverts. No second redemption path found in scope.
- Rung remainder: a sub-10k remainder stays seated at the marginal price; `push`
  won't reprice it until held+market >= MIN_MARKET, but it remains crossable (rungs are
  always fillable) and `withdraw`/`roll-tail` can pull it back via `cancel-offer`
  (rungs are never evictors). No stuck state found.
- `note-fuel` by a non-extension fails (u15000, covered by the repo test); the amount
  is taken from the vault's actual transfer in `fuel-fair-book`. `dao-recall-stx`
  clears the lock and empties the book in the same tx, so no desync there.
- Removing `cross-opens-at`: the first vault fuel after activation is locked by
  `note-fuel`, so activation itself doesn't open an unannounced cross of vault STX
  (subject to F1).
