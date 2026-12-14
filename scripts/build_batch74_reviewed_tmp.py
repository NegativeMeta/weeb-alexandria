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


def paragraph(con: sqlite3.Connection, site: str, title: str, marker: str, end_marker: str) -> str:
    text = body(con, site, title)
    start = text.index(marker)
    end = text.index(end_marker, start)
    excerpt = text[start:end].strip()
    if excerpt not in text:
        raise RuntimeError(f"excerpt is not literal source text: {site}:{title}")
    return excerpt


def source(site: str, title: str, excerpt: str) -> dict:
    urls = {
        "danbooru": f"https://danbooru.donmai.us/wiki_pages/{title}.json",
        "gelbooru": f"https://gelbooru.com/index.php?page=wiki&s=view&id={title}",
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

    taiga = "aisaka_taiga"
    taiga_excerpt = paragraph(
        con, "danbooru", taiga,
        "A [[tsundere]] high school student",
        "Often carries around",
    )
    taiga_ref = f"danbooru:wiki:{taiga}"
    seeds.append(("aisaka_taiga.json", {
        "character_tag": taiga,
        "sources": [source("danbooru", taiga, taiga_excerpt)],
        "profiles": [profile(taiga, [
            feature("hair", "brown_hair", "Brown hair", taiga_ref),
            feature("hair", "long_hair", "Long hair", taiga_ref),
            feature("hair", "wavy_hair", "Wavy hair", taiga_ref),
            feature("eyes", "brown_eyes", "Brown eyes", taiga_ref),
            feature("dress", "oohashi_high_school_uniform", "Oohashi High School uniform", taiga_ref),
        ], "Starter profile for the named Oohashi High School look. The source also mentions a black serafuku and legwear in the same paragraph; outfit-specific details are left for separate appearance variants.")],
    }))

    mallow = "mallow_(pokemon)"
    mallow_excerpt = paragraph(
        con, "danbooru", mallow,
        "She has [[dark-skinned female|dark skin]]",
        "\r\n\r\nh4. Appearance",
    )
    mallow_ref = f"danbooru:wiki:{mallow}"
    seeds.append(("mallow_pokemon.json", {
        "character_tag": mallow,
        "sources": [source("danbooru", mallow, mallow_excerpt)],
        "profiles": [profile(mallow, [
            feature("eyes", "green_eyes", "Green eyes", mallow_ref),
            feature("hair", "green_hair", "Green hair", mallow_ref),
            feature("hair", "long_hair", "Long hair", mallow_ref),
            feature("hair_accessory", "swept_bangs", "Swept bangs", mallow_ref),
            feature("hair_accessory", "twintails", "Twin tails", mallow_ref),
            feature("hair_accessory", "pink_flower", "Pink flower on her headband", mallow_ref),
            feature("upper_body", "pink_shirt", "Pink shirt", mallow_ref),
            feature("lower_body", "grey_overalls", "Grey overalls", mallow_ref),
            feature("lower_body", "overall_shorts", "Overall shorts", mallow_ref),
            feature("footwear", "green_shoes", "Green shoes", mallow_ref),
            feature("footwear", "white_shoes", "White shoe panels", mallow_ref),
            feature("footwear", "two_tone_footwear", "Two-tone shoes", mallow_ref),
            feature("footwear", "green_ribbon", "Green ribbons on her shoes", mallow_ref),
        ], "Sun and Moon game design only. Anime and costume appearances are kept for separate variants; the headband color and skin tone have no accepted candidate in this snapshot.")],
    }))

    felicia = "felicia_(darkstalkers)"
    felicia_excerpt = paragraph(
        con, "danbooru", felicia,
        "She has [[big hair|voluminous]]",
        "\r\n\r\nh4. External links",
    )
    felicia_ref = f"danbooru:wiki:{felicia}"
    seeds.append(("felicia_darkstalkers.json", {
        "character_tag": felicia,
        "sources": [source("danbooru", felicia, felicia_excerpt)],
        "profiles": [profile(felicia, [
            feature("species", "cat_girl", "Catgirl design", felicia_ref),
            feature("hair", "big_hair", "Voluminous hair", felicia_ref),
            feature("hair", "blue_hair", "Blue hair", felicia_ref),
            feature("ears", "cat_ears", "Cat ears", felicia_ref),
            feature("tail", "cat_tail", "Cat tail", felicia_ref),
        ], "Base Darkstalkers character design; costume- and game-specific appearances are not merged into this profile.")],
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
