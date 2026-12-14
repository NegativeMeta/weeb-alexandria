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
print("YAOYOROZU MOMO...")
# The wiki has double space: "pulled back  in"
d = "She has black hair pulled back  in a ponytail, and large breasts. Her hero costume is a red bodysuit with a center opening, exposing her midriff and cleavage"
g = "She has black hair pulled back  in a ponytail, and large breasts. Her hero costume is a red bodysuit with a center opening, exposing her midriff and cleavage"
assert check("danbooru", "yaoyorozu_momo", d), "YM D"
assert check("gelbooru", "yaoyorozu_momo", g), "YM G"
print("  excerpts OK")
ymf = [
    feat("hair", "black_hair", "Black hair", ["danbooru:wiki:yaoyorozu_momo", "gelbooru:wiki:yaoyorozu_momo"]),
    feat("hair_accessory", "hair_pulled_back", "Hair pulled back", ["danbooru:wiki:yaoyorozu_momo", "gelbooru:wiki:yaoyorozu_momo"]),
    feat("hair_accessory", "ponytail", "Ponytail", ["danbooru:wiki:yaoyorozu_momo", "gelbooru:wiki:yaoyorozu_momo"]),
    feat("dress", "bodysuit", "Red bodysuit hero costume with center opening", ["danbooru:wiki:yaoyorozu_momo", "gelbooru:wiki:yaoyorozu_momo"]),
]
seed = {"character_tag": "yaoyorozu_momo", "sources": [src("danbooru", "yaoyorozu_momo", d), src("gelbooru", "yaoyorozu_momo", g)], "profiles": [profile("yaoyorozu_momo", "yaoyorozu_momo", ymf, "Boku no Hero Academia Class 1-A vice president. Quirk: Creation. Black hair in ponytail. Red bodysuit hero costume with center opening exposing midriff and cleavage.")], "conflicts": [], "notes": "Danbooru and Gelbooru wiki reviewed. Hero costume is base appearance."}
p = os.path.join(SEEDS_DIR, "yaoyorozu_momo.json")
with open(p, "w", encoding="utf-8") as f:
    json.dump(seed, f, indent=2, ensure_ascii=False)
print(f"  created: {p}")
