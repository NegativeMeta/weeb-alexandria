from __future__ import annotations

import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "tag_library.db"
OUT = ROOT / "seeds" / "appearance"
CAPTURED = "2026-09-26"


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


def profile(character: str, name: str, notes: str, features: list[dict]) -> dict:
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


def write_seed(filename: str, character: str, sources: list[dict], value: dict) -> None:
    path = OUT / filename
    if path.exists():
        raise RuntimeError(f"refusing to overwrite existing seed: {path}")
    path.write_text(
        json.dumps(
            {"character_tag": character, "sources": sources, "profiles": [value]},
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )


con = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
try:
    komi = "komi_shouko"
    komi_text = body(con, "danbooru", komi)
    komi_ref = f"danbooru:wiki:{komi}"
    write_seed(
        "komi_shouko.json",
        komi,
        [
            source(
                "danbooru",
                komi,
                span(komi_text, "She has [[purple eyes]]", "[[brown footwear|brown]] [[loafers]]."),
            )
        ],
        profile(
            komi,
            "Komi's Itan Private School uniform appearance",
            "This profile uses the school-uniform look described on Danbooru. The source writes her hair color as black/purple; the two color tags reflect that wording. Gelbooru separately describes the series' angular and bashful chibi drawing styles.",
            [
                feature("body", "medium_breasts", "Medium breasts", komi_ref),
                feature("eyes", "purple_eyes", "Purple eyes", komi_ref),
                feature("hair", "long_hair", "Long hair", komi_ref),
                feature("hair", "black_hair", "Hair described as black/purple", komi_ref),
                feature("hair", "purple_hair", "Hair described as black/purple", komi_ref),
                feature("hair_accessory", "swept_bangs", "Swept bangs", komi_ref),
                feature("dress", "school_uniform", "Itan Private School uniform", komi_ref),
                feature("jacket", "blue_jacket", "Blue blazer", komi_ref),
                feature("upper_body", "white_shirt", "White shirt", komi_ref),
                feature("upper_body", "collared_shirt", "Collared shirt", komi_ref),
                feature("accessories", "striped_bow", "Striped bow", komi_ref),
                feature("lower_body", "pleated_skirt", "Diagonal-striped pleated skirt", komi_ref),
                feature("legwear", "black_pantyhose", "Black pantyhose", komi_ref),
                feature("footwear", "brown_footwear", "Brown loafers", komi_ref),
            ],
        ),
    )

    admire = "admire_vega_(umamusume)"
    admire_texts = {site: body(con, site, admire) for site in ("danbooru", "gelbooru")}
    admire_refs = (f"danbooru:wiki:{admire}", f"gelbooru:wiki:{admire}")
    admire_excerpt = lambda text: span(
        text, "!post #3076203", "[[Tracen School Uniform]]"
    )
    write_seed(
        "admire_vega_umamusume.json",
        admire,
        [source(site, admire, admire_excerpt(text)) for site, text in admire_texts.items()],
        profile(
            admire,
            "Tracen School Uniform appearance",
            "Both local wikis identify the Tracen School Uniform as a listed appearance. They do not provide physical or clothing details for this outfit in the captured text, so no extra traits are inferred.",
            [feature("dress", "tracen_school_uniform", "Tracen School Uniform", *admire_refs)],
        ),
    )

    citlali = "citlali_(genshin_impact)"
    citlali_text = body(con, "danbooru", citlali)
    citlali_ref = f"danbooru:wiki:{citlali}"
    write_seed(
        "citlali_genshin_impact.json",
        citlali,
        [
            source(
                "danbooru",
                citlali,
                span(citlali_text, "She has [[blue eyes]]", "Her [[vision (genshin impact)|]] is located by her waist."),
            )
        ],
        profile(
            citlali,
            "Default Genshin Impact appearance",
            "The Danbooru wiki gives this as Citlali's default design, with a dark-purple backless halter leotard and purple sarong. Her eye color, gradient hair, headgear, legwear, sandals, and gloves are also described on the page.",
            [
                feature("eyes", "blue_eyes", "Blue eyes", citlali_ref),
                feature("hair", "very_long_hair", "Very long hair", citlali_ref),
                feature("hair", "pink_hair", "Pink hair", citlali_ref),
                feature("hair", "purple_hair", "Pink-to-purple hair", citlali_ref),
                feature("hair", "gradient_hair", "Pink-to-purple gradient hair", citlali_ref),
                feature("hair_accessory", "braided_sidelocks", "Braided sidelocks", citlali_ref),
                feature("headwear", "floating_headgear", "Floating headgear", citlali_ref),
                feature("legwear", "uneven_legwear", "Uneven legwear", citlali_ref),
                feature("footwear", "gladiator_sandals", "Gladiator sandals", citlali_ref),
                feature("gloves", "fingerless_gloves", "Fingerless gloves", citlali_ref),
                feature("gloves", "uneven_gloves", "Uneven gloves", citlali_ref),
                feature("gloves", "single_elbow_glove", "One elbow-length glove", citlali_ref),
                feature("jewelry", "multiple_bracelets", "Multiple bracelets", citlali_ref),
            ],
        ),
    )
finally:
    con.close()
