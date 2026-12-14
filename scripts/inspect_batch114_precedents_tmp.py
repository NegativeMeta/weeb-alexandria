from __future__ import annotations

import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "tag_library.db"

TERMS = [
    "short_hair", "brown_hair", "brown_eyes", "blonde_hair", "yellow_eyes",
    "white_shirt", "collared_shirt", "red_necktie", "black_pants", "black_coat",
    "suspenders", "black_gloves", "halberd", "long_hair", "wavy_hair", "purple_hair",
    "parted_bangs", "ponytail", "sidelocks", "black_dress", "cropped_jacket",
    "red_jacket", "black_shoes", "green_socks", "red_hat", "beret", "yellow_tank_top",
    "denim_shorts", "short_shorts", "school_uniform", "school_swimsuit", "tail",
    "crop_top", "uniform", "hat",
]

con = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
print("== existing facet usage per canonical_tag ==")
for term in TERMS:
    rows = con.execute(
        """
        select facet, count(*) from character_appearance_features
        where canonical_tag = ? and status <> 'retired'
        group by facet order by count(*) desc
        """,
        (term,),
    ).fetchall()
    print(f"   {term:<18} {rows if rows else '(sin precedente)'}")

print()
print("== feature schema ==")
for row in con.execute("pragma table_info(character_appearance_features)"):
    print("   ", row)
print()
print("== profile schema ==")
for row in con.execute("pragma table_info(character_appearance_profiles)"):
    print("   ", row)
con.close()
