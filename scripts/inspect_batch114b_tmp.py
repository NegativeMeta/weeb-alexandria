from __future__ import annotations

import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANDS = ROOT / "data" / "character_appearance.sqlite"
DB = ROOT / "tag_library.db"

CHARACTERS = [
    "gran_(granblue_fantasy)",
    "sinclair_(project_moon)",
    "mash_kyrielight_(dangerous_beast)",
    "katsuragi_misato",
    "miyafuji_yoshika",
]

con = sqlite3.connect(f"file:{CANDS.as_posix()}?mode=ro", uri=True)
for character in CHARACTERS:
    print("=" * 90)
    print("CHARACTER:", character)
    print("-- observations --")
    for row in con.execute(
        """
        select source_site, source_kind, observed_tag, facet_guess, support_count,
               sample_size, support_ratio
        from appearance_tag_observations
        where character_tag = ?
        order by source_site, facet_guess, support_count desc
        """,
        (character,),
    ):
        print(
            "   ",
            f"{row[0]:<9} {row[1]:<9} {row[2]:<34} facet={row[3]:<16} "
            f"support={row[4]}/{row[5]} ratio={row[6]:.2f}",
        )
    print("-- candidates --")
    for row in con.execute(
        """
        select variant_tag, facet, canonical_tag, score, confidence, status, reason
        from appearance_candidates
        where character_tag = ?
        order by facet, canonical_tag
        """,
        (character,),
    ):
        print(
            "   ",
            f"variant={row[0]:<38} facet={row[1]:<16} tag={row[2]:<30} "
            f"score={row[3]:.2f} conf={row[4]:<6} status={row[5]:<8} reason={row[6]}",
        )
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
