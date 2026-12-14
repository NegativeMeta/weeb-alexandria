import sqlite3

characters = [
    "kurosaki_ichigo",
    "tsukishiro_yanagi",
    "star_sapphire",
    "lucy_heartfilia",
    "gojo_satoru",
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
print("\n## Related named variant wiki pages")
for site, title, body in db.execute(
    "SELECT site,title,body FROM wiki WHERE lower(title) LIKE '%kurosaki%halloween%' "
    "OR lower(title) LIKE '%tsukishiro%cat%' ORDER BY site,title"
):
    print(f"\n### {site}:{title}\n{body}")
print("\n## Lucy candidate terms appearing literally in wiki text")
for site, title, body in db.execute(
    "SELECT site,title,body FROM wiki WHERE lower(title)='lucy_heartfilia'"
):
    print(site, title, {term: body.lower().count(term) for term in ("tail", "ring", "scar", "blonde")})
    for term in ("tail", "ring", "scar"):
        pos = body.lower().find(term)
        if pos >= 0:
            print(term, repr(body[max(0, pos - 50):pos + 70]))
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
