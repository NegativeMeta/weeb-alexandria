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
print("SHIROKO TERROR...")
# Exact text from danbooru (uses wiki links, but we check both raw and stripped)
d = "Shiroko*Terror has longer and messier grey hair that's brighter than Shiroko. Her body is also more developed, being slightly taller and having larger breasts and fuller thighs. Shiroko*Terror wears a pitch black dress with wide sleeves that shows her cleavage and legs, black choker, and a thigh holster worn tightly around her left leg."
g = "her Halo is repairing and glowing"
assert check("danbooru", "shiroko_terror_(blue_archive)", d), "ST D 1"
# If d fails, try with raw:
b_d = get_body("danbooru", "shiroko_terror_(blue_archive)") or ""
if d not in strip_wiki_links(b_d):
    print("  trying raw danbooru...")
    assert d in b_d, f"ST D in raw failed. Looking for: {d[:50]}... in body of len {len(b_d)}"
assert check("gelbooru", "shiroko_terror_(blue_archive)", g), "ST G"
print("  excerpts OK")
stf = [
    feat("hair", "grey_hair", "Longer, messier grey hair, brighter than Shiroko", ["danbooru:wiki:shiroko_terror_(blue_archive)"]),
    feat("hair", "very_long_hair", "Very long, messy hair", ["danbooru:wiki:shiroko_terror_(blue_archive)"]),
    feat("dress", "black_dress", "Pitch black dress with wide sleeves", ["danbooru:wiki:shiroko_terror_(blue_archive)"]),
    feat("neck", "black_choker", "Black choker", ["danbooru:wiki:shiroko_terror_(blue_archive)"]),
    feat("sleeves", "wide_sleeves", "Wide sleeves on black dress", ["danbooru:wiki:shiroko_terror_(blue_archive)"]),
    feat("headwear", "halo", "Halo (repairing, glowing)", ["danbooru:wiki:shiroko_terror_(blue_archive)", "gelbooru:wiki:shiroko_terror_(blue_archive)"]),
]
seed = {"character_tag": "shiroko_terror_(blue_archive)", "sources": [src("danbooru", "shiroko_terror_(blue_archive)", d), src("gelbooru", "shiroko_terror_(blue_archive)", g)], "profiles": [profile("shiroko_terror_(blue_archive)", "shiroko_terror_(blue_archive)", stf, "Blue Archive Shiroko Terror variant. Grown-up version exposed to Chroma. Pitch black dress, wide sleeves, black choker, thigh holster. Halo repairing. Default Shiroko variant excluded.")], "conflicts": [], "notes": "Danbooru wiki primary visual evidence. Gelbooru confirms identity and halo state. Default Shiroko variant excluded."}
p = os.path.join(SEEDS_DIR, "shiroko_terror_(blue_archive).json")
with open(p, "w", encoding="utf-8") as f:
    json.dump(seed, f, indent=2, ensure_ascii=False)
print(f"  created: {p}")
