# p256-verdict-matrix

> 🎯 **[Battlefield record](https://correctover-api.pages.dev/battlefield)** — independent, reproducible verification results against upstream projects. Every claim carries its evidence anchor; replay everything, trust nothing.

Independent, replayable implementation-level verdict data for NIST P-256 (secp256r1) cryptographic libraries.

**Context**: In December 2026, Anthropic and OpenAI disclosed that unreleased AI models found weaknesses in the underlying mathematics of some cryptography protecting the internet ([joint statement](https://www.anthropic.com/news/joint-statement-cryptography), 2026-12-05; NSA PQC acceleration advisory, 2026-12-02). No algorithm was officially named; "ECC P-256" is media/ecosystem inference. This repo does **not** claim to reproduce that finding. Instead, it does what independent verifiers can do while official details are withheld: run a **math-weakness-class defense census** against mainstream P-256 implementations and publish the verdict matrix.

## Verdict matrix (2026-12-08)

| Weakness class | py-cryptography 51.0.0 | OpenSSL 3.5.7 | Verdict |
|---|---|---|---|
| Invalid-curve public key (3 pts, x not a QR on P-256) | rejected at construction (ValueError) | n/a (CLI has no standalone construct channel) | defense in place |
| ECDSA s=0 | rejected | rejected (`bad signature`, ecdsa_ossl.c:488) | consistent |
| ECDSA r=0 | rejected | — | consistent |
| ECDSA s=n | rejected | — | consistent |
| ECDSA s=n+1 | rejected | — | consistent |
| **ECDSA high-s (s' = n−s, malleable)** | **accepted** | **accepted (Verified OK)** | **consistently lax** |

**Key observation (A-structural, no attack narrative)**: high-s ECDSA signatures verify on both mainstream implementations. Every message/signature pair therefore has two valid byte encodings (s and n−s) — ECDSA's inherent malleability (same mechanism class as the Bitcoin MTGOX transaction-malleability incident). Any downstream system that keys on raw signature bytes (dedup, ledger, contract checks) can split one signature into two records. Low-s normalization (BIP-62-style) is a *convention*, not a mandate — implementations choosing lax behavior are within spec, which is precisely why independent verdict data matters: the spec permits divergence, so measurement is the only arbiter.

## Assertion grade
All findings: **A-structural** (structural observation). No dynamic exploitation, no attack narrative. Honest boundary: this is a defense census of known math weakness classes, not a reproduction of the undisclosed official finding — the official statement names no algorithm, and we do not guess.

## Replay
```bash
python3 strike.py          # regenerates the full matrix locally
python3 ci/verify.py       # data-lock check: every verdict row re-derived
```
Requires: python3 + `cryptography>=41`, `openssl` CLI. Verified on OpenSSL 3.5.7 / py-cryptography 51.0.0.

## License
MIT (code) · Verdict data CC0 — reuse freely, cite if you can.
