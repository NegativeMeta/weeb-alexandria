#!/usr/bin/env python3
"""Validate all batch 56 seeds."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYTHON = ROOT / ".venv" / "Scripts" / "python.exe"
VALIDATOR = ROOT / "scripts" / "validate_general_appearance_batch.py"

seeds = [
    "hiei_(kancolle).json",
    "karin_(bunny)_(blue_archive).json",
    "unicorn_(azur_lane).json",
    "yahata_umiri.json",
]

db = str(ROOT / "tag_library.db")
cands = str(ROOT / "data" / "character_appearance.sqlite")
seeds_dir = ROOT / "seeds" / "appearance"

all_ok = True
for seed_name in seeds:
    seed_path = seeds_dir / seed_name
    print(f"\n=== Validating {seed_name} ===")
    result = subprocess.run(
        [str(PYTHON), str(VALIDATOR), "--db", db, "--candidates", cands, "--seed", str(seed_path)],
        capture_output=True,
        text=True,
        timeout=60,
    )
    print(result.stdout)
    if result.stderr:
        print("STDERR:", result.stderr[:500])
    if result.returncode != 0:
        print(f"FAILED: {seed_name} (exit {result.returncode})")
        all_ok = False
    else:
        print(f"OK: {seed_name}")

print(f"\n{'='*50}")
print(f"All seeds valid: {all_ok}")
sys.exit(0 if all_ok else 1)
