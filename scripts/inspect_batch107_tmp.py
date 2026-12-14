import sqlite3

characters = [
    "tokitsukaze_(kancolle)",
    "rowlet",
    "yagami_taichi",
    "gengar",
    "makaino_ririmu",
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
for character in characters:
    print(f"\n## {character} candidates")
    rows = app.execute(
        "SELECT variant_tag,facet,canonical_tag,reason FROM appearance_candidates "
        "WHERE character_tag=? ORDER BY variant_tag,facet,canonical_tag",
        (character,),
    )
    for row in rows:
        print(" | ".join(str(value) for value in row))
app.close()
