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
    special = "special_week_(umamusume)"
    special_text = body(con, "danbooru", special)
    special_excerpt = "* !post #3076018: [[Tracen School Uniform]]"
    if special_excerpt not in special_text:
        raise RuntimeError("Special Week uniform source excerpt changed")
    special_ref = "danbooru:wiki:special_week_(umamusume)"
    special_seed = {
        "character_tag": special,
        "sources": [source("danbooru", special, special_excerpt)],
        "profiles": [profile(special, [
            feature("dress", "tracen_school_uniform", "Tracen School Uniform appearance", special_ref),
        ], "Only the explicitly named first/default school-uniform appearance is recorded; racing and costume variants are separate.")],
    }

    teto = "kasane_teto_(sv)"
    t_sources = []
    for site in ("danbooru", "gelbooru"):
        text = body(con, site, teto)
        start = text.index("Along with her usual")
        end_marker = "\r\n\r\nh4."
        end = text.index(end_marker, start)
        t_sources.append(source(site, teto, text[start:end]))
    t_refs = ("danbooru:wiki:kasane_teto_(sv)", "gelbooru:wiki:kasane_teto_(sv)")
    teto_seed = {
        "character_tag": teto,
        "sources": t_sources,
        "profiles": [profile(teto, [
            feature("hair", "red_hair", "Red hair", *t_refs),
            feature("accessories", "white_bow", "White bow on the left drill", *t_refs),
            feature("accessories", "shoulder_belt", "Shoulder belt", *t_refs),
            feature("dress", "uniform", "Synthesizer V uniform", *t_refs),
            feature("jacket", "grey_jacket", "Grey double-breasted jacket with shoulder boards", *t_refs),
            feature("lower_body", "grey_skirt", "Grey skirt", *t_refs),
            feature("footwear", "lace_up_boots", "Black lace-up boots", *t_refs),
        ], "Synthesizer V design only; the original UTAU design and other voicebank looks are not merged into this profile.")],
    }

    nitocris = "nitocris_(fate)"
    nit_text = body(con, "danbooru", nitocris)
    nit_excerpt = "She is a [[dark-skinned female]] with [[very long hair|very long]] [[purple hair]] and [[purple eyes]] with [[extra ears|extra]] [[jackal ears]]."
    if nit_excerpt not in nit_text:
        raise RuntimeError("Nitocris source excerpt changed")
    nit_ref = "danbooru:wiki:nitocris_(fate)"
    nitocris_seed = {
        "character_tag": nitocris,
        "sources": [source("danbooru", nitocris, nit_excerpt)],
        "profiles": [profile(nitocris, [
            feature("hair", "very_long_hair", "Very long hair", nit_ref),
            feature("hair", "purple_hair", "Purple hair", nit_ref),
            feature("eyes", "purple_eyes", "Purple eyes", nit_ref),
            feature("ears", "extra_ears", "Extra jackal ears", nit_ref),
        ], "Common Caster design traits only; Ascension-specific, swimsuit, Alter, and event outfits are left for separate appearance records.")],
    }

    OUT.mkdir(parents=True, exist_ok=True)
    for name, seed in (
        ("special_week_umamusume.json", special_seed),
        ("kasane_teto_sv.json", teto_seed),
        ("nitocris_fate.json", nitocris_seed),
    ):
        path = OUT / name
        if path.exists():
            raise FileExistsError(path)
        path.write_text(json.dumps(seed, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(path)
finally:
    con.close()
