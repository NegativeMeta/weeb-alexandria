import json, os, re, sqlite3
BASE = "C:/Users/johin/Code_Library/AI/WeebAlexandria"
SEEDS_DIR = os.path.join(BASE, "seeds/appearance")
DB_PATH = os.path.join(BASE, "tag_library.db")
def strip_wiki_links(text):
    text = re.sub(r'\[\[([^\]]+)\|([^\]]+)\]\]', r'\2', text)
    text = re.sub(r'\[\[([^\]]+)\]\]', r'\1', text)
    return text
def src(site, key, excerpt):
    return {"id": f"{site}:wiki:{key}", "source_site": site, "source_kind": "wiki", "source_key": key, "source_url": {"danbooru": f"https://danbooru.donmai.us/wiki_pages/{key}.json", "gelbooru": f"https://gelbooru.com/index.php?page=wiki&s=view&id={key}"}[site], "source_tier": 1, "title": key, "excerpt": excerpt, "captured_at": "2026-09-17"}
def profile(ct, vt, features, notes=""):
    return {"appearance_key": f"{ct}::{vt}", "variant_tag": vt, "display_name": "Default appearance", "appearance_kind": "default", "is_default": True, "status": "published", "confidence": "high", "provenance": "danbooru_gelbooru_wiki_reviewed", "notes": notes, "features": features}
def feat(facet, ct_tag, value, refs):
    return {"facet": facet, "canonical_tag": ct_tag, "value": value, "source_refs": refs}
db = sqlite3.connect(DB_PATH)
def get_body(site, title):
    r = db.execute("SELECT body FROM wiki WHERE site=? AND title=?", (site, title)).fetchone()
    return r[0] if r else ""
def check(site, title, excerpt):
    b = get_body(site, title) or ""
    p = strip_wiki_links(b)
    return excerpt in p or excerpt in b
print("YUUBARI...")
d = "She has medium-length dull green hair in a ponytail secured with a teal hair bow, and brown eyes. She wears a dark blue sailor shirt with a light green sailor collar, orange neckerchief, green pleated skirt, black pantyhose, and grey rudder footwear."
g = "She wears a dark blue serafuku with a light green collar, an orange neckerchief tied into a bow, a green skirt and black pantyhose. She has medium-length greenish-grey hair in a ponytail secured with a teal hair bow."
assert check("danbooru", "yuubari_(kancolle)", d), "YU D"
assert check("gelbooru", "yuubari_(kancolle)", g), "YU G"
print("  excerpts OK")
yuf = [
    feat("hair", "green_hair", "Dull green hair (danbooru) / greenish-grey hair (gelbooru)", ["danbooru:wiki:yuubari_(kancolle)", "gelbooru:wiki:yuubari_(kancolle)"]),
    feat("hair", "medium_hair", "Medium-length hair", ["danbooru:wiki:yuubari_(kancolle)", "gelbooru:wiki:yuubari_(kancolle)"]),
    feat("hair_accessory", "ponytail", "Ponytail", ["danbooru:wiki:yuubari_(kancolle)", "gelbooru:wiki:yuubari_(kancolle)"]),
    feat("hair_accessory", "hair_bow", "Teal hair bow", ["danbooru:wiki:yuubari_(kancolle)", "gelbooru:wiki:yuubari_(kancolle)"]),
    feat("eyes", "brown_eyes", "Brown eyes", ["danbooru:wiki:yuubari_(kancolle)"]),
    feat("neck", "green_sailor_collar", "Light green sailor collar (danbooru) / light green collar (gelbooru)", ["danbooru:wiki:yuubari_(kancolle)", "gelbooru:wiki:yuubari_(kancolle)"]),
    feat("neck", "orange_neckerchief", "Orange neckerchief", ["danbooru:wiki:yuubari_(kancolle)", "gelbooru:wiki:yuubari_(kancolle)"]),
    feat("neck", "collar", "Collar (sailor collar)", ["danbooru:wiki:yuubari_(kancolle)"]),
    feat("upper_body", "sailor_shirt", "Sailor shirt (dark blue)", ["danbooru:wiki:yuubari_(kancolle)"]),
    feat("upper_body", "blue_shirt", "Dark blue shirt (danbooru description)", ["danbooru:wiki:yuubari_(kancolle)"]),
    feat("lower_body", "pleated_skirt", "Green pleated skirt (danbooru) / green skirt (gelbooru)", ["danbooru:wiki:yuubari_(kancolle)", "gelbooru:wiki:yuubari_(kancolle)"]),
    feat("legwear", "black_pantyhose", "Black pantyhose", ["danbooru:wiki:yuubari_(kancolle)", "gelbooru:wiki:yuubari_(kancolle)"]),
    feat("footwear", "rudder_footwear", "Grey rudder footwear", ["danbooru:wiki:yuubari_(kancolle)"]),
    feat("footwear", "grey_footwear", "Grey footwear", ["danbooru:wiki:yuubari_(kancolle)"]),
    feat("dress", "serafuku", "Dark blue serafuku (gelbooru description)", ["gelbooru:wiki:yuubari_(kancolle)"]),
    feat("dress", "orange_jumpsuit", "Orange jumpsuit over tank top (anime alternate outfit)", ["danbooru:wiki:yuubari_(kancolle)"]),
    feat("dress", "tank_top", "Tank top under orange jumpsuit (anime alternate outfit)", ["danbooru:wiki:yuubari_(kancolle)"]),
]
seed = {"character_tag": "yuubari_(kancolle)", "sources": [src("danbooru", "yuubari_(kancolle)", d), src("gelbooru", "yuubari_(kancolle)", g)], "profiles": [profile("yuubari_(kancolle)", "yuubari_(kancolle)", yuf, "Kantai Collection personification of Japanese light cruiser Yuubari. Dark blue sailor uniform, green pleated skirt, black pantyhose, grey rudder footwear. Anime alternate: orange jumpsuit over tank top. Hair color note: dull green (danbooru) vs greenish-grey (gelbooru).")], "conflicts": [], "notes": "Danbooru and Gelbooru wiki reviewed. Kai Ni, swimsuit, setsubun, christmas, anime variants excluded."}
p = os.path.join(SEEDS_DIR, "yuubari_(kancolle).json")
with open(p, "w", encoding="utf-8") as f:
    json.dump(seed, f, indent=2, ensure_ascii=False)
print(f"  created: {p}")
