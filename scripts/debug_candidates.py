#!/usr/bin/env python3
"""Debug: inspect candidates table and rebuild seeds."""
import sqlite3
import json
import os

CANDIDATES_DB = "data/character_appearance.sqlite"

conn = sqlite3.connect(CANDIDATES_DB)
conn.row_factory = sqlite3.Row

print("=== Tables ===")
tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
print([t[0] for t in tables])

print("\n=== All candidate rows ===")
rows = conn.execute("SELECT * FROM appearance_candidates ORDER BY character_tag, variant_tag, facet").fetchall()
for r in rows:
    print(dict(r))

print("\n=== Count by character ===")
for tag in ['hiei_(kancolle)', 'karin_(bunny)_(blue_archive)', 'unicorn_(azur_lane)', 'yahata_umiri']:
    cnt = conn.execute("SELECT COUNT(*) FROM appearance_candidates WHERE character_tag=?", (tag,)).fetchone()[0]
    print(f"{tag}: {cnt}")
