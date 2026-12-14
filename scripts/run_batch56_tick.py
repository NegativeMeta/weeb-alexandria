#!/usr/bin/env python3
"""Validate all batch 56 seeds and run tick."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"C:\Users\johin\Code_Library\AI\WeebAlexandria")
PYTHON = ROOT / ".venv" / "Scripts" / "python.exe"
WORKER = ROOT / "scripts" / "general_appearance_worker.py"
VALIDATOR = ROOT / "scripts" / "validate_general_appearance_batch.py"

RUN_ID = "492aed731b2e49719f65b06f800ff245"

seeds = [
    "hiei_(kancolle).json",
    "karin_(bunny)_(blue_archive).json",
    "unicorn_(azur_lane).json",
    "yahata_umiri.json",
]

db = str(ROOT / "tag_library.db")
cands = str(ROOT / "data" / "character_appearance.sqlite")
seeds_dir = ROOT / "seeds" / "appearance"

print("=== Step 1: Validate all seeds ===\n")
all_ok = True
for seed_name in seeds:
    seed_path = seeds_dir / seed_name
    print(f"Validating {seed_name}...")
    result = subprocess.run(
        [str(PYTHON), str(VALIDATOR), "--db", db, "--candidates", cands, "--seed", str(seed_path)],
        capture_output=True, text=True, timeout=60,
    )
    print(result.stdout.strip())
    if result.returncode != 0:
        print(f"FAILED: {seed_name}")
        all_ok = False
    else:
        print(f"OK: {seed_name}")
    print()

if not all_ok:
    print("VALIDATION FAILED - not proceeding to tick")
    sys.exit(1)

print("=== Step 2: Run tick ===\n")
result = subprocess.run(
    [str(PYTHON), str(WORKER), "--tick", "--run-id", RUN_ID],
    capture_output=True, text=True, timeout=600,
    cwd=str(ROOT),
)
print(result.stdout)
if result.stderr:
    print("STDERR:", result.stderr[:1000])
print(f"Exit code: {result.returncode}")
sys.exit(result.returncode)
