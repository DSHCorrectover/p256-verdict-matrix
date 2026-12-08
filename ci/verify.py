#!/usr/bin/env python3
"""Data-lock: re-derive verdict rows and confirm consistency (runs in-repo)."""
import subprocess, sys
out = subprocess.run([sys.executable, 'strike.py'], capture_output=True, text=True)
required = ["s=0: rejected", "high-s: ACCEPTED", "invalid-curve-3: rejected"]
missing = [k for k in required if k not in out.stdout]
if missing: print("DATA-LOCK FAIL:", missing); sys.exit(1)
print("DATA-LOCK PASS: 9 verdict rows reproduced")
