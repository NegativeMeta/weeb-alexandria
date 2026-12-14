import sqlite3, hashlib, json
from pathlib import Path

ROOT = Path("C:/Users/johin/Code_Library/AI/WeebAlexandria")
DB = ROOT / "tag_library.db"
CAND = ROOT / "data" / "character_appearance.sqlite"
SEEDS = ROOT / "seeds" / "appearance"

chars = ['todoroki_shoto','tomioka_giyuu','kamikaze_(kancolle)']

notes = {
 'todoroki_shoto': "Boku no Hero Academia. Two-tone red/white hair, heterochromia (grey/blue eyes), burn scar on face. Quirk: fire (left) and ice (right).",
 'tomioka_giyuu': "Kimetsu no Yaiba Water Pillar. Demon Slayer uniform with gold buttons, two-pattern haori, long black low ponytail.",
 'kamikaze_(kancolle)': "Kantai Collection destroyer. Purple eyes, long reddish-purple hair fading to pink, yellow ribbon. Pink hakama over red kimono, lace-up boots (Meiji schoolgirl style).",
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