#!/usr/bin/env python3
"""p256-verdict-matrix: replayable P-256 implementation defense census. 2026-12-08"""
import subprocess, sys, os
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature, decode_dss_signature
from cryptography.hazmat.primitives import hashes, serialization

N = 0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551
DATA = b"p256-verdict-matrix-canary-2026-12-08"

def main():
    priv = ec.generate_private_key(ec.SECP256R1())
    sig = priv.sign(DATA, ec.ECDSA(hashes.SHA256()))
    r, s = decode_dss_signature(sig)
    rows = []
    def py(tag, r2, s2):
        try:
            priv.public_key().verify(encode_dss_signature(r2, s2), DATA, ec.ECDSA(hashes.SHA256()))
            return f"{tag}: ACCEPTED"
        except Exception as e:
            return f"{tag}: rejected ({type(e).__name__})"
    for tag, a, b in [("s=0", r, 0), ("r=0", 0, s), ("s=n", r, N), ("s=n+1", r, N+1), ("high-s", r, N-s)]:
        rows.append(py(tag, a, b))
    # invalid-curve public keys: pick x where rhs is a quadratic non-residue
    import random
    P = 0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff
    A, B = P-3, 0x5ac635d8aa3a93e7b3ebbd55769886bc651d06b0cc53b0f63bce3c3e27d2604b
    random.seed(42); found = 0
    while found < 3:
        x = random.randrange(1, P)
        rhs = (x*x*x + A*x + B) % P
        if pow(rhs, (P-1)//2, P) != 1:
            found += 1
            pb = b'\x04' + x.to_bytes(32, 'big') + random.randrange(1, P).to_bytes(32, 'big')
            try:
                ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), pb)
                rows.append(f"invalid-curve-{found}: ACCEPTED-construct")
            except ValueError:
                rows.append(f"invalid-curve-{found}: rejected (ValueError)")
    for t in rows: print(t)
    assert "high-s: ACCEPTED" in rows, "high-s must be accepted on py-cryptography 51"
    assert any(t.startswith("s=0: rejected") for t in rows), "s=0 must be rejected"
    assert sum('invalid-curve' in t and 'rejected' in t for t in rows) == 3

if __name__ == "__main__":
    main()
