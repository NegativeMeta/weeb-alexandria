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
    hitagi = "senjougahara_hitagi"
    hitagi_texts = {site: body(con, site, hitagi) for site in ("danbooru", "gelbooru")}
    hitagi_refs = (f"danbooru:wiki:{hitagi}", f"gelbooru:wiki:{hitagi}")
    hitagi_excerpt = lambda text: span(
        text, "She has long [[purple hair]]", "[[brown footwear|brown]] [[loafers]]"
    )
    write_seed(
        "senjougahara_hitagi.json",
        hitagi,
        [source(site, hitagi, hitagi_excerpt(text)) for site, text in hitagi_texts.items()],
        profile(
            hitagi,
            "Naoetsu High School uniform appearance",
            "Both local wikis describe this school-uniform look. The text gives her neckwear as a purple bowtie or a necktie, so that wording is retained as an ambiguity.",
            [
                feature("hair", "purple_hair", "Long purple hair", *hitagi_refs),
                feature("dress", "naoetsu_high_school_uniform", "Naoetsu High School uniform", *hitagi_refs),
                feature("upper_body", "pink_shirt", "Pink shirt", *hitagi_refs),
                feature("sleeves", "juliet_sleeves", "Juliet sleeves", *hitagi_refs),
                feature("neck", "purple_bowtie", "Purple bowtie or necktie", *hitagi_refs),
                feature("lower_body", "purple_skirt", "Purple skirt", *hitagi_refs),
                feature("lower_body", "pleated_skirt", "Pleated skirt", *hitagi_refs),
                feature("legwear", "black_thighhighs", "Black thigh-highs", *hitagi_refs),
                feature("footwear", "brown_footwear", "Brown loafers", "danbooru:wiki:senjougahara_hitagi"),
            ],
        ),
    )

    hanekawa = "hanekawa_tsubasa"
    hanekawa_texts = {site: body(con, site, hanekawa) for site in ("danbooru", "gelbooru")}
    hanekawa_refs = (f"danbooru:wiki:{hanekawa}", f"gelbooru:wiki:{hanekawa}")
    hanekawa_excerpt = lambda text: span(
        text, "The class president", "[[twin braids]]"
    )
    write_seed(
        "hanekawa_tsubasa.json",
        hanekawa,
        [source(site, hanekawa, hanekawa_excerpt(text)) for site, text in hanekawa_texts.items()],
        profile(
            hanekawa,
            "Tsubasa Hanekawa's usual appearance",
            "This profile uses Hanekawa's usual look. Black Hanekawa is a distinct alternate identity with separate hair, eye, and ear traits, so those are not mixed into this profile.",
            [
                feature("hair", "black_hair", "Black hair", *hanekawa_refs),
                feature("eyes", "purple_eyes", "Purple eyes", *hanekawa_refs),
                feature("face", "glasses", "Glasses", *hanekawa_refs),
                feature("hair_accessory", "twin_braids", "Twin braids", *hanekawa_refs),
            ],
        ),
    )

    yoru = "yoru_(chainsaw_man)"
    yoru_texts = {site: body(con, site, yoru) for site in ("danbooru", "gelbooru")}
    yoru_refs = (f"danbooru:wiki:{yoru}", f"gelbooru:wiki:{yoru}")
    yoru_excerpt = lambda text: span(
        text,
        "Takes on [[Mitaka Asa|Asa]]'s appearance",
        "[[ringed eyes]]",
    )
    write_seed(
        "yoru_chainsaw_man.json",
        yoru,
        [source(site, yoru, yoru_excerpt(text)) for site, text in yoru_texts.items()],
        profile(
            yoru,
            "War Devil possession appearance",
            "The wikis describe Yoru as taking Asa's appearance with facial scars and ringed eyes. This profile records only those distinctive traits for Yoru.",
            [
                feature("eyes", "ringed_eyes", "Ringed eyes", *yoru_refs),
                feature("markings", "scar", "Facial scars", *yoru_refs),
            ],
        ),
    )
finally:
    con.close()
