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
    nagatoro = "nagatoro_hayase"
    nagatoro_text = body(con, "gelbooru", nagatoro)
    nagatoro_ref = f"gelbooru:wiki:{nagatoro}"
    write_seed(
        "nagatoro_hayase.json",
        nagatoro,
        [
            source(
                "gelbooru",
                nagatoro,
                span(
                    nagatoro_text,
                    "She is a young high-school student",
                    "mischievous pranks.",
                ),
            )
        ],
        profile(
            nagatoro,
            "Nagatoro's usual appearance",
            "The local description also mentions dark skin and a small, slender build. Her default visual snapshot provides long hair and small breasts as accepted features.",
            [
                feature("hair", "long_hair", "Long dark hair", nagatoro_ref),
                feature("body", "small_breasts", "Small breasts", nagatoro_ref),
            ],
        ),
    )

    taihou = "taihou_(kancolle)"
    taihou_texts = {site: body(con, site, taihou) for site in ("danbooru", "gelbooru")}
    taihou_refs = (f"danbooru:wiki:{taihou}", f"gelbooru:wiki:{taihou}")
    taihou_excerpt = lambda text: span(
        text,
        "She has a medium-length, [[brown hair]]",
        "uses a semi-automatic [[crossbow]].",
    )
    write_seed(
        "taihou_kancolle.json",
        taihou,
        [source(site, taihou, taihou_excerpt(text)) for site, text in taihou_texts.items()],
        profile(
            taihou,
            "Default Kantai Collection appearance",
            "Both local wikis describe Taihou as petite, with medium-length brown hair, brown eyes, and a semi-automatic crossbow. The armor reference elsewhere on the page describes the historical ship rather than her outfit.",
            [
                feature("hair", "brown_hair", "Medium-length brown hair", *taihou_refs),
                feature("eyes", "brown_eyes", "Brown eyes", *taihou_refs),
                feature("body", "petite", "Petite build", *taihou_refs),
                feature("accessories", "crossbow", "Semi-automatic crossbow", *taihou_refs),
            ],
        ),
    )

    nagisa = "nagisa_(blue_archive)"
    nagisa_texts = {site: body(con, site, nagisa) for site in ("danbooru", "gelbooru")}
    nagisa_refs = (f"danbooru:wiki:{nagisa}", f"gelbooru:wiki:{nagisa}")
    nagisa_excerpt = lambda text: span(
        text,
        "She has [[long hair|long]]",
        "She also has a [[chest harness]] with a [[holster]] hanging from it.",
    )
    write_seed(
        "nagisa_blue_archive.json",
        nagisa,
        [source(site, nagisa, nagisa_excerpt(text)) for site, text in nagisa_texts.items()],
        profile(
            nagisa,
            "Default Blue Archive appearance",
            "Both local wikis agree on Nagisa's long light-brown hair, brown eyes, crown braid, flowers, wings, white sailor dress, sleeves, and pantyhose. The source also describes a white shrug, black neckerchief, chest harness, and holster.",
            [
                feature("hair", "long_hair", "Long hair", *nagisa_refs),
                feature("hair", "brown_hair", "Light brown hair", "danbooru:wiki:nagisa_(blue_archive)"),
                feature("eyes", "brown_eyes", "Brown eyes", *nagisa_refs),
                feature("hair_accessory", "crown_braid", "Crown braid", *nagisa_refs),
                feature("hair_accessory", "double_parted_bangs", "Double-parted bangs", *nagisa_refs),
                feature("hair_accessory", "hair_flower", "Pair of hair flowers", *nagisa_refs),
                feature("wings", "angel_wings", "Angel wings", *nagisa_refs),
                feature("wings", "feathered_wings", "Feathered wings", *nagisa_refs),
                feature("wings", "white_wings", "White wings", *nagisa_refs),
                feature("dress", "sailor_dress", "White sailor dress", *nagisa_refs),
                feature("dress", "white_dress", "White dress", *nagisa_refs),
                feature("neck", "white_sailor_collar", "White sailor collar", *nagisa_refs),
                feature("legwear", "black_pantyhose", "Black pantyhose", *nagisa_refs),
                feature("footwear", "white_shoes", "White shoes", "danbooru:wiki:nagisa_(blue_archive)"),
                feature("sleeves", "long_sleeves", "Long sleeves", *nagisa_refs),
                feature("sleeves", "short_over_long_sleeves", "Short over long sleeves", *nagisa_refs),
            ],
        ),
    )
finally:
    con.close()
