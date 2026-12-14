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

    yotsuba = "nakano_yotsuba"
    y_dan = excerpt(con, "danbooru", yotsuba, "She has [[blue eyes]]", "\r\n\r\nHer [[voice actor")
    y_gel = excerpt(con, "gelbooru", yotsuba, "She has [[blue eyes]]", "\r\n\r\nHer [[voice actor")
    y_refs = (f"danbooru:wiki:{yotsuba}", f"gelbooru:wiki:{yotsuba}")
    seeds.append(("nakano_yotsuba.json", {
        "character_tag": yotsuba,
        "sources": [source("danbooru", yotsuba, y_dan), source("gelbooru", yotsuba, y_gel)],
        "profiles": [profile(yotsuba, [
            feature("eyes", "blue_eyes", "Blue eyes", *y_refs),
            feature("hair", "medium_hair", "Medium-length hair", *y_refs),
            feature("hair", "orange_hair", "Orange hair", *y_refs),
            feature("hair", "hair_between_eyes", "Hair between her eyes", *y_refs),
            feature("hair_accessory", "green_ribbon", "Green hair ribbon", *y_refs),
            feature("dress", "school_uniform", "School uniform", *y_refs),
            feature("jacket", "open_jacket", "Open jacket", *y_refs),
            feature("jacket", "black_jacket", "Black blazer", *y_refs),
            feature("jacket", "yellow_sweater_vest", "Yellow sweater vest", *y_refs),
            feature("accessories", "plaid_bow", "Green plaid bow", *y_refs),
            feature("accessories", "green_bow", "Green bow", *y_refs),
            feature("upper_body", "white_shirt", "White collared shirt", *y_refs),
            feature("upper_body", "collared_shirt", "Collared shirt", *y_refs),
            feature("lower_body", "green_skirt", "Green skirt", *y_refs),
            feature("lower_body", "pleated_skirt", "Pleated skirt", *y_refs),
        ], "Default school-uniform design. Other casual and event outfits are not merged into this profile.")],
    }))

    naganami = "naganami_(kancolle)"
    n_text = excerpt(
        con, "danbooru", naganami,
        "She has [[long hair|long]]",
        "\r\n\r\nHer [[rigging]]",
    )
    n_ref = f"danbooru:wiki:{naganami}"
    seeds.append(("naganami_kancolle.json", {
        "character_tag": naganami,
        "sources": [source("danbooru", naganami, n_text)],
        "profiles": [profile(naganami, [
            feature("hair", "long_hair", "Long hair", n_ref),
            feature("hair", "two_tone_hair", "Two-tone hair", n_ref),
            feature("hair", "black_hair", "Black outer hair", n_ref),
            feature("hair", "pink_hair", "Pink inner hair", n_ref),
            feature("hair", "colored_inner_hair", "Colored inner hair", n_ref),
            feature("eyes", "yellow_eyes", "Yellow eyes", n_ref),
            feature("dress", "uniform", "Yuugumo-class uniform", n_ref),
            feature("dress", "pleated_dress", "Purple pleated halterneck dress", n_ref),
            feature("upper_body", "white_shirt", "White shirt", n_ref),
            feature("neck", "blue_bowtie", "Blue bowtie", n_ref),
            feature("legwear", "grey_pantyhose", "Grey pantyhose", n_ref),
            feature("footwear", "lace_up_boots", "Lace-up boots", n_ref),
        ], "Base Yuugumo-class design only; Kai Ni, yukata, swimsuit, and anniversary appearances are separate variants.")],
    }))

    kazuma = "satou_kazuma"
    k_sources = []
    for site in ("danbooru", "gelbooru"):
        k_text = excerpt(
            con, site, kazuma,
            "He has [[green eyes]]",
            "His other attire consists",
        )
        k_sources.append(source(site, kazuma, k_text))
    k_refs = (f"danbooru:wiki:{kazuma}", f"gelbooru:wiki:{kazuma}")
    seeds.append(("satou_kazuma.json", {
        "character_tag": kazuma,
        "sources": k_sources,
        "profiles": [profile(kazuma, [
            feature("eyes", "green_eyes", "Green eyes", *k_refs),
            feature("hair", "short_hair", "Short hair", *k_refs),
            feature("hair", "brown_hair", "Brown hair", *k_refs),
            feature("hair", "hair_between_eyes", "Hair between his eyes", *k_refs),
            feature("jacket", "green_cape", "Green cape", *k_refs),
            feature("sleeves", "long_sleeves", "Long sleeves", *k_refs),
            feature("upper_body", "white_shirt", "White shirt", *k_refs),
            feature("accessories", "brown_belt", "Brown belt", *k_refs),
            feature("lower_body", "black_pants", "Black pants", *k_refs),
        ], "Adventuring attire starter appearance. His black shirt and green tracksuit are a separate outfit and are not mixed in.")],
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
