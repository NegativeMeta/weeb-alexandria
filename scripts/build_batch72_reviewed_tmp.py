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
    kiritan = "touhoku_kiritan"
    k_sources = []
    k_exact = {
        "danbooru": "Her appearance was illustrated by Ninico Edomura. She has [[black hair|dark]] [[short hair]] (with [[ahoge]]) decorated with [[headgear]], and [[purple eyes|purple]] or [[red eyes]]. She wears a [[short yukata]], red [[obi]], white [[tabi]], and [[geta]].",
        "gelbooru": "Her appearance was illustrated by Ninico Edomura. She has black_hair / short_hair in bob_cut (with ahoge ) decorated with headgear , and purple_eyes or red_eyes . She wears a short_yukata , red obi , white tabi , and geta .",
    }
    for site, sentence in k_exact.items():
        text = body(con, site, kiritan)
        start = text.index("Her appearance was illustrated")
        end = text.index("\r\n\r\n", start) if "\r\n\r\n" in text[start:] else len(text)
        excerpt = text[start:end]
        if sentence not in excerpt:
            raise RuntimeError(f"Kiritan excerpt changed for {site}")
        k_sources.append(source(site, kiritan, excerpt))
    k_refs = ("danbooru:wiki:touhoku_kiritan", "gelbooru:wiki:touhoku_kiritan")
    k_seed = {
        "character_tag": kiritan,
        "sources": k_sources,
        "profiles": [profile(kiritan, [
            feature("hair", "black_hair", "Black hair", *k_refs),
            feature("hair", "short_hair", "Short hair", *k_refs),
            feature("hair_accessory", "ahoge", "Ahoge", *k_refs),
            feature("headwear", "headgear", "Headgear", *k_refs),
            feature("footwear", "geta", "Geta sandals", *k_refs),
        ], "Eye color is given as purple or red; no single color is asserted. The current candidate projection also does not map the yukata/obi/tabi details.")],
    }

    ayanami = "ayanami_(azur_lane)"
    a_sources = []
    for site in ("danbooru", "gelbooru"):
        text = body(con, site, ayanami)
        start = text.index("She has light gray/")
        end_marker = "\r\n\r\nHer [[rigging]]"
        end = text.index(end_marker, start)
        a_sources.append(source(site, ayanami, text[start:end]))
    a_refs = ("danbooru:wiki:ayanami_(azur_lane)", "gelbooru:wiki:ayanami_(azur_lane)")
    a_seed = {
        "character_tag": ayanami,
        "sources": a_sources,
        "profiles": [profile(ayanami, [
            feature("dress", "serafuku", "Modified serafuku", *a_refs),
            feature("dress", "uniform", "Modified schoolgirl uniform", *a_refs),
            feature("footwear", "rudder_footwear", "Rudder-style boots", *a_refs),
        ], "Initial starter design only; retrofit and later skins are excluded. The wiki gives alternative hair and eye colors, so this profile omits color claims.")],
    }

    mito = "tsukino_mito"
    mito_body = body(con, "danbooru", mito)
    mito_start = mito_body.index("She has [[long hair|long]]")
    mito_end = mito_body.index("* !post #3106003", mito_start)
    mito_excerpt = mito_body[mito_start:mito_end].strip()
    mito_ref = "danbooru:wiki:tsukino_mito"
    m_seed = {
        "character_tag": mito,
        "sources": [source("danbooru", mito, mito_excerpt)],
        "profiles": [profile(mito, [
            feature("hair", "long_hair", "Long hair", mito_ref),
            feature("hair", "black_hair", "Black hair", mito_ref),
            feature("eyes", "blue_eyes", "Dark blue eyes", mito_ref),
            feature("dress", "uniform", "Default winter school uniform", mito_ref),
        ], "Base character traits and first/default winter uniform only. The many later costumes are separate looks and are not merged here.")],
    }

    minako = "aino_minako"
    minako_sentence = "A blonde teen girl who wears a red hair ribbon."
    minako_text = body(con, "gelbooru", minako)
    if minako_sentence not in minako_text:
        raise RuntimeError("Minako source sentence changed")
    minako_ref = "gelbooru:wiki:aino_minako"
    minako_seed = {
        "character_tag": minako,
        "sources": [source("gelbooru", minako, minako_sentence)],
        "profiles": [profile(minako, [
            feature("hair_accessory", "ribbon", "Red hair ribbon", minako_ref),
        ], "Only the red hair ribbon has an appearance candidate in this snapshot; Sailor V and Sailor Venus outfit details are not mixed into the default profile.")],
    }

    OUT.mkdir(parents=True, exist_ok=True)
    seeds = (
        ("touhoku_kiritan.json", k_seed),
        ("ayanami_azur_lane.json", a_seed),
        ("tsukino_mito.json", m_seed),
        ("aino_minako.json", minako_seed),
    )
    for name, seed in seeds:
        path = OUT / name
        if path.exists():
            raise FileExistsError(path)
        path.write_text(json.dumps(seed, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(path)
finally:
    con.close()
