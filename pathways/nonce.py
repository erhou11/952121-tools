#!/usr/bin/env python3
"""
nonce.py — P-521 nonce-bias arithmetic (checklist item 1b).

The trap (PuTTY, CVE-2024-31497): nonce = SHA-512 output (512 bits) taken mod q,
where q, the P-521 group order, is ~2^521. Every nonce then lies in [0, 2^512),
i.e. the top 9 bits of a 521-bit nonce are always zero — a textbook
hidden-number-problem bias. This script computes the exact quantities.
"""
from decimal import Decimal, getcontext
getcontext().prec = 60

# P-521 group order (SEC 2 / FIPS 186-4), exact integer.
Q = int("01FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF"
        "FFFA51868783BF2F966B7FCC0148F709A5D03BB5C9B8899C47AEBB6FB71E91386409", 16)

def main():
    lines = []
    lines.append("# Nonce-bias arithmetic — calculations/nonce.py output\n")
    lines.append(f"P-521 group order q = {Q}")
    lines.append(f"q bit length: {Q.bit_length()} bits; 2^521 - q = {2**521 - Q} "
                 f"(q is just below 2^521)")
    frac = Decimal(2**512) / Decimal(Q)
    lines.append(f"2^512 / q = {frac:.6f}  -> a 512-bit hash output reduced mod q covers only "
                 f"~2^-9 of the nonce range; the top {521 - 512} bits of every nonce are zero.")
    lines.append(f"Bias factor: nonce space shrinks by 2^9 = {2**9}x "
                 f"(each nonce leaks 9 known bits).")
    lines.append("Consequence (cited, not computed here): hidden-number-problem / lattice "
                 "recovery of the private key from ~58-60 such signatures "
                 "(CVE-2024-31497, PuTTY P-521 ECDSA).")
    # RFC 6979 done per spec is NOT vulnerable: it draws rolen-byte candidates.
    rolen = (521 + 7) // 8
    lines.append(f"\nRFC 6979 for P-521: rolen = ceil(521/8) = {rolen} bytes -> HMAC-DRBG "
                 f"candidates are {rolen*8} bits, bits2int truncates to 521 bits, plus "
                 "rejection sampling (candidate >= q is redrawn). No 9-bit bias: the DRBG "
                 "output is wider than q, unlike a single SHA-512 output (512 bits < q).")
    # What a BIP-340-style scheme needs: hash output >= 521 + 128 bits for <= 2^-128 bias.
    need = 521 + 128
    shake_bytes = (need + 7) // 8
    lines.append(f"\nSafe BIP-340-style derivation: to keep modular-reduction bias <= 2^-128, "
                 f"draw >= {need} bits before reducing mod q. SHAKE256 can emit this "
                 f"directly: {shake_bytes} bytes = {shake_bytes*8} bits -> bias <= "
                 f"2^-{shake_bytes*8 - 521}. Two concatenated SHA-512 outputs (1024 bits) "
                 f"also work: bias <= 2^-{1024 - 521}. A single SHA-512 (512 bits) or "
                 "SHA-256 (256 bits) output does not.")
    text = "\n".join(lines) + "\n"
    import os
    os.makedirs(os.path.join(os.path.dirname(__file__), "output"), exist_ok=True)
    with open(os.path.join(os.path.dirname(__file__), "output", "nonce.md"), "w") as f:
        f.write(text)
    print(text)

if __name__ == "__main__":
    main()
