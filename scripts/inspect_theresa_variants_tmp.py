import sqlite3

variants = [
    "theresa_apocalypse_(valkyrie_pledge)",
    "theresa_apocalypse_(celestial_hymn)",
    "theresa_apocalypse_(sakuno_rondo)",
]
db = sqlite3.connect("file:tag_library.db?mode=ro", uri=True)
for variant in variants:
    print(f"\n## {variant}")
    for site, title, body in db.execute(
        "SELECT site,title,body FROM wiki WHERE lower(title)=lower(?) ORDER BY site",
        (variant,),
    ):
        if site in {"danbooru", "gelbooru", "e621"}:
            print(f"\n### {site}:{title}\n{body}")
db.close()

app = sqlite3.connect("file:data/character_appearance.sqlite?mode=ro", uri=True)
for variant in variants:
    print(f"\n## {variant} candidates")
    for row in app.execute(
        "SELECT facet,canonical_tag,reason FROM appearance_candidates "
        "WHERE character_tag='theresa_apocalypse' AND variant_tag=? "
        "ORDER BY facet,canonical_tag",
        (variant,),
    ):
        print(" | ".join(str(value) for value in row))
app.close()
