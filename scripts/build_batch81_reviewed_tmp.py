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


def excerpt(con: sqlite3.Connection, site: str, title: str, start_marker: str, end_marker: str) -> str:
    text = body(con, site, title)
    start = text.index(start_marker)
    end = text.index(end_marker, start)
    value = text[start:end].strip()
    if not value or value not in text:
        raise RuntimeError(f"excerpt is not literal source text: {site}:{title}")
    return value


def source(site: str, title: str, text: str) -> dict:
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
        "excerpt": text,
        "captured_at": CAPTURED,
    }


def feature(facet: str, tag: str, value: str, *refs: str) -> dict:
    return {"facet": facet, "canonical_tag": tag, "value": value, "source_refs": list(refs)}


def profile(character: str, features: list[dict], notes: str, display_name: str = "Default appearance") -> dict:
    return {
        "appearance_key": f"{character}::default",
        "variant_tag": character,
        "display_name": display_name,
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

    byleth = "byleth_(fire_emblem)"
    byleth_text = excerpt(
        con, "e621", byleth,
        "Byleth is the protagonist",
        "\n\nByleth is very stoic",
    )
    byleth_ref = f"e621:wiki:{byleth}"
    seeds.append(("byleth_fire_emblem.json", {
        "character_tag": byleth,
        "sources": [source("e621", byleth, byleth_text)],
        "profiles": [profile(byleth, [
            feature("eyes", "blue_eyes", "Blue eyes, shared by male and female Byleth", byleth_ref),
        ], "Only one shared trait is recorded. Male/female Byleth designs and Sothis-fused green-haired form remain separate; shared teal hair has no matching accepted candidate in this snapshot.")],
    }))

    marina = "marina_(splatoon)"
    marina_dan = excerpt(
        con, "danbooru", marina,
        "She has [[green eyes|green]]",
        "Her Japanese name comes",
    )
    marina_e = excerpt(
        con, "e621", marina,
        "[b]Hair Color:[/b]",
        "[/section]",
    )
    marina_dan_ref = f"danbooru:wiki:{marina}"
    marina_e_ref = f"e621:wiki:{marina}"
    seeds.append(("marina_splatoon.json", {
        "character_tag": marina,
        "sources": [source("danbooru", marina, marina_dan), source("e621", marina, marina_e)],
        "profiles": [profile(marina, [
            feature("hair", "two_tone_hair", "Plum-brown and teal two-tone hair", marina_e_ref),
            feature("eyes", "cephalopod_eyes", "Cephalopod eyes; sources vary on exact colors", marina_dan_ref),
            feature("face", "mole_under_mouth", "Mole under her mouth", marina_dan_ref),
            feature("jacket", "black_vest", "Black vest", marina_dan_ref),
            feature("jacket", "cropped_vest", "Cropped vest", marina_dan_ref),
            feature("accessories", "oversized_zipper", "Oversized zipper", marina_dan_ref),
            feature("accessories", "zipper_pull_tab", "Oversized zipper pull tab", marina_dan_ref),
            feature("lower_body", "black_shorts", "Black shorts", marina_dan_ref),
            feature("lower_body", "short_shorts", "Short shorts", marina_dan_ref),
            feature("footwear", "black_boots", "Black boots", marina_dan_ref),
            feature("gloves", "black_gloves", "Black fingerless gloves", marina_dan_ref),
            feature("gloves", "fingerless_gloves", "Fingerless gloves", marina_dan_ref),
        ], "Off the Hook default appearance. The source notes a navel piercing, but it has no accepted candidate in this snapshot. Sources vary on whether her eyes and pantyhose are green, aqua, or pink-toned; the profile omits a fixed eye color and legwear color. Other costumes stay separate.")],
    }))

    march = "march_7th_(preservation)_(honkai:_star_rail)"
    march_text = excerpt(
        con, "danbooru", march,
        "Her Preservation outfit consists",
        "\r\n\r\nh4. Appearance",
    )
    march_ref = f"danbooru:wiki:{march}"
    seeds.append(("march7_preservation.json", {
        "character_tag": march,
        "sources": [source("danbooru", march, march_text)],
        "profiles": [profile(march, [
            feature("sleeves", "long_sleeves", "Long sleeves", march_ref),
            feature("upper_body", "white_shirt", "White shirt", march_ref),
            feature("lower_body", "blue_skirt", "Blue skirt", march_ref),
            feature("lower_body", "pleated_skirt", "Pleated skirt", march_ref),
            feature("lower_body", "black_overskirt", "Black overskirt", march_ref),
            feature("jacket", "blue_jacket", "Blue jacket", march_ref),
            feature("jacket", "pink_jacket", "Pink portion of the gradient jacket", march_ref),
            feature("jacket", "gradient_jacket", "Blue-to-pink gradient jacket", march_ref),
            feature("jacket", "off_shoulder_jacket", "Off-shoulder jacket", march_ref),
            feature("jacket", "tied_jacket", "Tied jacket forming an underbust", march_ref),
            feature("neck", "black_choker", "Black choker attached to bra straps", march_ref),
            feature("gloves", "black_gloves", "Black glove on the right hand", march_ref),
            feature("gloves", "archery_shooting_glove", "Archery shooting glove", march_ref),
            feature("accessories", "button_badge", "Green acorn-print button badge", march_ref),
            feature("footwear", "ankle_boots", "Fold-over ankle boots", march_ref),
            feature("footwear", "high_heel_boots", "High-heel boots", march_ref),
            feature("footwear", "black_boots", "Black portion of the boots", march_ref),
            feature("footwear", "blue_boots", "Blue portion of the boots", march_ref),
            feature("footwear", "footwear_flower", "Flowers attached to the boots", march_ref),
        ], "March 7th's initial Preservation outfit only. Other path variants, later forms, and costume variants are separate appearances.", "Preservation outfit")],
    }))

    palutena = "palutena"
    palutena_text = excerpt(
        con, "danbooru", palutena,
        "As of [[Kid Icarus Uprising]]",
        "In terms of body shape",
    )
    palutena_ref = f"danbooru:wiki:{palutena}"
    seeds.append(("palutena.json", {
        "character_tag": palutena,
        "sources": [source("danbooru", palutena, palutena_text)],
        "profiles": [profile(palutena, [
            feature("dress", "strapless_dress", "Strapless dress with a left-side slit", palutena_ref),
            feature("jewelry", "pendant", "Gold pendant on a chiton", palutena_ref),
            feature("accessories", "multiple_belts", "Two belts with dangling gold ornaments", palutena_ref),
            feature("footwear", "sandals", "High-heeled sandals", palutena_ref),
            feature("legwear", "single_thighhigh", "Single white thigh-high on the left leg", palutena_ref),
        ], "Kid Icarus Uprising design only; the seed uses just visual details represented by accepted candidates.")],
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
