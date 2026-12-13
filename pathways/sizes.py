#!/usr/bin/env python3
"""
sizes.py — P2MR (BIP-360-style) spend sizes, weights, fees, capacity, limit checks.

Model: 1-input, 2-output transaction spending one P2MR output through one leaf.
All assumptions are parameters at the top; every number in the write-ups must
come from this script's output (calculations/output/sizes_table.md).

Conventions (BIP-141 weight accounting):
  weight = 4 * (non-witness bytes) + (witness bytes, incl. 2 B marker/flag)
  vsize  = weight / 4
Length prefixes are Bitcoin varints: <253 -> 1 B, <=65535 -> 3 B, else 5 B.
Control block = 1 + 32 * depth bytes (BIP-360, per the bounty checklist).
"""
import math, json, os

# ---------------- parameters (assumption register A1-A6) ----------------
PK_SHRINCS   = 48     # SHRINCS public key, bytes (SHRINCS draft, commit f6ec72b)
SIG_SF_MIN   = 548    # SHRINCS stateful signature, minimum (UXMSS earliest leaves)
SIG_SF_MAX   = 4619   # SHRINCS stateful signature, maximum
SIG_SL       = 5777   # SHRINCS stateless signature, fixed
PK_P521      = 66     # P-521 x-only pubkey (521-bit coordinate = 66 bytes)
SIG_P521     = 132    # P-521 Schnorr-style signature r||s = 66+66
SIG_P2TR     = 64     # BIP-340 Schnorr signature (baseline)

# leaf scripts: push(pubkey) + OP_CHECKSIG etc.
SCRIPT_ECC    = 1 + PK_P521 + 1                                  # 68
SCRIPT_PQC    = 1 + PK_SHRINCS + 1                               # 50
SCRIPT_HYBRID = (1 + PK_SHRINCS) + 1 + (1 + PK_P521) + 1         # 118 (CHECKSIGVERIFY + CHECKSIG)

# non-witness (base) bytes of the whole 1-in/2-out tx
BASE = 4 + 1 + 36 + 1 + 4 + 1 + 43 * 2 + 4                       # = 137
BLOCK_WU_LIMIT   = 4_000_000
STD_TX_WU_LIMIT  = 400_000
STACK_ELEM_LIMIT = 6_000
FEE_RATES = (2, 10, 50)

def varint_len(n: int) -> int:
    return 1 if n < 253 else (3 if n <= 0xFFFF else 5)

def control_block(depth: int) -> int:
    return 1 + 32 * depth

def witness_bytes(stack):
    """stack = list of element sizes; returns (total witness bytes incl. item-count varint, per-element detail)."""
    total = varint_len(len(stack))
    detail = []
    for e in stack:
        p = varint_len(e)
        detail.append((e, p))
        total += p + e
    return total, detail

def tx_metrics(stack):
    wit, detail = witness_bytes(stack)
    weight = 4 * BASE + 2 + wit          # +2 = segwit marker/flag, weight 1 each
    vsize = weight / 4
    return {
        "witness_bytes": wit, "detail": detail, "weight": weight, "vsize": vsize,
        "capacity": BLOCK_WU_LIMIT // weight,
        "fees": {r: vsize * r for r in FEE_RATES},
        "max_element": max(stack),
        "stack_ok": max(stack) <= STACK_ELEM_LIMIT,
        "std_ok": weight <= STD_TX_WU_LIMIT,
    }

ROWS = [
    ("P-521 (ECC leaf)",            lambda cb: [SIG_P521, SCRIPT_ECC, cb]),
    ("SHRINCS stateful-min (548 B)",lambda cb: [SIG_SF_MIN, SCRIPT_PQC, cb]),
    ("SHRINCS stateful-max",        lambda cb: [SIG_SF_MAX, SCRIPT_PQC, cb]),
    ("SHRINCS stateless",           lambda cb: [SIG_SL, SCRIPT_PQC, cb]),
    ("Hybrid stateful-min",         lambda cb: [SIG_SF_MIN, SIG_P521, SCRIPT_HYBRID, cb]),
    ("Hybrid stateful-max",         lambda cb: [SIG_SF_MAX, SIG_P521, SCRIPT_HYBRID, cb]),
    ("Hybrid stateless",            lambda cb: [SIG_SL, SIG_P521, SCRIPT_HYBRID, cb]),
]
TREES = [("2-leaf (depth 1)", 1), ("8-leaf (depth 3)", 3)]

def fmt(x):
    return f"{x:,.2f}" if isinstance(x, float) else f"{x:,}"

def main():
    out = []
    out.append("# Size / weight / fee table — calculations/sizes.py output\n")
    out.append(f"Base (non-witness) bytes: {BASE}; marker/flag 2 B at weight 1 each.\n")
    out.append(f"Scripts: ECC leaf {SCRIPT_ECC} B, PQC leaf {SCRIPT_PQC} B, hybrid leaf {SCRIPT_HYBRID} B. "
               f"SHRINCS pk {PK_SHRINCS} B; P-521 pk {PK_P521} B, sig {SIG_P521} B.\n")

    results = {}
    for tname, depth in TREES:
        cb = control_block(depth)
        out.append(f"\n## {tname} — control block {cb} B\n")
        out.append("| spend path | witness stack (element B + prefix B) | witness B | weight (WU) | vsize (vB) | spends/block | fee @2 | fee @10 | fee @50 (sats) | max elem ≤6000 | WU ≤400k |")
        out.append("|---|---|---|---|---|---|---|---|---|---|---|")
        for rname, mk in ROWS:
            stack = mk(cb)
            m = tx_metrics(stack)
            results[(rname, tname)] = m
            det = ", ".join(f"{e}+{p}" for e, p in m["detail"])
            out.append(f"| {rname} | {det} | {m['witness_bytes']} | {m['weight']:,} | {fmt(m['vsize'])} | "
                       f"{m['capacity']:,} | {fmt(m['fees'][2])} | {fmt(m['fees'][10])} | {fmt(m['fees'][50])} | "
                       f"{m['max_element']} {'OK' if m['stack_ok'] else 'FAIL'} | {'OK' if m['std_ok'] else 'FAIL'} |")
    # P2TR baseline (key path, no script/control block)
    m = tx_metrics([SIG_P2TR])
    results[("P2TR key-path (baseline)", "-")] = m
    det = ", ".join(f"{e}+{p}" for e, p in m["detail"])
    out.append(f"\n## P2TR key-path baseline (1-in, 2-out)\n")
    out.append(f"witness stack: {det}; witness {m['witness_bytes']} B; weight {m['weight']:,} WU; "
               f"vsize {fmt(m['vsize'])} vB; spends/block {m['capacity']:,}; "
               f"fees {fmt(m['fees'][2])} / {fmt(m['fees'][10])} / {fmt(m['fees'][50])} sats @2/10/50 sat/vB.")

    # ratios vs P2TR and vs stateful-min (for 1e / mxe8pmlo, same numbers)
    out.append("\n## Ratios (vsize, 2-leaf tree)\n")
    base_v = results[("P2TR key-path (baseline)", "-")]["vsize"]
    sf_v = results[("SHRINCS stateful-min (548 B)", "2-leaf (depth 1)")]["vsize"]
    for rname, _ in ROWS:
        v = results[(rname, "2-leaf (depth 1)")]["vsize"]
        out.append(f"- {rname}: {fmt(v)} vB = {v/base_v:.1f}x P2TR, {v/sf_v:.2f}x SHRINCS-stateful-min")

    # depth / multi-device sensitivity (checklist 1e): control block growth
    out.append("\n## Tree-depth sensitivity (control block)\n")
    out.append("| leaves | depth | control block B | extra witness B vs depth-1 |")
    out.append("|---|---|---|---|")
    for leaves in (1, 2, 4, 8, 16, 32, 64):
        d = 0 if leaves == 1 else math.ceil(math.log2(leaves))
        out.append(f"| {leaves} | {d} | {control_block(d)} | {control_block(d) - control_block(1):+} |")
    out.append("\nMulti-device (one PQC leaf per device + 1 ECC leaf): leaves = devices + 1; "
               "e.g. 3 devices -> 4 leaves (depth 2, control 65 B); 7 devices -> 8 leaves (depth 3, control 97 B); "
               "15 devices -> 16 leaves (depth 4, control 129 B).")

    text = "\n".join(out) + "\n"
    os.makedirs(os.path.join(os.path.dirname(__file__), "output"), exist_ok=True)
    with open(os.path.join(os.path.dirname(__file__), "output", "sizes_table.md"), "w") as f:
        f.write(text)
    print(text)

if __name__ == "__main__":
    main()
