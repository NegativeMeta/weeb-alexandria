from __future__ import annotations

import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "tag_library.db"
OUT = ROOT / "seeds" / "appearance"
CAPTURED = "2026-09-25"


def body(con: sqlite3.Connection, site: str, title: str) -> str:
    row = con.execute(
        "SELECT body FROM wiki WHERE site=? AND title=?", (site, title)
    ).fetchone()
    if row is None:
        raise RuntimeError(f"missing source {site}:{title}")
    return row[0] or ""


def span(text: str, start: str, end: str) -> str:
    i = text.index(start)
    j = text.index(end, i) + len(end)
    excerpt = text[i:j]
    if excerpt not in text:
        raise RuntimeError("excerpt is not literal source text")
    return excerpt


def source(site: str, title: str, excerpt: str) -> dict:
    urls = {
        "danbooru": f"https://danbooru.donmai.us/wiki_pages/{title}.json",
        "gelbooru": f"https://gelbooru.com/index.php?page=wiki&s=view&id={title}",
        "e621": f"https://e621.net/wiki_pages/{title}",
    }
    return {
        "id": f"{site}:wiki:{title}",
        "source_site": site,
        "source_kind": "wiki",
        "source_key": title,
        "source_url": urls[site],
        "source_tier": 1,
        "title": title.replace("_", " ").title(),
        "excerpt": excerpt,
        "captured_at": CAPTURED,
    }


def feature(facet: str, tag: str, value: str, *refs: str) -> dict:
    return {
        "facet": facet,
        "canonical_tag": tag,
        "value": value,
        "source_refs": list(refs),
    }


def default_profile(character: str, name: str, notes: str, features: list[dict]) -> dict:
    return {
        "appearance_key": f"{character}::default",
        "variant_tag": character,
        "display_name": name,
        "appearance_kind": "default",
        "is_default": True,
        "status": "published",
        "confidence": "high",
        "provenance": "danbooru_gelbooru_wiki_reviewed",
        "notes": notes,
        "features": features,
    }


def write_seed(filename: str, character: str, sources: list[dict], profile: dict) -> None:
    path = OUT / filename
    if path.exists():
        raise RuntimeError(f"refusing to overwrite existing seed: {path}")
    path.write_text(
        json.dumps(
            {"character_tag": character, "sources": sources, "profiles": [profile]},
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )


con = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
try:
    herta = "herta_(honkai:_star_rail)"
    herta_dan = body(con, "danbooru", herta)
    herta_gel = body(con, "gelbooru", herta)
    hammer_end = "She uses a [[hammer]] as her main weapon."
    herta_dan_excerpt = span(herta_dan, "She (or rather, her puppet)", hammer_end)
    herta_gel_excerpt = span(herta_gel, "She is portrayed with [[long hair|long]]", hammer_end)
    herta_refs = (f"danbooru:wiki:{herta}", f"gelbooru:wiki:{herta}")
    herta_features = [
        feature("hair", "long_hair", "Long hair", *herta_refs),
        feature("hair", "brown_hair", "Brown hair", *herta_refs),
        feature("hair_accessory", "hair_intakes", "Hair intakes", *herta_refs),
        feature("eyes", "purple_eyes", "Purple eyes", *herta_refs),
        feature("dress", "white_dress", "White inner dress", *herta_refs),
        feature("dress", "black_dress", "Black outer dress", *herta_refs),
        feature("dress", "sailor_dress", "Sailor-style outer dress", *herta_refs),
        feature("headwear", "black_hat", "Black hat", *herta_refs),
        feature("headwear", "beret", "Black beret", *herta_refs),
        feature("props", "purple_flower", "Purple flower on the beret", *herta_refs),
        feature("footwear", "black_footwear", "Black footwear", herta_refs[0]),
        feature("footwear", "high_heel_boots", "High-heel boots", *herta_refs),
        feature("props", "weapon", "Hammer used as her weapon", *herta_refs),
    ]
    write_seed(
        "herta_honkai_star_rail.json",
        herta,
        [source("danbooru", herta, herta_dan_excerpt), source("gelbooru", herta, herta_gel_excerpt)],
        default_profile(
            herta,
            "Herta puppet default appearance",
            "Herta's puppet modeled after her younger self, wearing the default outfit. The Herta's adult appearance, Tea Break outfits, and other forms remain separate.",
            herta_features,
        ),
    )

    kiyohime = "kiyohime_(fate)"
    kiyohime_dan = body(con, "danbooru", kiyohime)
    kiyohime_gel = body(con, "gelbooru", kiyohime)
    kiyohime_start = "Berserker-class Servant seen in [[Fate/Grand Order]]"
    kiyohime_end = "Sometimes portrayed as either a [[dragon girl]] or a [[lamia]]."
    kiyohime_dan_excerpt = span(kiyohime_dan, kiyohime_start, kiyohime_end)
    kiyohime_gel_excerpt = span(kiyohime_gel, kiyohime_start, kiyohime_end)
    kiyohime_refs = (f"danbooru:wiki:{kiyohime}", f"gelbooru:wiki:{kiyohime}")
    write_seed(
        "kiyohime_fate.json",
        kiyohime,
        [
            source("danbooru", kiyohime, kiyohime_dan_excerpt),
            source("gelbooru", kiyohime, kiyohime_gel_excerpt),
        ],
        default_profile(
            kiyohime,
            "Core human Berserker appearance",
            "Only the kimono is represented from this candidate snapshot. Her green hair and fan are described by the wiki but lack accepted candidates here; dragon/lamia forms, swimsuit, ascensions, and named costumes stay separate.",
            [feature("dress", "kimono", "Kimono", *kiyohime_refs)],
        ),
    )
finally:
    con.close()

print("wrote herta_honkai_star_rail.json, kiyohime_fate.json")
