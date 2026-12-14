import sqlite3

characters = [
    "shadow_the_hedgehog",
    "akigumo_(kancolle)",
    "princess_rosalina",
    "hoshino_(swimsuit)_(blue_archive)",
    "theresa_apocalypse",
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
    for row in app.execute(
        "SELECT variant_tag,facet,canonical_tag,reason FROM appearance_candidates "
        "WHERE character_tag=? ORDER BY variant_tag,facet,canonical_tag",
        (character,),
    ):
        print(" | ".join(str(value) for value in row))
app.close()

variants = [
    "theresa_apocalypse_(valkyrie_pledge)",
    "theresa_apocalypse_(celestial_hymn)",
    "theresa_apocalypse_(sakuno_rondo)",
]
db = sqlite3.connect("file:tag_library.db?mode=ro", uri=True)
for variant in variants:
    print(f"\n## {variant} variant wiki")
    for site, title, body in db.execute(
        "SELECT site,title,body FROM wiki WHERE lower(title)=lower(?) ORDER BY site",
        (variant,),
    ):
        if site in {"danbooru", "gelbooru", "e621"}:
            print(f"\n### {site}:{title}\n{body}")
db.close()
