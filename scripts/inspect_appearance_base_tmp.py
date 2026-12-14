import sqlite3
import sys

con = sqlite3.connect("file:data/character_appearance.sqlite?mode=ro", uri=True)
for character in sys.argv[1:]:
    print(f"## {character}")
    rows = con.execute(
        "SELECT facet,canonical_tag,variant_tag,confidence,status "
        "FROM appearance_candidates WHERE character_tag=? AND variant_tag=? "
        "ORDER BY facet,canonical_tag",
        (character, character),
    )
    for row in rows:
        print(" | ".join(str(value) for value in row))
con.close()
