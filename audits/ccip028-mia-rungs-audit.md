# MIA Rungs (CCIP-028) — Security Audit Findings

**Scope:** `contracts/rungs/mia-rung.clar`, `contracts/rungs/mia-rung-dispatch.clar`, `contracts/extensions/ccd015-redemption-book-mia-stx.clar`, `contracts/proposals/ccip028-activate-mia-fair-redemption.clar` at commit `7a934e9` (PR #11). `mia-rung.clar` was diffed against the production source `SPV9K21TBFAK4KNRJXF5DFP8N7W46G4V9RCJDC22.jing-buy-stx-10-v2`. Out of scope per bounty: `pre-exec-mia-rung.clar`, `ccd016`.

**Units:** MIA v2 has 6 decimals (1 MIA = 1,000,000 micro-MIA); asks are uSTX; `par-scaled` is uSTX per micro-MIA × 10^8. "Par-units" below = uSTX worth of 1 MIA at par, used to keep the arithmetic readable. Rung tiers: 250–3750 bps below par (asks 0.975×–0.625× par), each rung capped at 10M MIA (`MAX_MIA`, mia-rung.clar:15; book `MAX_PER_TRANSACTION` 10M MIA, ccd015:65).

---

## Finding 1 — Critical: "Seated" rungs are only shielded from eviction, not guaranteed admission — a full book of sub-rung dust locks every rung out, and the par-fill attack returns in round 2

**Severity:** Critical
**Location:** `contracts/extensions/ccd015-redemption-book-mia-stx.clar` — `place-offer` full-book branch (lines 229–244), `not-rung-offer` (lines 113–119), `MAX_OFFERS` (line 62), `cross-book` cooldown (lines 347–352); `contracts/rungs/mia-rung.clar` — `push-to-market` (lines 654–669), `push` (lines 398–417); `contracts/proposals/ccip028-activate-mia-fair-redemption.clar` — rung pushes at execute (lines 56–65).

### Root cause

The seat fix only changes **who can be evicted**: when the book is full, the eviction candidate set is `filter not-rung-offer book`, so a rung offer already resting can never be refunded out. But **admission** to a full book is unchanged and applies to rungs exactly as to everyone else: the incoming offer must be *strictly better priced than the worst non-rung offer* or the call aborts with `ERR_BOOK_FULL` (u15003). There is no `is-rung` branch in the admission test.

A rung that is not currently resting therefore has no seat. It must outbid the worst direct offer to enter. Since every rung tier (0.625×–0.975× par) is priced above 0.62× par, a book filled with direct offers at 0.62× par admits **no rung at all** — including the deepest tier, rung-3750 at 0.625× par (0.625 ≮ 0.62). `mia-rung`'s `push-to-market` reaches this branch whenever `market-size` is 0 (rung never placed, or fully filled in a previous cross): `place-offer` is called, the book is full, the price test fails, and `push`/`deposit` swallow the error via `is-ok`, leaving the MIA held and unplaced indefinitely.

Two windows make this reachable:

1. **The 1-week cross delay.** `update-par` sets `cross-opens-at = burn-block-height + 1008` (ccd015:190–191). The proposal pushes the 10 rungs in the execute transaction (proposal:56–65), but a rung holding less than the 10,000 MIA minimum at that moment places nothing (`push` requires `held + market-size >= MIN_MARKET`, mia-rung:398–417; the book requires `>= RUNG_MIN_DEPOSIT` = 10k MIA for rungs, ccd015:47,220). That rung is unseated, and attackers have ~1008 burn blocks to fill the book before the first cross.
2. **After any cross that fully fills rung offers.** Fully filled entries leave the book. Refilling the freed slots is permissionless and has no cooldown — the 2-burn-block cooldown (ccd015:347–352) separates cross from cross only; `place-offer`/`cancel-offer` never touch `last-cross-burn`. Attackers can refill to 50 offers inside the cooldown window, before rung depositors re-deposit and re-push.

### Failure scenario (round-2 par fill)

Preconditions: CCIP-028 activated, par set, crossing open. MIA trades below 0.62× par on the market (the premise of the whole redemption book: sellers offer below par).

1. **Round 1.** A cross with a large STX budget fills the rung offers in full (cheapest first). The 10 rung entries leave the book; the rung contracts hold STX proceeds, zero resting MIA.
2. **Refill.** The attacker funds 50 Sybil principals with 100,000 MIA each (the non-rung minimum, ccd015:220; 5M MIA total escrow). Each places 100,000 MIA at ask = 0.62× par value — strictly cheaper per unit than rung-3750 (0.625× par), and `at-or-below-par?` admits it. Freed slots are taken first; any remaining non-rung offers worse than 0.62× par are evicted by the strictly-better test. The book is now 50 dust offers at 0.62× par.
3. **Rungs locked out.** Rung depositors deposit fresh MIA and anyone calls `push` on any rung. `market-size` is 0, so `push-to-market` calls `place-offer` with ask = tier price (0.625×–0.975× par). `len(book) == MAX_OFFERS`, `open` = the 50 dust offers, `worst` = 0.62× par. The admission test `ask_new * amount_worst < ustx_worst * amount_new` fails for every tier. Result: `ERR_BOOK_FULL` (u15003), swallowed by `is-ok` in `push`/`deposit`. No rung can enter while the book stays full, and the book stays full because dust is only removed by fills or cancels — both attacker-controlled.
4. **Atomic par fill.** At `burn-block-height >= last-cross-burn + 2` (the normal state two blocks after round 1), the attacker submits one transaction through a helper contract, signed by a principal that owns one dust offer:
   - `cancel-offer` — frees one slot (49 dust offers remain);
   - `place-offer(u10000000000000, par-value)` — places 10M MIA at exactly par; the book is not full at this instant, so no admission test applies, and the par offer sorts last;
   - the vault's STX is already in the book (or `fuel-fair-book` is called first — ccd016 is out of scope, but the book budget is whatever STX it holds);
   - `cross-book` — delay long past, cooldown satisfied (`place`/`cancel` never updated `last-cross-burn`).
5. **Fill.** `settle-step` fills cheapest first: the 49 dust offers (4.9M MIA for 3.038M par-units), then the attacker's par offer. With a round budget of 8M par-units, the par offer fills **4.962M MIA at par**. Total burned: **9.862M MIA**. Honest counterfactual with rungs seated and supplied: the same budget fills rung-3750 (10M MIA at 0.625× par = 6.25M par-units) and 2.69M MIA of rung-3500 at 0.65× par — **≈12.69M MIA burned**, all of it rung depositors' MIA at their tier prices. The attack burns ≈22% less MIA for the same STX, rung depositors receive nothing, and an attacker who acquired MIA at, say, 0.55× par pockets ≈0.45 × 4.962M ≈ 2.23M par-units of spread on the par leg plus ≈0.07 × 4.9M on the dust leg. The dust MIA that fills is burned, so each round costs the attacker fresh MIA purchases — profitable exactly while MIA trades below par, which is the regime the book exists for. The attacker re-fills the book with dust for the next round; rungs remain locked out as long as the refill lands before a rung re-push (a bot race the attacker is structurally favored to win, since rung re-entry additionally needs fresh deposits ≥10k MIA after the previous fill).

The delay-week variant needs no race at all: a rung under 10k MIA at execute is unseated for the entire 1008-block window, attackers fill the 40–41 open slots at leisure, and that rung is locked out before the first cross ever happens.

### Impact

The seated-rung mechanism — the headline protection of this PR ("a full book never evicts them", PR #11) — does not deliver its stated guarantee. Rungs can be kept out of the book entirely, at a standing cost of 5M MIA of escrowed dust, and the budget can then be captured at par, which is precisely the failure the seats, the 1-week delay, and the 2-block cooldown were built to prevent. The PR itself notes the sim does not cover "seats under a full 50-offer book"; this is that case. No privileged role, oracle manipulation, or timing luck beyond bot-speed refills is required.

### Suggested fix

Make the seat an admission right, not only an eviction shield. In the full-book branch of `place-offer`, if `is-rung owner`, evict the worst non-rung offer unconditionally (the `at-or-below-par?` and minimum checks already ran) and insert the rung offer. Equivalently: cap non-rung offers at `MAX_OFFERS - 10` so 10 slots are always reserved. Either change makes "10 seated rungs" true for entry as well as incumbency.

### Reproduction sketch (stxer)

1. Fork mainnet; deploy book, vault, proposal, dispatch, and the 10 rungs as in `simulations/stxer-mia-rung.mjs`; execute CCIP-028 activation. Deposit ≥10k MIA into each rung and `push` all 10; assert each `get-offer(rung)` is `some`.
2. Fund the book with STX worth ≥8M MIA at par; `cross-book`; assert all rung offers are fully filled (`get-offer(rung)` is `none` for all rungs) — or, for the delay-week variant, skip the cross and instead leave one rung under 10k MIA at execute.
3. From 50 distinct senders, `place-offer(u100000000000, 62% of par value)`; assert `get-offer-count == u50`.
4. Deposit 100k MIA into rung-3750; call `push`. Assert it returns `(ok false)` and a direct `place-offer` from the rung principal would abort `ERR_BOOK_FULL` (u15003); assert `get-offer(rung-3750)` is still `none`. Repeat for rung-250.
5. Advance 2 burn blocks. Deploy a helper contract that sequentially calls `cancel-offer`, `place-offer` (10M MIA at par), and `cross-book`; call it from dust owner #1 with the book funded to 8M par-units. Assert: the transaction succeeds, the par offer fills ≈4.96M MIA, rung MIA burned this round is 0, and `cross-book` is not rejected with `ERR_CROSS_COOLDOWN` (u15013).

---

## Finding 2 — High: Resting rung asks go stale when par moves, and `push()` cannot reprice them — the fork dropped prod's price guard without a replacement

**Severity:** High
**Location:** `contracts/rungs/mia-rung.clar` — `ask-for` (lines 29–40), `push` (lines 398–417), `push-to-market` (lines 654–669); `contracts/extensions/ccd015-redemption-book-mia-stx.clar` — `update-par` (lines 185–201), `change-offer` reprice-only path (lines 265–324), `settle-step` above-par skip (lines 620–677). Fork delta vs `jing-buy-stx-10-v2`: prod's `refresh-guard` / `set-token-x-limit` floor peg, `push-paused`, and escrow cooldown were removed; the market-side moving limit was replaced by a fixed uSTX ask computed once per push.

### Root cause

A rung's book offer carries a **fixed** ask: `ask-for(total)` = par at push time × (1 − bps), double-floored. ccd015 re-checks `at-or-below-par?` at cross time, but nothing keeps the ask equal to the tier price as par moves — and par is designed to move: every cross burns MIA, so `par_after = T / (S − burned)` rises mechanically, and the DAO commits the new par via `update-par`.

The only repricing paths in `mia-rung` are incidental:

- `deposit` → `push-to-market(to-push)` with `to-push > 0` → `change-offer (some to-push) ask-for(total)` reprices the whole offer;
- `withdraw` → `pull-to-held-mia` cancels the offer and the trailing `(is-ok (push))` re-places at the new ask — but only if held MIA remains after the withdrawal;
- `push()` → requires `to-push > 0`; with `held-mia == 0` it returns `(ok false)` and never calls `change-offer`.

There is no public reprice entry point. A keeper calling `push()` on a fully-placed rung after a par move changes nothing. Direct sellers face no such constraint: `change-offer` with `(none)` reprices for free, even below min-deposit (ccd015:292). Prod `jing-buy-stx-10-v2` handled the moving-price problem with `refresh-guard`, which pushed the current floor and spread into the market via `set-token-x-limit`, keeping resting orders pegged; the fork removed it and substituted a snapshot ask.

### Failure scenarios

**Par rises (the normal direction — every burn raises par).** Rung-250 rests 10M MIA at ask = par₀ × 0.975. Crosses burn MIA and the DAO commits par₁ = 1.05 × par₀. A keeper's `push()` is a no-op (held = 0). Anyone calls `cross-book`: `settle-step` fills rung-250 at par₀ × 0.975 = par₁ × 0.9286. Depositors receive **4.76% less STX** than their 250-bps tier promises at current par; the book burns ≈5% more of their MIA per STX. The cross caller can time the cross immediately after `update-par`, before any deposit or withdrawal happens to reprice. This repeats at every par increase; rung depositors systematically donate the par drift to the burn, while direct sellers reprice instantly and keep their spread.

**Par falls (treasury drawdown, MIA issuance growth).** par₁ = 0.95 × par₀ makes rung-250's resting ask = par₁ × 1.026 — above par. `settle-step` skips it on every cross (kept, not filled). `push()` cannot fix it (held = 0). The rung is frozen out of all fills until a depositor deposits more MIA or withdraws in a way that leaves held MIA to re-push. All 10 tiers freeze the same way after a >2.5% par fall (shallow tiers first). The ladder silently stops functioning while direct offers, repriced for free, take the whole budget.

### Impact

Loss of STX proceeds for rung depositors on every par rise (quantified above; unbounded as par drift accumulates between incidental reprices), and complete rung liveness failure on par falls. Both contradict the product spec — rungs selling at "2.5% to 37.5% below par" — because the discount is only true at the instant of the last deposit-driven push.

### Suggested fix

Let `push()` reprice a resting offer even when nothing new is held: if `market-size > 0`, call `change-offer (none) (ask-for (market-size))` (ccd015 already permits reprice-only changes, including below min-deposit). That restores a permissionless keeper path equivalent to prod's `refresh-guard`, with no accounting changes: `change-offer` keeps the same amount and re-sorts.

### Reproduction sketch (stxer)

1. Deploy as in the baseline sim; activate; deposit 10M MIA into rung-250; `push`; record `get-offer(rung-250)` ask = par₀ × 0.975.
2. Simulate a par rise: add STX to the mining treasury (or burn MIA supply) and call `update-par` as DAO so par₁ ≈ 1.05 × par₀. Call rung `push()`; assert it returns `(ok false)` and the resting ask is unchanged.
3. Fund the book and `cross-book`; assert rung-250 fills at the stale ask (proceeds per MIA = par₀ × 0.975, i.e. ≈4.76% under tier at par₁).
4. Par-fall mirror: lower par by 5% via treasury withdrawal + `update-par`; `cross-book`; assert rung-250's offer is skipped (still resting, zero fill) and `push()` still returns `(ok false)`.

---

## Finding 3 — Low: Dispatch `claim`/`withdraw` are all-or-nothing — one rung without a position reverts the whole batch

**Severity:** Low (liveness/UX; no funds at risk)
**Location:** `contracts/rungs/mia-rung-dispatch.clar` — `claim-one` (lines 116–133), `withdraw-one` (lines 136–155), `claim`/`withdraw` (lines 197–220); `contracts/rungs/mia-rung.clar` — `claim` (lines 496–503) asserts `ERR_NO_POSITION`.

`claim-one`/`withdraw-one` propagate each rung's result with `try!`, so listing any rung where the caller holds no position aborts the entire dispatch call — unlike `push-one`, which matches per-rung errors and counts successes. A holder of 3 of 10 tiers who batches all 10 (the natural "claim everything" call) gets a revert and no payouts, and must first discover their exact rung set off-chain. Funds remain claimable per-rung directly, so impact is limited to broken batching. Fix: mirror `push-one` — match each rung's response, sum successes, skip `ERR_NO_POSITION`.

---

## Areas reviewed with no finding

- **Share/index math after partial fills (mia-rung `sync`/`deposit`/`withdraw`/`settle-proceeds`):** `sync` runs before every deposit/withdraw/claim, scales `unfilled-index` by actual/recorded pooled MIA (market-size from `get-offer` plus local balance net of reserves), and credits STX gains to `proceeds-index` over pre-deposit shares; new depositors mint at the post-fill index with `paid-index` set to the current proceeds index, so deposits after a partial fill neither dilute nor free-ride on earlier proceeds. Rescale (`MINT_FLOOR`/`RESCALE`, `carried`, `earned` segments) and epoch roll-tail (`epoch-reserve`, last-claimer sweep in `epoch-payout`) are carried over from prod unchanged in structure; the fork's deltas here are renames (sats→MIA) plus the `MAX_MIA` deposit cap, which correctly bounds `held + market-size + amount` against the book's 10M per-offer ceiling.
- **`pull-to-held-mia` all-or-nothing cancel (fork delta):** prod could partially withdraw from the market; the fork cancels the whole offer and re-pushes the remainder inside the same transaction. The freed slot guarantees re-admission within that transaction (book ≤49 at re-place), and the re-push reprices — no window or loss found, beyond Finding 2's held==0 case.
- **Open, name-checked `initialize`:** `expected-name(bps)` binds bps to the contract name (`mia-rung-<bps>-v1`), so a front-runner can only set the tier the name already fixes; deposits/sync/push all assert initialized. No griefing or mispricing found. (Prod additionally required the ladder owner as caller; dropping that is safe here only because of the name binding — worth keeping in mind if names ever become deployer-chosen.)
- **Dispatch allowlist & custody:** `check-rungs` enforces the 10 canonical rung principals with duplicate rejection; rung entry points key positions to `tx-sender`, so dispatch-routed deposits/withdrawals credit and pay the signing user directly — dispatch never custodies MIA or STX. `deposit` pre-validates that allocations sum exactly to `total` and is atomic across rungs.
- **ccd015 fill math:** frontier partial fill floors `taken`, so the seller never receives less than ask per MIA and the remainder's price stays ≤ original (hence ≤ par and sorted); `cross-book` sets `last-cross-burn` before settling but `ERR_NO_FILL` aborts the transaction, so empty crosses cannot grief the cooldown; eviction refunds the worst non-rung offer atomically with insertion. Cross-multiplied comparisons stay far inside uint128 bounds at `MAX_ASK`/`MAX_PER_TRANSACTION`.
- **Proposal:** `execute` requires both `contract-caller` and `tx-sender` to be base-dao, asserts par is unset (single activation), sets the 100k direct minimum explicitly, and wraps rung pushes in `is-ok` so an uninitialized or empty rung cannot block activation (the unseated-rung consequence is Finding 1, not an activation block).

**Method note:** findings are from source review of the pinned commit `7a934e9` plus a full diff of `mia-rung.clar` against the deployed `jing-buy-stx-10-v2` source; each finding includes a step-by-step trace and a stxer reproduction sketch against the baseline sim (`simulations/stxer-mia-rung.mjs`, 80/80 at the linked run).
