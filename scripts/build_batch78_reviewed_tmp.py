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


def excerpt(con: sqlite3.Connection, site: str, title: str, start_marker: str, end_marker: str | None = None) -> str:
    text = body(con, site, title)
    start = text.index(start_marker)
    end = text.index(end_marker, start) if end_marker else len(text)
    value = text[start:end].strip()
    if not value or value not in text:
        raise RuntimeError(f"excerpt is not literal source text: {site}:{title}")
    return value


def source(site: str, title: str, text: str) -> dict:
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

    shion = "yorigami_shion"
    shion_text = excerpt(con, "danbooru", shion, "Being a Poverty Goddess", "Debt papers cover Shion's clothes")
    shion_ref = f"danbooru:wiki:{shion}"
    seeds.append(("yorigami_shion.json", {
        "character_tag": shion,
        "sources": [source("danbooru", shion, shion_text)],
        "profiles": [profile(shion, [
            feature("hair", "blue_hair", "Blue hair", shion_ref),
            feature("hair", "short_hair", "Short hair in the in-game sprites", shion_ref),
            feature("eyes", "blue_eyes", "Blue eyes", shion_ref),
            feature("hair_accessory", "hair_bow", "Hair bow", shion_ref),
            feature("lower_body", "blue_skirt", "Blue skirt", shion_ref),
            feature("sleeves", "short_sleeves", "Short sleeves", shion_ref),
            feature("jewelry", "bangle", "Gold bangles", shion_ref),
            feature("props", "bowl", "Damaged bowl", shion_ref),
        ], "Uses her in-game sprite as the starter look, which has short hair. Harukawa's long-haired portrait is kept separate; other unsupported visual details are omitted.")],
    }))

    asuna = "yuuki_asuna"
    asuna_text = excerpt(con, "gelbooru", asuna, "Yuuki Asuna is a female character")
    asuna_ref = f"gelbooru:wiki:{asuna}"
    seeds.append(("yuuki_asuna.json", {
        "character_tag": asuna,
        "sources": [source("gelbooru", asuna, asuna_text)],
        "profiles": [profile(asuna, [
            feature("body", "petite", "Petite build", asuna_ref),
        ], "Only the petite build is included because it is the sole accepted visual candidate in this snapshot; the text's black hair and length are not mapped to candidates yet.")],
    }))

    lusamine = "lusamine_(pokemon)"
    lusamine_text = excerpt(
        con, "danbooru", lusamine,
        "She has [[green eyes]]",
        "\r\n\r\nIn the game,",
    )
    lusamine_ref = f"danbooru:wiki:{lusamine}"
    seeds.append(("lusamine_pokemon.json", {
        "character_tag": lusamine,
        "sources": [source("danbooru", lusamine, lusamine_text)],
        "profiles": [profile(lusamine, [
            feature("eyes", "green_eyes", "Green eyes", lusamine_ref),
            feature("hair", "very_long_hair", "Very long hair", lusamine_ref),
            feature("hair", "blonde_hair", "Blonde hair", lusamine_ref),
            feature("hair", "hair_over_one_eye", "Hair worn over one eye", lusamine_ref),
            feature("dress", "short_dress", "Short dress", lusamine_ref),
            feature("dress", "white_dress", "White dress", lusamine_ref),
            feature("dress", "sleeveless_dress", "Sleeveless dress", lusamine_ref),
        ], "Pokémon Sun and Moon default design only; the Nihilego fusion, anime, Masters EX, and costume variants are separate appearances.")],
    }))

    aventurine = "aventurine_(honkai:_star_rail)"
    aventurine_text = excerpt(
        con, "danbooru", aventurine,
        "He is portrayed with [[short hair|short]]",
        "\r\n\r\nh4. Costumes",
    )
    aventurine_ref = f"danbooru:wiki:{aventurine}"
    seeds.append(("aventurine_star_rail.json", {
        "character_tag": aventurine,
        "sources": [source("danbooru", aventurine, aventurine_text)],
        "profiles": [profile(aventurine, [
            feature("hair", "short_hair", "Short hair", aventurine_ref),
            feature("hair", "blonde_hair", "Blonde hair", aventurine_ref),
            feature("eyes", "purple_eyes", "Purple eyes", aventurine_ref),
            feature("upper_body", "collared_shirt", "Collared shirt", aventurine_ref),
            feature("upper_body", "green_shirt", "Green shirt", aventurine_ref),
            feature("jacket", "black_vest", "Black vest", aventurine_ref),
            feature("jacket", "black_jacket", "Black jacket", aventurine_ref),
            feature("jacket", "fur_trimmed_jacket", "Fur-trimmed jacket", aventurine_ref),
            feature("gloves", "black_gloves", "Black gloves", aventurine_ref),
            feature("lower_body", "white_pants", "White pants", aventurine_ref),
            feature("footwear", "black_footwear", "Black shoes", aventurine_ref),
        ], "Default character outfit only. Final Victor, Star Rail Live, collaborations, boss appearances, and Kakavasha are separate looks or characters.")],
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
