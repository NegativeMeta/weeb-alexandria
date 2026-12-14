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
print("NIA...")
d = "She has short grey hair with blunt bangs, yellow eyes and cat ears. She wears a yellow bodysuit with white gloves. She usually has small breasts or a flat chest, depending on the artist."
g = "She has short grey hair with blunt bangs, yellow eyes and cat ears. She wears a yellow bodysuit with white gloves. She usually has small breasts or a flat chest, depending on the artist."
assert check("danbooru", "nia_(xenoblade)", d), "NIA D"
assert check("gelbooru", "nia_(xenoblade)", g), "NIA G"
print("  excerpts OK")
nf = [
    feat("hair", "grey_hair", "Short grey hair", ["danbooru:wiki:nia_(xenoblade)", "gelbooru:wiki:nia_(xenoblade)"]),
    feat("hair", "short_hair", "Short hair", ["danbooru:wiki:nia_(xenoblade)", "gelbooru:wiki:nia_(xenoblade)"]),
    feat("hair_accessory", "blunt_bangs", "Blunt bangs", ["danbooru:wiki:nia_(xenoblade)", "gelbooru:wiki:nia_(xenoblade)"]),
    feat("eyes", "yellow_eyes", "Yellow eyes", ["danbooru:wiki:nia_(xenoblade)", "gelbooru:wiki:nia_(xenoblade)"]),
    feat("ears", "cat_ears", "Cat ears", ["danbooru:wiki:nia_(xenoblade)", "gelbooru:wiki:nia_(xenoblade)"]),
    feat("dress", "yellow_bodysuit", "Yellow bodysuit", ["danbooru:wiki:nia_(xenoblade)", "gelbooru:wiki:nia_(xenoblade)"]),
    feat("gloves", "white_gloves", "White gloves", ["danbooru:wiki:nia_(xenoblade)", "gelbooru:wiki:nia_(xenoblade)"]),
    feat("body", "small_breasts", "Usually small breasts or flat chest", ["danbooru:wiki:nia_(xenoblade)", "gelbooru:wiki:nia_(xenoblade)"]),
]
seed = {"character_tag": "nia_(xenoblade)", "sources": [src("danbooru", "nia_(xenoblade)", d), src("gelbooru", "nia_(xenoblade)", g)], "profiles": [profile("nia_(xenoblade)", "nia_(xenoblade)", nf, "Xenoblade Chronicles 2 Driver. Gormotti. Base: yellow bodysuit, white gloves. Blade: Byakko/Dromarch. Flesh Eater Blade / Queen of Agnus variants excluded.")], "conflicts": [], "notes": "Danbooru and Gelbooru wiki reviewed."}
p = os.path.join(SEEDS_DIR, "nia_(xenoblade).json")
with open(p, "w", encoding="utf-8") as f:
    json.dump(seed, f, indent=2, ensure_ascii=False)
print(f"  created: {p}")
