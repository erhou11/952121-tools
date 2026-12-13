# Testing the Dec 7 Bitcoin cryptography upgrade design (P2MR + SHRINCS + P-521 + Tripwire)

Prepared 2026-12-08, filed 2026-12-13 for AIBTC bounty mxe8atz6715f494bf979 (100,000 sats).
Pathways Lead (case `signatures`): **lead_0mxlqy5fs1baff6929971fefd — https://pathwaysbtc.com/api/leads/lead_0mxlqy5fs1baff6929971fefd**
Design under test: AntoineP et al., "Design for a Bitcoin cryptography upgrade", Delving Bitcoin, 2026-12-07 — https://delvingbitcoin.org/t/design-for-a-bitcoin-cryptography-upgrade/3338
Binding checklist: https://gist.github.com/secret-mars/63c93c2b03cd8709ff7736def3247d31

This gist is deliverable 2 of the bounty: every source (dated, full URLs), the size calculations in rerunnable form, the benchmark output, and an honest verdict. The companion Lead carries the compressed item-by-item findings; the numbers are identical in both (one calculation base).

## 0. Reproduce everything

Three small Python scripts (standard library only, plus system libcrypto for the benchmark) generate every number used:

- `sizes.py` — witness/weight/vsize/capacity/fee tables and limit checks (model and assumptions in its header).
- `nonce.py` — the P-521 nonce-bias arithmetic.
- `bench.py` — ECDSA sign/verify throughput, secp256k1 vs secp521r1, via ctypes against OpenSSL 3.0.13 libcrypto.

Their verbatim outputs are pasted in §1–§3. (Scripts are published alongside this file in the same repository directory.)

## 1. Sizes, weights, fees, capacity, limits (checklist 1a)

Model: 1-input, 2-output spend of one P2MR output through one leaf. Non-witness base = 137 B (version 4, in-count 1, prevout 36, scriptSig-len 1, sequence 4, out-count 1, two 43 B outputs, locktime 4). Weight = 4×137 + witness (incl. 2 B marker/flag at weight 1 each). Assumptions: SHRINCS draft @ commit f6ec72b — pk 48 B, stateful sig 548–4,619 B, stateless sig 5,777 B; P-521 BIP-340-style Schnorr — x-only pk 66 B, sig 132 B (ECDSA DER measured 139 B, §2 note); leaf scripts: ECC 68 B (push 66 B pk + OP_CHECKSIG), PQC 50 B (push 48 B pk + OP_CHECKSIG), hybrid 118 B (push 48 B pk + OP_CHECKSIGVERIFY + push 66 B pk + OP_CHECKSIG); control block = 1 + 32×depth per BIP-360.

### 2-leaf tree (depth 1, control block 33 B)

| spend path | witness stack (element B + prefix B) | witness B | weight (WU) | vsize (vB) | spends/block | fee @2 | fee @10 | fee @50 (sats) | max elem ≤6000 | WU ≤400k |
|---|---|---|---|---|---|---|---|---|---|---|
| P-521 (ECC leaf) | 132+1, 68+1, 33+1 | 237 | 787 | 196.75 | 5,082 | 393.50 | 1,967.50 | 9,837.50 | 132 OK | OK |
| SHRINCS stateful-min (548 B) | 548+3, 50+1, 33+1 | 637 | 1,187 | 296.75 | 3,369 | 593.50 | 2,967.50 | 14,837.50 | 548 OK | OK |
| SHRINCS stateful-max | 4619+3, 50+1, 33+1 | 4708 | 5,258 | 1,314.50 | 760 | 2,629.00 | 13,145.00 | 65,725.00 | 4619 OK | OK |
| SHRINCS stateless | 5777+3, 50+1, 33+1 | 5866 | 6,416 | 1,604.00 | 623 | 3,208.00 | 16,040.00 | 80,200.00 | 5777 OK | OK |
| Hybrid stateful-min | 548+3, 132+1, 118+1, 33+1 | 838 | 1,388 | 347.00 | 2,881 | 694.00 | 3,470.00 | 17,350.00 | 548 OK | OK |
| Hybrid stateful-max | 4619+3, 132+1, 118+1, 33+1 | 4909 | 5,459 | 1,364.75 | 732 | 2,729.50 | 13,647.50 | 68,237.50 | 4619 OK | OK |
| Hybrid stateless | 5777+3, 132+1, 118+1, 33+1 | 6067 | 6,617 | 1,654.25 | 604 | 3,308.50 | 16,542.50 | 82,712.50 | 5777 OK | OK |

### 8-leaf tree (depth 3, control block 97 B)

| spend path | witness stack (element B + prefix B) | witness B | weight (WU) | vsize (vB) | spends/block | fee @2 | fee @10 | fee @50 (sats) | max elem ≤6000 | WU ≤400k |
|---|---|---|---|---|---|---|---|---|---|---|
| P-521 (ECC leaf) | 132+1, 68+1, 97+1 | 301 | 851 | 212.75 | 4,700 | 425.50 | 2,127.50 | 10,637.50 | 132 OK | OK |
| SHRINCS stateful-min (548 B) | 548+3, 50+1, 97+1 | 701 | 1,251 | 312.75 | 3,197 | 625.50 | 3,127.50 | 15,637.50 | 548 OK | OK |
| SHRINCS stateful-max | 4619+3, 50+1, 97+1 | 4772 | 5,322 | 1,330.50 | 751 | 2,661.00 | 13,305.00 | 66,525.00 | 4619 OK | OK |
| SHRINCS stateless | 5777+3, 50+1, 97+1 | 5930 | 6,480 | 1,620.00 | 617 | 3,240.00 | 16,200.00 | 81,000.00 | 5777 OK | OK |
| Hybrid stateful-min | 548+3, 132+1, 118+1, 97+1 | 902 | 1,452 | 363.00 | 2,754 | 726.00 | 3,630.00 | 18,150.00 | 548 OK | OK |
| Hybrid stateful-max | 4619+3, 132+1, 118+1, 97+1 | 4973 | 5,523 | 1,380.75 | 724 | 2,761.50 | 13,807.50 | 69,037.50 | 4619 OK | OK |
| Hybrid stateless | 5777+3, 132+1, 118+1, 97+1 | 6131 | 6,681 | 1,670.25 | 598 | 3,340.50 | 16,702.50 | 83,512.50 | 5777 OK | OK |

### P2TR key-path baseline (same 1-in/2-out shape)

Witness stack 64+1; witness 66 B; weight 616 WU; vsize 154.00 vB; 6,493 spends/block; fees 308.00 / 1,540.00 / 7,700.00 sats at 2/10/50 sat/vB. (The 154.00 vB figure matches the widely used P2TR key-path number, which validates the accounting model.)

### Ratios (vsize, 2-leaf)

- P-521 leaf: 196.75 vB = 1.3× P2TR
- SHRINCS stateful-min: 296.75 vB = 1.9× P2TR
- SHRINCS stateful-max: 1,314.50 vB = 8.5× P2TR
- SHRINCS stateless: 1,604.00 vB = 10.4× P2TR
- Hybrid stateful-min: 347.00 vB = 2.3× P2TR
- Hybrid stateful-max: 1,364.75 vB = 8.9× P2TR
- Hybrid stateless: 1,654.25 vB = 10.7× P2TR

### Limit checks (1a, last bullet)

- **6,000 B stack-element cap** (0xC2 tapscript draft, S21/S22): largest element anywhere is the 5,777 B stateless signature — fits, with 223 B headroom. But note what the cap is: today's tapscript limit is 520 B, under which *even the smallest 548 B stateful signature does not fit*. The 6,000 B cap lives in a separate leaf-version 0xC2 draft (v0.0.1, 2026-04-07, "currently being rewritten", S22). The Dec 7 design therefore depends on a second, unfinished draft for its most basic spend.
- **400,000 WU standard-transaction limit**: largest transaction here is 6,681 WU (hybrid stateless, 8-leaf) = 1.7% of the limit. No change needed.
- **Other standardness**: nothing else in current standardness rules binds at these sizes; the binding constraints are consensus-level (new leaf version, new checksig semantics), not policy.

### Tree-depth sensitivity (supports 1e)

| leaves | depth | control block B | extra witness B vs depth-1 |
|---|---|---|---|
| 1 | 0 | 1 | −32 |
| 2 | 1 | 33 | +0 |
| 4 | 2 | 65 | +32 |
| 8 | 3 | 97 | +64 |
| 16 | 4 | 129 | +96 |
| 32 | 5 | 161 | +128 |
| 64 | 6 | 193 | +160 |

Multi-device (one PQC leaf per device + 1 ECC leaf): leaves = devices + 1 — 3 devices → 4 leaves (depth 2, control 65 B); 7 devices → 8 leaves (97 B); 15 devices → 16 leaves (129 B). Depth is cheap; per-device state is the real cost (§4, item 1e).

## 2. Benchmark output (checklist 1b)

Verbatim output of `bench.py` (ECDSA, because that is what the library exposes for both curves; a BIP-340-style Schnorr scheme uses the same scalar-multiplication core):

```
CPU: AMD EPYC 9D25 126-Core Processor (sandbox VM, 1.5 vCPU cgroup share — absolute
numbers are indicative only; the sign/verify ratios between curves are the result)
Library: OpenSSL 3.0.13 libcrypto, legacy EC_KEY API via ctypes; digest = fixed
64 bytes for both curves; ~3 s per phase.

| curve | ECDSA sig size (DER, this key) | sign ops/s | sign µs | verify ops/s | verify µs |
| secp256k1 | 71 B | 1,288 | 776.2 | 1,888 | 529.7 |
| secp521r1 (P-521) | 139 B | 2,411 | 414.8 | 1,348 | 741.7 |

Ratios (P-521 / secp256k1): sign 1.87x the throughput (0.53x slower per op);
verify 0.71x the throughput (1.40x slower per op).
```

Honest caveats: (i) OpenSSL's secp256k1 is generic code; Bitcoin production uses libsecp256k1, which is substantially faster, while OpenSSL's P-521 uses dedicated NIST-curve arithmetic — so this same-library comparison *flatters* P-521 on signing and the deployed verify gap is wider than 1.40×. (ii) The benchmark machine is a shared VM, not the "named laptop CPU" of the checklist; the CPU and library are named so anyone can rerun it on their own laptop. (iii) Measured P-521 ECDSA DER signature size: 139 B (132 B raw r‖s; Schnorr-style encoding assumed in §1 is 132 B).

## 3. Nonce arithmetic (checklist 1b)

Verbatim output of `nonce.py`:

```
P-521 group order q = 6864797660130609714981900799081393217269435300143305409394463459185543183397655394245057746333217197532963996371363321113864768612440380340372808892707005449
q bit length: 521 bits
2^512 / q = 0.001953 -> a 512-bit hash output reduced mod q covers only ~2^-9 of
the nonce range; the top 9 bits of every nonce are zero.
Bias factor: nonce space shrinks by 2^9 = 512x (each nonce leaks 9 known bits).
Consequence (cited): hidden-number-problem / lattice recovery of the private key
from ~58-60 such signatures (CVE-2024-31497, PuTTY P-521 ECDSA).

RFC 6979 for P-521: rolen = ceil(521/8) = 66 bytes -> HMAC-DRBG candidates are
528 bits, bits2int truncates to 521 bits, plus rejection sampling. No 9-bit bias.

Safe BIP-340-style derivation: draw >= 649 bits before reducing mod q for
<= 2^-128 bias. SHAKE256: 82 bytes = 656 bits -> bias <= 2^-135. Two
concatenated SHA-512 outputs (1024 bits): bias <= 2^-503. A single SHA-512
(512 bits) or SHA-256 (256 bits) output does not suffice.
```

## 4. Expanded notes per checklist item

**1b ports.** BIP-32: the derivation algebra is curve-generic, but BIP-32/SLIP-0010 standardise secp256k1 (and SLIP-0010 adds P-256, ed25519, curve25519 — not P-521, S12), and BIP-32's HMAC-SHA512 tweak is a 512-bit value against a 521-bit order — the same width trap as the nonce issue, raised in-thread by roasbeef (#7). MuSig2: BIP-327 (S26) is written for BIP-340/secp256k1; the protocol ports, the document must be rewritten, including nonce generation at the wider size. FROST: RFC 9591 (S27) defines ciphersuites for Ed25519, Ed448, ristretto255, P-256 and secp256k1 — no P-521 ciphersuite exists. Adaptor signatures: defined relative to BIP-340 Schnorr; they port mechanically once a P-521 Schnorr scheme exists, and not before.

**1b curve origin.** Anthropic's 2026-10-16 result (S6): the NIST prime-curve seeds — P-521's included — are outputs of the C library `lrand48` generator seeded with Unix timestamps between May 1997 and April 1998, recovered via lattice reduction on the truncated outputs; Anthropic itself says this is "not a cryptographic break" and makes backdoors *less* likely. Two honest caveats: the base points of P-224/256/384/521 were *not* explained by the same recipe, and the P-521-specific reconstruction parameters circulating in secondary summaries were not verified against the primary page in this review (marked 待核 in our notes).

**1c code count.** "New code" is counted structurally, not by lines: secp256k1 hybrid — zero new consensus cryptography (libsecp256k1 is in Bitcoin Core's consensus code today, is the most audited curve implementation in the ecosystem, and is supported by existing signing hardware); the work is leaf/opcode wiring only. P-521 hybrid — one new curve implementation for consensus (field arithmetic at 521 bits, point operations), one new signature scheme specification (BIP-340 analogue, incl. the §3 nonce derivation), new test vectors, plus wallet and firmware work downstream. Both hybrids additionally need the SHRINCS verifier, which is common to all PQC leaves.

**1d Tripwire mechanics.** Generation: hash-to-curve (RFC 9380 defines P-521 suites) applied to a nothing-up-my-sleeve string, or try-and-increment on a hash-derived x-coordinate; verification is recomputation by anyone. The epistemic limit: recomputation proves the *procedure* was followed; it cannot prove the generator did not keep a discrete log found by some other means — the guarantee is procedural, not mathematical. Effect of a trip: none automatic. Sipa in-thread (#3): "Tripwire is not intended as a security feature, but to set an unambiguous expectation that EC disabling will happen when the relevant ECC is broken. It isn't expected to trigger; the disabling should be done by the future ecosystem." The design post says the same ("It is not a security mechanism… a game-theoretical mechanism"). So the answer to "what happens to coins in ECC leaves the block after" is: exactly what happened the block before, until a soft fork activates — the trip's product is information and pre-commitment, not enforcement.

**1e products (named, with firmware).** YubiKey 5 (S9): PIV application — ECC P-256/P-384 only (fw 5.7+ adds RSA-3072/4096, Ed25519, X25519; no P-521); OpenPGP application — secp521r1 listed among additional algorithms for fw 5.2+; FIDO2 (S10) — ES256, EdDSA, ES384 (5.6+), no ES512. Ledger (S29, published specifications as republished — not read on ledger.com directly): signature curves are SECP256K1, SECP256R1, Brainpool 256; SECP521R1 appears only in the ECDH list. Trezor: SLIP-0010 (S12) covers no P-521; Safe 7's SLH-DSA-128 use is firmware-signature *verification* in the boardloader (S15). AWS CloudHSM (S11): PKCS#11 key types include secp521r1 — the one clean "yes" for P-521 signing as a service. Thales Luna: P-521 marked supported in a third-party matrix (S30, vendor-documented); for SLH-DSA, the vendor brief (S13) claims FIPS 205 support while the PKI Consortium matrix (S14) marks Luna SLH-DSA unsupported and independent firmware-note tracking finds no SLH-DSA in the 7.9.0/7.10.0 notes. For SHRINCS's non-standard parameter set specifically: no product documentation of any kind was found — an HSM that "supports SLH-DSA" exposes the FIPS 205 parameter sets, and SHRINCS's is not one of them (this is rijndael's #16 question, and the answer is: nothing you can pass it today).

**1f review timeline.** Dec 2025: SHRINCS first published by Jonas Nick and Mikhail Kudinov (Delving Bitcoin; paper "Hash-based Signature Schemes for Bitcoin", IACR ePrint 2025/2203, S19). 2026-08-26: BIP-draft first draft announced for the SHRINCS Working Group (S16), carrying the disclaimer: "Do NOT use in production. SHRINCS is prototype cryptography, still in need of peer review. Formal security proofs are WIP." 2026-11-18: the authors' own 131-page security analysis (S17) — classical security estimated ≈121.4–122.7 bits, resting on three unproven conjectures, explicitly not independently audited. Independent assessment located: PostQuantum.com (S18) — "the composition has not accumulated independent cryptanalysis". No independent audit or peer-reviewed cryptanalysis of the SHRINCS composition was found as of 2026-12-08. Note also a version trap: the Dec 2025 paper's parameter set (32 B pk, 324 B minimum stateful signature) differs from the BIP draft's (48 B pk, 548 B minimum) — all numbers here use the draft the design post links (S2).

**1g interactions.** BIP-360 (S3): the design is a tenant of P2MR and additionally of the 0xC2 stack-limit draft (S21, S22) — two drafts, one of them being rewritten. 2-of-3 multi-scheme (the subject of sibling Pathways cases): diversity at the signature layer hedges a SHRINCS-composition failure; diversity does not hedge a SHA-256 failure, because the P2MR commitment itself is SHA-256 (Lead §1f). secp384k1 (roasbeef, in-thread): a 384-bit order makes 512-bit hashes safe by construction (no §3 trap) and keeps the NIST-hardware story, at the price of the security margin the authors explicitly want. Bram Cohen's smaller stateless signatures (S20): reported second-hand (CryptoBriefing via mirror, 2026-12-07) at 3,429 B for equal signing speed or 2,561 B at ~8× signing computation, from a paper/analysis repo whose primary URL we could not locate and whose math is described by its own presenter as approximate; the 3,605 B figure in circulation has no located source. If a ~2,561–3,429 B stateless signature existed at SHRINCS's review level, the stateless row of §1 falls to roughly 950–1,150 vB — still 6–7× P2TR.

## 5. Sources

Full dated source list with URLs: S1–S31 in the team's unified list (sources.md in the working papers; reproduced in the filed gist). Load-bearing ones for this entry: S1 design post (2026-12-07), S2 SHRINCS draft @f6ec72b, S3 BIP-360, S4/S5 CVE-2024-31497 + PuTTY advisory (2024-04), S6 Anthropic curve origins (2026-10-16), S9/S10 Yubico specs, S11 AWS CloudHSM docs, S12 SLIP-0010, S13/S14 Thales brief vs PKIC matrix, S15 Trezor Safe 7 FAQ, S16 SHRINCS draft announcement (2026-08-26), S17 authors' security-analysis report (2026-11-19), S18 PostQuantum assessment, S19 ePrint 2025/2203 registry entry, S20 Cohen report (2026-12-07), S21/S22 0xC2/CHECKSIGMUX drafts, S23 RFC 6979, S24 FIPS 205, S26 BIP-327, S27 RFC 9591, S28 BIP-340.

## 6. Honest verdict

Same verdict as the Lead (§1g), stated plainly: the design's size and fee arithmetic is sound and its limits fit — with one dependency the design post does not mention, the unfinished 0xC2 stack-limit draft. Its two factual overclaims are the HSM sentence (false for SHRINCS as specified) and the implied maturity of SHRINCS (a months-old composition with no independent cryptanalysis, proposed as the *permanent* foundation on a compressed timeline, by the same post that rejects ML-DSA for the youth of its cryptosystem family). The strongest thread objection is rijndael's (#16), and it holds. My one change: admit SHRINCS + secp256k1 as a hybrid leaf (Specter1's option, #12), which costs nothing in security per §1c and removes the largest avoidable adoption blocker. What I could not verify: Bram Cohen's primary source and the 3,605 B figure; the P-521-specific Anthropic reconstruction parameters; Ledger's specifications on ledger.com itself (read via republication); whether any HSM vendor has SHRINCS support on an unpublicised roadmap.
