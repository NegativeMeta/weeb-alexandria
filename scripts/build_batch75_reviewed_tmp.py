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

    angewomon = "angewomon"
    angel_text = excerpt(
        con, "danbooru", angewomon,
        "As their trait, Adult angels have six",
        "Although its personality is extremely gentle",
    )
    angel_ref = f"danbooru:wiki:{angewomon}"
    seeds.append(("angewomon.json", {
        "character_tag": angewomon,
        "sources": [source("danbooru", angewomon, angel_text)],
        "profiles": [profile(angewomon, [
            feature("wings", "wings", "Eight wings in the Perfect-stage form", angel_ref),
        ], "Only the explicit wing-count trait is recorded. The six/eight-wing distinction is stated for Angel Digimon stages, not as a complete outfit description.")],
    }))

    rena = "ryuuguu_rena"
    rena_text = excerpt(
        con, "danbooru", rena,
        "She has [[blue eyes]]",
        "Her casual attire consists",
    )
    rena_ref = f"danbooru:wiki:{rena}"
    seeds.append(("ryuuguu_rena.json", {
        "character_tag": rena,
        "sources": [source("danbooru", rena, rena_text)],
        "profiles": [profile(rena, [
            feature("eyes", "blue_eyes", "Blue eyes", rena_ref),
            feature("hair", "short_hair", "Short hair", rena_ref),
            feature("hair", "orange_hair", "Orange hair", rena_ref),
            feature("dress", "serafuku", "School serafuku", rena_ref),
            feature("upper_body", "white_shirt", "White blouse", rena_ref),
            feature("neck", "blue_sailor_collar", "Blue sailor collar", rena_ref),
            feature("lower_body", "blue_skirt", "Blue skirt", rena_ref),
            feature("lower_body", "pleated_skirt", "Pleated skirt", rena_ref),
        ], "School uniform starter appearance. Her casual white dress, hat, purple bow, and thigh-highs are a separate outfit and are not mixed into this profile.")],
    }))

    mina = "ashido_mina"
    mina_text = excerpt(
        con, "danbooru", mina,
        "She has [[short hair|short]]",
    )
    mina_ref = f"danbooru:wiki:{mina}"
    seeds.append(("ashido_mina.json", {
        "character_tag": mina,
        "sources": [source("danbooru", mina, mina_text)],
        "profiles": [profile(mina, [
            feature("hair", "pink_hair", "Pink hair", mina_ref),
            feature("hair", "short_hair", "Short hair", mina_ref),
            feature("eyes", "yellow_eyes", "Yellow irises", mina_ref),
            feature("horns", "horns", "Yellow horns", mina_ref),
        ], "Stable traits supported by the wiki. Pink versus purple skin varies by depiction, so neither skin color nor a single costume is asserted.")],
    }))

    midna = "midna"
    midna_dan = excerpt(
        con, "danbooru", midna,
        "She has [[prehensile hair]]",
        "\r\n\r\n[spoiler]",
    )
    midna_gel = excerpt(
        con, "gelbooru", midna,
        "She wears a helmet on her head",
        " She also has rather pronounced hips.",
    )
    midna_dan_ref = f"danbooru:wiki:{midna}"
    midna_gel_ref = f"gelbooru:wiki:{midna}"
    seeds.append(("midna.json", {
        "character_tag": midna,
        "sources": [
            source("danbooru", midna, midna_dan),
            source("gelbooru", midna, midna_gel),
        ],
        "profiles": [profile(midna, [
            feature("headwear", "helmet", "Helmet", midna_gel_ref),
            feature("hair", "prehensile_hair", "Prehensile hair used as grasping arms", midna_dan_ref, midna_gel_ref),
        ], "Imp form from Twilight Princess only; Midna's true form is represented separately and is not merged into this starter profile.", "Imp form (default)")],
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
