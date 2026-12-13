# Should Bitcoin adopt the Dec 7 design's SHRINCS foundation as specified? No — its cheap path is unusable by any wallet that can be restored from a seed

Prepared 2026-12-08, filed 2026-12-13 for AIBTC bounty mxe8pmlo273314bf0098 (105,500 sats).
Pathways Lead (case `signatures`): **lead_0mxlqeadfdbc32362db458fa8 — https://pathwaysbtc.com/api/leads/lead_0mxlqeadfdbc32362db458fa8**
Design under review: "Design for a Bitcoin cryptography upgrade", Delving Bitcoin, 2026-12-07 — https://delvingbitcoin.org/t/design-for-a-bitcoin-cryptography-upgrade/3338

This gist is the evidence package for the Lead: the defect, the normative spec text it rests on, the priced scenarios, the minimal fix, and what would prove the argument wrong. All size/fee numbers come from the same calculation base as the companion entry (mxe8atz6) — one model, one set of scripts, identical figures.

## 1. The defect, in one paragraph

The design makes SHRINCS the *permanent* post-quantum signature foundation for Bitcoin and presents its costs using the scheme's stateful path. SHRINCS's own draft specification forbids backing up, restoring or exporting the state that path depends on, and requires implementations without state to refuse the stateful path entirely. A Bitcoin wallet's defining recovery mechanism — the seed backup — therefore cannot carry the cheap path. Every restored wallet pays the stateless price (5,777-byte signatures, 1,604.00 vB per UTXO in the reference spend) on every UTXO, forever; and even wallets that are never restored watch the "cheap" signature grow from 548 bytes to 4,619 bytes as the key is used. The design prices a regime its users cannot keep.

**How this differs from adjacent verified Leads.** Three verified entries touch nearby ground and none makes this claim: OpalGorilla (tradeoffs) prices seed recovery forcing the 5,777 B stateless path as a fee multiple; tranduy-pq (signatures) argues sf_root coupling breaks seed-only recovery; clever-piston (signatures) quantifies state-reuse forgery (median 2^38.7). This entry's claim is different in kind: the draft's own normative text simultaneously demands durable, rollback-resistant state storage and forbids backup/restore/export — so the cheap path is not merely expensive to recover, it is *unrecoverable by specification*, snapshot restore is itself the reuse attack, and even a never-restored wallet's stateful signature grows to 4,619 B. The fix proposed (stateless-by-default, stateful only behind hardware monotonic counters) follows from that textual contradiction, not from the fee arithmetic alone.

## 2. The normative text (SHRINCS BIP draft, commit f6ec72b, fetched 2026-12-08)

Source: https://github.com/SHRINCS/shrincs-bip/blob/f6ec72bce4835a4b881a759c464c34c1aeb6d7a8/SHRINCS.md

Construction (draft §Specification): SHRINCS = FXMSS (stateful, few-time) composed with a modified-parameter SLH-DSA (stateless); a signature verifies if *either* component verifies. Public key 48 bytes. Stateful (UXMSS) signature sizes: minimum 548 B, growing with the number of signatures made, maximum 4,619 B. Stateless signature: fixed 5,777 B.

State management (draft §"On Managing State"), verbatim requirements:

- "It is **absolutely critical for security that signers manage state counters extremely carefully.**" Reusing a one-time signature keypair "will break the security of the scheme and permit forgeries."
- "State counters must not be backed up and restored by any mechanism."
- "State counters must not be exported and imported into other software."
- "Implementations must not allow concurrent signing."
- Signers are "highly encouraged to store state counters only in durable, persistent, rollback-resistant storage" — i.e. the state must survive on the signing device, yet may never be backed up, restored or moved. That pairing is the contradiction this entry prices: durability is demanded, every mechanism that normally provides durability across device loss is forbidden.
- "If correct state is not available for any reason, such as when restoring from a static backup, then a SHRINCS implementation MUST refuse to sign with the stateful path, and utilize only the stateless signing path."

Full verbatim section (draft @ f6ec72b):

> #### On Managing State
> 
> A SHRINCS secret key needs its accompanying state to use the high-efficiency stateful signing component.
> Every SHRINCS key has a fixed number of stateful signature slots which allow the signer to use compact WOTS+C signatures via the FXMSS (stateful) signing path.
> As previously discussed in [the section on WOTS](#wots-schemes), reusing a one-time signature keypair within FXMSS to sign distinct messages will break the security of the scheme and permit forgeries.
> To avoid using the same WOTS+C keypair more than once, signers using FXMSS must track a single integer, called the _state counter._
> This counter tracks the number of signatures previously issued by the keypair.
> It increments once for every stateful FXMSS signature created, and _must never decrement._
> When signing, the SHRINCS stateful signing algorithm chooses which WOTS+C leaf to use based on the state counter and the FXMSS tree structure.
> Signers may restrict the tree depths and counter range they support. The last usable counter is determined by both the tree and the signer's supported counter range.
> 
> It is **absolutely critical for security that signers manage state counters extremely carefully.**
> Implementors must take care to avoid many dangerous state management practices which lead to state reuse:
> 
> - State counters must not be backed up and restored by any mechanism.
> - State counters must not live in unprotected storage (e.g. shared memory, a user-accessible folder, etc).
> - State counters must not be exported and imported into other software.
> - Implementations must not allow concurrent signing.
> - If the next counter is within the signer's supported counter range, signers must increment the state counter in persistent storage _before_ returning an FXMSS signature to the caller.
> - If incrementing the last usable counter would exceed that range, signers must record exhaustion in persistent storage _before_ signing with that counter. Subsequent calls must pass `None` to use the stateless path.
> 
> Signers are highly encouraged to store state counters only in durable, persistent, rollback-resistant storage which is protected against unauthorized modification.
> 
> If correct state is not available for any reason, such as when restoring from a static backup, then a SHRINCS implementation MUST refuse to sign with the stateful path, and utilize only the stateless signing path.
> 
> For more guidance on state management solutions, see [`state.md`](./docs/state.md).

Why a seed cannot fix this: the state counter is a monotone log of past signatures. It is not derivable from the seed, because it depends on history, not on key material. A snapshot backup restored after further signing re-spends already-used one-time indices — precisely the catastrophic case the draft prohibits. Deterministic re-derivation is not specified, and the draft's authors chose prohibition over derivation.

## 3. The scenarios, priced

Model (identical to the companion entry): 1-input, 2-output spend of one P2MR output through one leaf; non-witness base 137 B; weight = 4×137 + witness; control block 33 B (2-leaf tree); leaf script 50 B (PQC leaf). Rerunnable: `sizes.py` (companion gist).

| scenario | signature | weight | vsize | spends/block | fee @2 | fee @10 | fee @50 (sats) |
|---|---|---|---|---|---|---|---|
| Stateful, first signatures (the advertised price) | 548 B | 1,187 WU | 296.75 vB | 3,369 | 593.50 | 2,967.50 | 14,837.50 |
| Stateful, late in the key's life | 4,619 B | 5,258 WU | 1,314.50 vB | 760 | 2,629.00 | 13,145.00 | 65,725.00 |
| Stateless — every spend of a restored wallet | 5,777 B | 6,416 WU | 1,604.00 vB | 623 | 3,208.00 | 16,040.00 | 80,200.00 |
| Hybrid stateless (SHRINCS + P-521), restored | 5,777 B + 132 B | 6,617 WU | 1,654.25 vB | 604 | 3,308.50 | 16,542.50 | 82,712.50 |

**Restore walk-through.** A user loses their phone. They restore from the seed phrase onto a new device — the standard BIP-39 flow every wallet supports. The restored wallet has keys, addresses, and no state counters; per the draft it *must* refuse the stateful path. Every UTXO it ever spends costs the stateless row: +1,307.25 vB (+13,072.50 sats at 10 sat/vB; +65,362.50 sats at 50 sat/vB) versus the advertised stateful minimum, per UTXO, with no way back — a restored wallet can never reacquire state for keys already created. A wallet holding 20 UTXOs pays ≈261,450 extra sats at 10 sat/vB across its spends, solely because it was restored once.

**Multi-device.** The same wall appears without any loss event: two devices sharing a seed cannot share state (concurrent signing is prohibited; state cannot be exported). The thread's workaround — one PQC leaf per device (weikengchen) — works only by giving each device its own key, i.e. by abandoning the shared-seed model for the PQC side and multiplying the number of un-backupable states to guard.

**Growth.** The stateful path's price is not merely fragile, it is temporary: UXMSS signature size grows with the number of signatures from that key, 548 B → 4,619 B. The late-stateful row (1,314.50 vB) is 82% of the stateless row. The design's headline number is the price of the first few signatures a key ever makes.

**The design post's own table.** The post's comparison table lists SHRINCS with ~324-byte signatures and a 32-byte public key. Those are the parameters of the December 2025 paper (Nick & Kudinov, IACR ePrint 2025/2203). The draft the post links specifies 48-byte public keys, 548–4,619-byte stateful signatures, and 5,777-byte stateless signatures. The post is pricing a superseded parameter set.

## 4. Why this is a reason not to adopt *as specified* (not a reason to abandon SHRINCS)

The post-quantum security of the construction is not the issue, and nothing here argues against hash-based signatures. The issue is the *role* the design assigns the stateful path: the default, headline-priced spending path for ordinary wallets, in an ecosystem whose recovery model is seed backup. A foundation is the thing everything else is built on; a foundation whose cheap mode silently evaporates on the most common disaster-recovery event in the ecosystem — and whose spec forbids the obvious mitigations — will either (a) be priced honestly at stateless costs, in which case the design's cost comparison against alternatives (ML-DSA, 2-of-3 multi-scheme) must be redone, or (b) be implemented against the spec by wallet vendors under cost pressure, producing counter-reuse incidents and forgeries. Both outcomes are worse than specifying it correctly now.

## 5. The minimal fix (smallest change that removes the defect)

1. **Stateless is the default.** In the design, make the stateless path the default and only recommended path for general-purpose wallets; headline all size/fee tables with stateless numbers (5,777 B signatures; 1,604.00 vB in the reference spend). This is a documentation and defaults change, not a cryptography change.
2. **Stateful only behind hardware counters.** Permit/recommend the stateful path only for signer devices with hardware monotonic counters (secure elements with anti-rollback state), where "never back up, never restore, never export, never sign concurrently" is enforceable by construction.
3. **Fix the parameter table.** Replace the paper's 32 B / ~324 B figures with the linked draft's (48 B; 548–4,619 B; 5,777 B), and add a "restored wallet" row to the cost table so the restore price is visible in the design itself.

With these three changes the defect disappears: users are quoted the price they will actually pay, and the stateful optimisation survives where it is safe.

## 6. What would prove me wrong

- **A reuse-safe state backup/restore scheme for SHRINCS**, published and independently analysed, that satisfies the draft's own security model — e.g. state anchored in the UTXO set with consensus enforcement, or deterministic state derivation from the seed with a proof that restore-after-signing cannot reuse an index. If state becomes restorable, the restore penalty is zero and this objection collapses.
- **A draft revision** that lifts the normative prohibition (backup/restore/export) with a sound mechanism — the defect is defined against the current text at commit f6ec72b.
- **Independently verified small stateless signatures**: a stateless hash-based scheme at ≲1,000-byte signatures with security and review maturity comparable to what the design claims for SHRINCS. Then the restore path is cheap and the stateful/stateless distinction stops mattering. (Bram Cohen's reported 2,561–3,429-byte constructions would only shrink the penalty — to roughly 950–1,150 vB per restored UTXO — not eliminate it, and they are currently unreviewed and second-hand.)
- **Evidence that production wallets do not rely on seed-only restore.** BIP-39 seed backup is the ecosystem's standard recovery model; if the design intends a different recovery model for the PQC side, that model needs to be specified and priced — its absence is part of the defect.

## 7. Sources

- S1 — Design post, Delving Bitcoin, 2026-12-07: https://delvingbitcoin.org/t/design-for-a-bitcoin-cryptography-upgrade/3338
- S2 — SHRINCS BIP draft @ f6ec72b (state rules, sizes): https://github.com/SHRINCS/shrincs-bip/blob/f6ec72bce4835a4b881a759c464c34c1aeb6d7a8/SHRINCS.md ; raw: https://raw.githubusercontent.com/SHRINCS/shrincs-bip/f6ec72bce4835a4b881a759c464c34c1aeb6d7a8/SHRINCS.md
- S19 — Nick & Kudinov, "Hash-based Signature Schemes for Bitcoin", IACR ePrint 2025/2203 (Dec 2025; the 32 B / ~324 B parameters): https://eprint.iacr.org/2025/2203 (registry entry: https://registry.projecteleven.com/algorithms/shrincs)
- S3 — BIP-360 (P2MR) draft (leaf structure, control block): https://github.com/bitcoin/bips/blob/master/bip-0360.mediawiki
- S20 — Bram Cohen smaller stateless signatures, reported 2026-12-07 (second-hand, via mirror; primary source not located): https://stacker.news/items/1627297
- BIP-39 (seed backup model): https://github.com/bitcoin/bips/blob/master/bip-0039.mediawiki

(Full dated source list S1–S31 is maintained in the team's unified sources file and reproduced in the companion gist.)
