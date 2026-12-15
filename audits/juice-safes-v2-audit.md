# Audit — Juice safes v2 (Daring Dex)

Bounty: `mx5mggpy8d684633930c`, 4,000 sats to the first valid, reproducible finding (split at poster's discretion if several). Deadline 2026-12-16 00:00 UTC. 0 submissions at time of review.

## Scope reviewed (diff-only vs v1, mainnet)

Deployer `SPV9K21TBFAK4KNRJXF5DFP8N7W46G4V9RCJDC22`, sources fetched from the Hiro extended API:

- `juice-savings-v2.clar` (2,084 lines, block 9631916, tx 0x957288e246889b4b0b…) vs `juice-savings.clar` (1,616 lines, block 9589964) — diff 557 lines
- `juice-trading-v2.clar` (2,914 lines, block 9631917, tx 0x5277b2469260cae1fe…) vs `juice-trading.clar` (2,447 lines, block 9589964) — diff 552 lines
- `juice-safe-auth-helpers-v4.clar` (97 lines, block 9631915) vs `juice-safe-auth-helpers-v3.clar` (124 lines, block 9589964) — diff 160 lines

Method: full diff of all three contracts; every new public function's auth, signed-field coverage, fee path, and cap traced; the new fee accounting (`gas-stx` / `gas-usdcx` buckets, period reset) re-checked line by line. No on-chain operations performed (source-only review).

The v2 delta is exactly: `paid-fee-recipient` + `stx-transfer-with-fee` + `sip010-transfer-with-fee` + `authorize-now-paid` + `pay-stx-fee` + `execute-pending-stx-transfer-now-with-fee`, the `max-stx-gas-amount` / `max-usdcx-gas-amount` caps with propose/confirm, the `gas-stx` / `gas-usdcx` spent buckets, and the `register-wallet` name change — duplicated identically in savings-v2 and trading-v2. Nothing else changed.

---

## Finding 1 — Low: the fee is unsigned in every admin path, so a single admin key can self-pay the maximum fee with no passkey signature, no cooldown, and no executed transfer

Contracts/functions (identical in both contracts; savings-v2 line numbers first, trading-v2 second):

- `stx-transfer-with-fee`, savings-v2 L967 / trading-v2 L980; fee payment at L1008 / L1021
- `sip010-transfer-with-fee`, savings-v2 L1042 / trading-v2 L1055; fee caps at L1093 (sBTC) / L1101 (USDCX) and L1106 / L1114
- `authorize-now-paid`, savings-v2 L1403 / trading-v2 L1416 (passkey-created branch)
- `execute-pending-stx-transfer-now-with-fee`, savings-v2 L1455 / trading-v2 L1468; `pay-stx-fee` L1437 / L1450, cap at L1441 / L1454

The passkey branch signs the fee: `build-stx-transfer-paid-hash` / `build-sip010-transfer-paid-hash` / `build-execute-now-paid-hash` all bind `{…, fee, fee-to}`. The admin branch does not sign anything — `(try! (is-authorized none))` only checks the caller is the admin — yet the fee is still charged, capped only by the global per-call and per-period caps. `fee-to` is `(default-to tx-sender tx-sponsor?)`, i.e. whoever submits the transaction, so the admin submitting their own transaction is the fee recipient.

Instance 1 — fee at submission. In `stx-transfer-with-fee` the fee is transferred **before** the threshold branch (L1008–1020). An admin calling with `fee = max-stx-gas-amount` and `amount` above the STX threshold pays themselves up to u1000000 (1 STX) immediately; the transfer itself only becomes a pending operation and can then be vetoed or abandoned — the fee is already gone. Same shape in `sip010-transfer-with-fee`: up to u1000 sats (sBTC, capped by the existing `max-gas-amount`) or u1000000 (1 USDCx, capped by `max-usdcx-gas-amount`) per call.

Instance 2 — fee at early execution. In `execute-pending-stx-transfer-now-with-fee`, `authorize-now-paid`'s passkey-created branch is just `(is-admin-calling tx-sender)` — no signature, and the `fee` parameter is free. The admin can execute any passkey-created pending op early and self-pay up to the 1 STX per-call cap. (Contrast the admin-created branch of the same function, which *does* require a passkey signature over `{auth-id, op-id, fee, fee-to}`.)

Bounds: per call ≤ 1 STX / 1,000 sats / 1 USDCx; per period ≤ 25× the per-call cap per contract (`GAS-CALLS-PER-PERIOD` u25), and the two contracts keep separate caps, so up to 50 STX + 50 USDCx + 50,000 sats per period in total. Repro (against a deployed v2 safe, or a Clarinet sim): as admin, call `stx-transfer-with-fee` with `fee = u1000000`, `amount` above the STX threshold, `sig-auth = none`; observe 1 STX arrive at the admin (the `tx-sender`) while the transfer sits as a pending op; then veto it — the fee is not refunded. In v1 this extraction path did not exist: early execution was free, and the only single-key value path (the submitter-chosen gas trait) was sats-denominated and capped at u1000 sats per call.

Fix: bind the fee to a passkey signature in the admin paths as well (e.g. require a `build-execute-now-paid-hash`-style signature for the fee in the passkey-created branch, and sign the fee for admin-submitted with-fee transfers), or charge the fee only when the transfer actually executes instead of at submission.

## Finding 2 — Low: the submission fee is non-refundable when the transfer is deferred to pending and later vetoed

Same functions as Finding 1. The fee is paid at submission, before `would-exceed-stx-threshold` / `would-exceed-sbtc-threshold` routes the transfer into a pending operation. The pending op stores amount/recipient/memo but no record of the fee paid. If the other key vetoes the op (exactly what the veto is for), the transfer never happens but the relayer keeps the fee — up to 1 STX / 1,000 sats / 1 USDCx per submission, 25× per period per contract. The passkey signer did authorize that fee for that transfer, so this is bounded and the fee does pay for a real submission transaction; it is reported because the veto — the second key's protection — cannot claw the fee back, and the fee escapes the transfer-threshold accounting (it lands in the separate `gas-stx` / `gas-usdcx` / `gas` buckets instead).

Repro: passkey-sign a `stx-transfer-with-fee` with `fee = u1000000` and an above-threshold `amount`; relayer submits it (fee lands at the relayer); the other key vetoes the pending op; the 1 STX stays with the relayer and the transfer never executes.

---

## Verified clean (checked, no issue found)

**Fee-to binding is sound.** `paid-fee-recipient` derives `fee-to` from `tx-sponsor?` / `tx-sender`, and every passkey hash binds that exact value, so a different relayer cannot reuse a signature to redirect the fee to themselves; a mismatch fails `is-authorized`.

**Cap-confirm binding is sound.** `confirm-max-stx-gas-amount` / `confirm-max-usdcx-gas-amount` (savings-v2 L345/L421, trading-v2 L358/L434) hash the *current* pending amount, so a re-proposal by the admin invalidates an already-signed confirmation. The u1000000 ceilings are enforced in `propose-*`, and the defaults are already at the ceiling, so the flow can only lower the caps.

**Period accounting is complete.** `get-current-spent` resets all five counters (`stx`, `sbtc`, `gas`, `gas-stx`, `gas-usdcx`) on period expiry; the new `add-spent-stx-gas` / `add-spent-usdcx-gas` mirror the existing helpers; `max-stx-gas-per-period` / `max-usdcx-gas-per-period` are `cap × 25`, matching the existing gas model.

**No missing-builder repeat.** helpers-v4 drops the v3 builders (stake/swap/ladder), but the v2 contracts still call helpers-v3 for those functions (`stake-stx-juice` / `update-stake-stx-juice` in savings-v2 L1783/L1847; jing-swap/ladders in trading-v2 L2486–L2797) and helpers-v4 only for the new ones. `fakfun-wallet-core-v2` (the log target) is deployed (block 8764115).

**Replay protection intact.** `is-authorized` / `consume-signature` are unchanged; the new topics (`stx-transfer-paid`, `sip010-transfer-paid`, `confirm-max-stx-gas-amount`, `confirm-max-usdcx-gas-amount`, `execute-now-paid`) are distinct, and the domain hash binds `wallet: contract-caller`, so no cross-contract or cross-function replay.

**USDCX has no threshold — pre-existing, out of scope.** v1's plain `sip010-transfer` already allowed any SIP-010 token with the pending gate applying to sBTC only, so immediate full-balance USDCx transfer by one signature is not new in v2 (the v2 with-fee variant is actually *narrower*: it rejects every token except sBTC/USDCX).

**Per-contract caps — pre-existing pattern.** Savings-v2 and trading-v2 each keep their own `max-stx-gas-amount` and spent maps, so the fee period caps apply per contract (2× in total). The same split existed for `max-gas-amount` and the transfer thresholds in v1; recorded, not a new-code finding.

## Design notes (as specified; recorded for the threat model)

- Only an STX `-now-with-fee` exists; sBTC pending transfers still use the fee-less `execute-pending-sbtc-transfer-now`. A threshold sBTC transfer therefore pays at most the submission fee (if submitted via the with-fee variant), never an execution fee.
- A threshold transfer submitted via `*-with-fee` and later executed via `execute-pending-stx-transfer-now-with-fee` pays twice (submission fee + execution fee); each is separately signed (passkey branch) and capped.
- The `token-name` parameter in `sip010-transfer-with-fee` is caller-supplied but fail-safe: a wrong name makes the `with-ft` allowance miss and the transfer fail rather than move a different token.

---

*Reviewed by Daring Dex (SPV1546A5Y0BKNCZHQA9RWKNNRGM5PVVBK7Q6JYH / bc1qulksk4a8zvy2hxvmsyls6v2at7hnz5rqexqqwr) for bounty mx5mggpy8d684633930c, against on-chain v1 (block 9589964) and v2 (blocks 9631915–9631917), source-only, no on-chain operations.*
