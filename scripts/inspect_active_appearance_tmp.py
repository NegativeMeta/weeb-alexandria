import json
import sqlite3
import sys

wiki = sqlite3.connect("file:tag_library.db?mode=ro", uri=True)
wiki.row_factory = sqlite3.Row
candidates = sqlite3.connect("file:data/character_appearance.sqlite?mode=ro", uri=True)
candidates.row_factory = sqlite3.Row
for character in sys.argv[1:]:
    print(f"## {character}")
    for row in wiki.execute(
        "SELECT site,title,body FROM wiki WHERE title=? ORDER BY site", (character,)
    ):
        value = dict(row)
        value["body"] = value["body"][:6000]
        print("WIKI " + json.dumps(value, ensure_ascii=False))
    for row in candidates.execute(
        "SELECT facet,canonical_tag,variant_tag,confidence,status "
        "FROM appearance_candidates WHERE character_tag=? ORDER BY variant_tag,facet,canonical_tag",
        (character,),
    ):
        print("CANDIDATE " + json.dumps(dict(row), ensure_ascii=False))
wiki.close()
candidates.close()
