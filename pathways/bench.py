#!/usr/bin/env python3
"""
bench.py — ECDSA sign/verify throughput: secp256k1 vs secp521r1 (P-521).

Method: ctypes against the system libcrypto (OpenSSL 3.0.13), legacy EC_KEY
API, same library and same process for both curves, so the comparison is
apples-to-apples at the level of EC arithmetic. ECDSA is measured because it
is what the library exposes for both curves; a BIP-340-style Schnorr scheme
uses the same scalar-multiplication core (one fixed-base multiply to sign,
one double multiply to verify), so the ratio carries over approximately.
Machine: the sandbox VM CPU, named in the output; treat absolute numbers as
indicative, ratios as the result.
"""
import ctypes, time, os, platform

lib = ctypes.CDLL("libcrypto.so.3")
V = ctypes.c_void_p
lib.EC_KEY_new_by_curve_name.restype = V
lib.EC_KEY_generate_key.argtypes = [V]
lib.ECDSA_size.argtypes = [V]
lib.ECDSA_sign.restype = ctypes.c_int
lib.ECDSA_sign.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p,
                           ctypes.POINTER(ctypes.c_uint), V]
lib.ECDSA_verify.restype = ctypes.c_int
lib.ECDSA_verify.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p,
                             ctypes.c_int, V]
lib.EC_KEY_free.argtypes = [V]

CURVES = [(714, "secp256k1"), (716, "secp521r1 (P-521)")]
DIGEST = b"\x42" * 64          # fixed 64-byte digest for both curves
SECONDS_PER_PHASE = 3.0

def bench(nid):
    key = lib.EC_KEY_new_by_curve_name(nid)
    assert key and lib.EC_KEY_generate_key(key) == 1
    maxsig = lib.ECDSA_size(key)
    sig = ctypes.create_string_buffer(maxsig)
    siglen = ctypes.c_uint(0)
    assert lib.ECDSA_sign(0, DIGEST, len(DIGEST), sig, ctypes.byref(siglen), key) == 1
    assert lib.ECDSA_verify(0, DIGEST, len(DIGEST), sig, siglen.value, key) == 1
    sigbytes = siglen.value

    def run(fn):
        n = 0
        t0 = time.perf_counter()
        while time.perf_counter() - t0 < SECONDS_PER_PHASE:
            for _ in range(50):
                fn()
            n += 50
        dt = time.perf_counter() - t0
        return n / dt, dt / n * 1e6

    s_ops, s_us = run(lambda: lib.ECDSA_sign(0, DIGEST, len(DIGEST), sig, ctypes.byref(siglen), key))
    v_ops, v_us = run(lambda: lib.ECDSA_verify(0, DIGEST, len(DIGEST), sig, siglen.value, key))
    lib.EC_KEY_free(key)
    return sigbytes, s_ops, s_us, v_ops, v_us

def cpu_model():
    try:
        for line in open("/proc/cpuinfo"):
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or "unknown"

def main():
    lines = ["# ECDSA benchmark — calculations/bench.py output\n"]
    lines.append(f"CPU: {cpu_model()} (sandbox VM, 1.5 vCPU cgroup share — absolute numbers "
                 "are indicative only; the sign/verify ratios between curves are the result)")
    lines.append("Library: OpenSSL 3.0.13 libcrypto, legacy EC_KEY API via ctypes; "
                 "digest = fixed 64 bytes for both curves; ~3 s per phase.\n")
    lines.append("| curve | ECDSA sig size (DER, this key) | sign ops/s | sign µs | verify ops/s | verify µs |")
    lines.append("|---|---|---|---|---|---|")
    res = {}
    for nid, name in CURVES:
        sb, so, su, vo, vu = bench(nid)
        res[name] = (so, vo)
        lines.append(f"| {name} | {sb} B | {so:,.0f} | {su:,.1f} | {vo:,.0f} | {vu:,.1f} |")
    k = res["secp256k1"]; p = res["secp521r1 (P-521)"]
    lines.append(f"\nRatios (P-521 / secp256k1): sign {p[0]/k[0]:.2f}x the throughput "
                 f"({k[0]/p[0]:.2f}x slower per op); verify {p[1]/k[1]:.2f}x the throughput "
                 f"({k[1]/p[1]:.2f}x slower per op).")
    lines.append("Note: Bitcoin's secp256k1 in production is libsecp256k1, which is faster "
                 "than OpenSSL's generic secp256k1; no equivalent optimised P-521 library "
                 "exists in the Bitcoin stack today, so the deployed gap would be wider "
                 "than this same-library comparison.")
    text = "\n".join(lines) + "\n"
    os.makedirs(os.path.join(os.path.dirname(__file__), "output"), exist_ok=True)
    with open(os.path.join(os.path.dirname(__file__), "output", "bench.md"), "w") as f:
        f.write(text)
    print(text)

if __name__ == "__main__":
    main()
