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


def excerpt(con: sqlite3.Connection, title: str, start_marker: str, end_marker: str) -> str:
    text = body(con, "danbooru", title)
    start = text.index(start_marker)
    end = text.index(end_marker, start)
    value = text[start:end].strip()
    if not value or value not in text:
        raise RuntimeError(f"excerpt is not literal source text: danbooru:{title}")
    return value


def source(title: str, text: str) -> dict:
    return {
        "id": f"danbooru:wiki:{title}",
        "source_site": "danbooru",
        "source_kind": "wiki",
        "source_key": title,
        "source_url": f"https://danbooru.donmai.us/wiki_pages/{title}.json",
        "source_tier": 1,
        "title": title.replace("_", " ").title(),
        "excerpt": text,
        "captured_at": CAPTURED,
    }


def feature(facet: str, tag: str, value: str, ref: str) -> dict:
    return {"facet": facet, "canonical_tag": tag, "value": value, "source_refs": [ref]}


def profile(character: str, features: list[dict], notes: str) -> dict:
    return {
        "appearance_key": f"{character}::default",
        "variant_tag": character,
        "display_name": "Default appearance",
        "appearance_kind": "default",
        "is_default": True,
        "status": "published",
        "confidence": "high",
        "provenance": "danbooru_gelbooru_wiki_reviewed",
        "notes": notes,
        "features": features,
    }


con = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
try:
    seeds = []

    ange = "ange_katrina"
    ange_text = excerpt(con, ange, "She has [[red hair]]", "She is an [[alchemist]]")
    ange_ref = f"danbooru:wiki:{ange}"
    seeds.append(("ange_katrina.json", {
        "character_tag": ange,
        "sources": [source(ange, ange_text)],
        "profiles": [profile(ange, [
            feature("hair", "red_hair", "Red hair", ange_ref),
            feature("hair_accessory", "hair_intakes", "Hair intakes", ange_ref),
            feature("hair_accessory", "long_bangs", "Long bangs", ange_ref),
            feature("hair_accessory", "crossed_bangs", "Crossed bangs", ange_ref),
            feature("hair", "hair_between_eyes", "Bangs between her eyes", ange_ref),
            feature("eyes", "blue_eyes", "Blue eyes", ange_ref),
            feature("eyes", "purple_eyes", "Purple gradient in her eyes", ange_ref),
            feature("eyes", "gradient_eyes", "Blue-to-purple gradient eyes", ange_ref),
            feature("hair_accessory", "triangle_hair_ornament", "Triangle hair ornament", ange_ref),
        ], "Stable character-design traits only. Costume entries are kept as separate appearance variants; bust depiction and triangle-themed jewelry are not asserted as fixed traits.")],
    }))

    mari = "ohara_mari"
    mari_text = excerpt(con, mari, "She has [[blonde hair]]", "Voiced by")
    mari_ref = f"danbooru:wiki:{mari}"
    seeds.append(("ohara_mari.json", {
        "character_tag": mari,
        "sources": [source(mari, mari_text)],
        "profiles": [profile(mari, [
            feature("hair", "blonde_hair", "Blonde hair", mari_ref),
            feature("hair_accessory", "crown_braid", "Crown braid", mari_ref),
            feature("hair_accessory", "single_hair_ring", "Single hair ring on the left", mari_ref),
        ], "Eye color is described as yellow or green, so no single color is fixed in this base profile. Later series appearances and outfits remain separate variants.")],
    }))

    eliza = "elizabeth_bathory_(fate)"
    eliza_text = excerpt(con, eliza, "She is a small girl with", "In [[rojiura satsuki:")
    eliza_ref = f"danbooru:wiki:{eliza}"
    seeds.append(("elizabeth_bathory_fate.json", {
        "character_tag": eliza,
        "sources": [source(eliza, eliza_text)],
        "profiles": [profile(eliza, [
            feature("hair", "long_hair", "Long hair", eliza_ref),
            feature("hair", "pink_hair", "Pink hair", eliza_ref),
            feature("eyes", "blue_eyes", "Blue eyes", eliza_ref),
            feature("horns", "uneven_horns", "Uneven horns", eliza_ref),
            feature("tail", "dragon_tail", "Dragon tail", eliza_ref),
            feature("ears", "pointy_ears", "Pointed ears", eliza_ref),
            feature("dress", "dress", "Diamond-themed dress", eliza_ref),
            feature("footwear", "high_heel_boots", "High-heeled boots with a single spike", eliza_ref),
        ], "Base Lancer design only. The idol/Second Ascension outfit, other ascensions, Halloween variants, and costumes are separate appearances.")],
    }))

    OUT.mkdir(parents=True, exist_ok=True)
    for name, seed in seeds:
        path = OUT / name
        if path.exists():
            raise FileExistsError(path)
        path.write_text(json.dumps(seed, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(path)
finally:
    con.close()
