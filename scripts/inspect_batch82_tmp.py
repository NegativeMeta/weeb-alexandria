import sqlite3

characters = [
    "qiqi_(genshin_impact)",
    "hibiki_(blue_archive)",
    "azusa_(blue_archive)",
    "kirito",
    "higashiyama_kobeni",
]

db = sqlite3.connect("file:tag_library.db?mode=ro", uri=True)
db.row_factory = sqlite3.Row
print("## SOURCE SCHEMA", [r[1] for r in db.execute("PRAGMA table_info(wiki)")])
for character in characters:
    rows = db.execute(
        "SELECT site,title,body FROM wiki WHERE lower(title)=lower(?) ORDER BY site",
        (character,),
    ).fetchall()
    print(f"\n## {character} wiki_rows={len(rows)}")
    for row in rows:
        if row['site'] in {"danbooru", "gelbooru", "e621"}:
            print(f"\n### {row['site']}:{row['title']}\n{row['body']}")
db.close()

app = sqlite3.connect("file:data/character_appearance.sqlite?mode=ro", uri=True)
app.row_factory = sqlite3.Row
print("\n## CANDIDATE SCHEMA", [r[1] for r in app.execute("PRAGMA table_info(appearance_candidates)")])
for character in characters:
    rows = app.execute(
        "SELECT * FROM appearance_candidates WHERE character_tag=? ORDER BY variant_tag,facet,canonical_tag",
        (character,),
    ).fetchall()
    print(f"\n## {character} candidates={len(rows)}")
    for row in rows:
        print(f"{row['variant_tag']} | {row['facet']} | {row['canonical_tag']} | {row['reason']}")
app.close()

selected_variants = {
    "qiqi_(genshin_impact)", "hibiki_(blue_archive)", "azusa_(blue_archive)",
    "kirito", "higashiyama_kobeni",
}
db = sqlite3.connect("file:tag_library.db?mode=ro", uri=True)
print("\n## Selected variant wiki sources")
for site, title, body in db.execute(
    "SELECT site,title,body FROM wiki WHERE site IN ('danbooru','gelbooru','e621') ORDER BY site,title"
):
    normalized = title.lower().replace(" ", "_")
    if normalized in selected_variants:
        print(f"\n### {site}:{title}\n{body}")
db.close()

app = sqlite3.connect("file:data/character_appearance.sqlite?mode=ro", uri=True)
print("\n## Luigi variant candidate counts")
for row in app.execute(
    "SELECT character_tag,variant_tag,count(*) FROM appearance_candidates WHERE character_tag IN ('qiqi_(genshin_impact)','hibiki_(blue_archive)','azusa_(blue_archive)','kirito','higashiyama_kobeni') GROUP BY character_tag,variant_tag ORDER BY character_tag,count(*) DESC,variant_tag"
):
    print(f"{row[0]} | {row[1]} | {row[2]}")
app.close()
