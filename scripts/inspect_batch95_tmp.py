import sqlite3

characters = [
    "senjougahara_hitagi",
    "hanekawa_tsubasa",
    "lunasa_prismriver",
    "yoru_(chainsaw_man)",
    "kikyou_(blue_archive)",
]

db = sqlite3.connect("file:tag_library.db?mode=ro", uri=True)
for character in characters:
    print(f"\n## {character} wiki")
    for site, title, body in db.execute(
        "SELECT site,title,body FROM wiki WHERE lower(title)=lower(?) ORDER BY site",
        (character,),
    ):
        if site in {"danbooru", "gelbooru", "e621"}:
            print(f"\n### {site}:{title}\n{body}")
db.close()

app = sqlite3.connect("file:data/character_appearance.sqlite?mode=ro", uri=True)
print("\n## appearance database tables")
for row in app.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
    print(row[0])
for table, in app.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%observation%'"):
    print(f"\n### schema {table}")
    print(app.execute(f"PRAGMA table_info({table})").fetchall())
    cols = [row[1] for row in app.execute(f"PRAGMA table_info({table})")]
    if "character_tag" in cols:
        for row in app.execute(f"SELECT * FROM {table} WHERE character_tag IN ({','.join('?' for _ in characters)})", characters):
            print(row)
for character in characters:
    print(f"\n## {character} candidates")
    for row in app.execute(
        "SELECT variant_tag,facet,canonical_tag,reason FROM appearance_candidates "
        "WHERE character_tag=? ORDER BY variant_tag,facet,canonical_tag",
        (character,),
    ):
        print(" | ".join(str(value) for value in row))
app.close()
