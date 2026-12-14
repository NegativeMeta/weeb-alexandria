from __future__ import annotations

import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANDS = ROOT / "data" / "general_appearance_candidates.sqlite"
DB = ROOT / "tag_library.db"

CHARACTERS = [
    "gran_(granblue_fantasy)",
    "sinclair_(project_moon)",
    "mash_kyrielight_(dangerous_beast)",
    "katsuragi_misato",
    "miyafuji_yoshika",
]

con = sqlite3.connect(f"file:{CANDS.as_posix()}?mode=ro", uri=True)
print("== candidate tables ==")
for row in con.execute(
    "select name, sql from sqlite_master where type='table' order by name"
):
    print(row[0], "|", (row[1] or "").replace("\n", " ")[:220])
print()

for character in CHARACTERS:
    print("=" * 90)
    print("CHARACTER:", character)
    print("-- observations --")
    for row in con.execute(
        """
        select source_site, source_kind, observed_tag, category, facet, observation_count, notes
        from observations where character_tag = ? order by source_site, observation_count desc
        """,
        (character,),
    ):
        print("   ", " | ".join("" if v is None else str(v) for v in row))
    print("-- candidates --")
    for row in con.execute(
        """
        select source_site, canonical_tag, facet, role, observed_tag, support_count, status
        from candidates where character_tag = ? order by facet, canonical_tag
        """,
        (character,),
    ):
        print("   ", " | ".join("" if v is None else str(v) for v in row))
    print()

con.close()

wiki = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
for character in CHARACTERS:
    print("#" * 90)
    print("WIKI:", character)
    for row in wiki.execute(
        "select site, title, body from wiki where title = ? order by site", (character,)
    ):
        print(f"--- {row[0]} :: {row[1]} ---")
        print(row[2])
        print()
wiki.close()
