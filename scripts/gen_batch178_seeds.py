import sqlite3, hashlib, json
from pathlib import Path

ROOT = Path("C:/Users/johin/Code_Library/AI/WeebAlexandria")
DB = ROOT / "tag_library.db"
CAND = ROOT / "data" / "character_appearance.sqlite"
SEEDS = ROOT / "seeds" / "appearance"

chars = ['sunday_(honkai:_star_rail)','kotonoha_akane','houshou_marine_(summer)','awa_subaru','mysterious_heroine_x_(fate)']

notes = {
 'sunday_(honkai:_star_rail)': "Honkai: Star Rail. Medium grey/blue hair, yellow eyes, head wings, halo. Grey shirt, long-sleeved white cloak with hood, earrings, black shoes.",
 'kotonoha_akane': "VOICEROID mascot. Pink hair, kansaiben accent.",
 'houshou_marine_(summer)': "Hololive VTuber 3rd gen. Heterochromia (left red, right yellow eyepatch), large breasts, long red hair twintails with red ribbons. Pirate hat, arrow-through-heart logo.",
 'awa_subaru': "Girls Band Cry drummer. Purple eyes, long straight black hair with ahoge, parted blunt bangs, long sidelocks, white hair ribbon on left.",
 'mysterious_heroine_x_(fate)': "Fate/Grand Order Assassin Artoria. Scarf, blue track jacket, shorts, baseball cap (fails to conceal ahoge).",
}

def humanize(tag):
    return tag.replace('_', ' ').title()

def sha256_body(body):
    return hashlib.sha256((body or '').encode('utf-8')).hexdigest()

con = sqlite3.connect(str(DB))
con.row_factory = sqlite3.Row
cand = sqlite3.connect(str(CAND))
cand.row_factory = sqlite3.Row

for char in chars:
    cands = cand.execute(
        "SELECT facet, canonical_tag FROM appearance_candidates WHERE character_tag=? AND variant_tag=? ORDER BY facet, canonical_tag",
        (char, char)
    ).fetchall()
    features = []
    for c in cands:
        features.append({
            "facet": c['facet'],
            "canonical_tag": c['canonical_tag'],
            "value": humanize(c['canonical_tag']),
            "source_refs": []
        })

    sources = []
    source_ids = []
    for site in ['danbooru','gelbooru']:
        row = con.execute("SELECT body FROM wiki WHERE site=? AND title=?", (site, char)).fetchone()
        body = row['body'] if row else None
        if not body:
            continue
        sid = f"{site}:wiki:{char}"
        source_ids.append(sid)
        excerpt = body[:200]
        url = (f"https://danbooru.donmai.us/wiki_pages/{char}.json" if site == 'danbooru'
               else f"https://gelbooru.com/index.php?page=wiki&s=view&id={char}")
        sources.append({
            "id": sid,
            "source_site": site,
            "source_kind": "wiki",
            "source_key": char,
            "source_url": url,
            "source_tier": 1,
            "title": char,
            "excerpt": excerpt,
            "captured_at": "2026-11-05",
            "source_sha256": sha256_body(body),
        })

    for f in features:
        f['source_refs'] = list(source_ids)

    seed = {
        "character_tag": char,
        "sources": sources,
        "profiles": [
            {
                "appearance_key": f"{char}::default",
                "variant_tag": char,
                "display_name": f"{char} default appearance",
                "appearance_kind": "default",
                "is_default": True,
                "status": "published",
                "confidence": "high",
                "provenance": "danbooru_gelbooru_wiki_reviewed",
                "notes": notes[char],
                "features": features,
            }
        ]
    }

    out_path = SEEDS / f"{char}.json"
    out_path.write_text(json.dumps(seed, ensure_ascii=False, indent=2), encoding='utf-8')
    print("wrote", out_path, "features=", len(features))

con.close()
cand.close()