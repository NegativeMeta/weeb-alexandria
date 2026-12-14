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
    kasumi = "nakasu_kasumi"
    kasumi_text = body(con, "danbooru", kasumi)
    kasumi_ref = f"danbooru:wiki:{kasumi}"
    write_seed(
        "nakasu_kasumi.json",
        kasumi,
        [
            source(
                "danbooru",
                kasumi,
                span(
                    kasumi_text,
                    "She has [[red eyes]]",
                    "In the anime, she wears a simple [[sweater vest]].",
                ),
            )
        ],
        profile(
            kasumi,
            "Kasumi's Nijigasaki school-uniform appearance",
            "The source describes a yellow sweater under the winter uniform's blazer. Her ALL STARS summer uniform uses a custom argyle sweater vest, and the anime design uses a simple sweater vest; those outfit variations remain separate.",
            [
                feature("eyes", "red_eyes", "Red eyes", kasumi_ref),
                feature("hair", "short_hair", "Short grey-brown hair", kasumi_ref),
                feature("hair", "grey_hair", "Grey tint in her hair", kasumi_ref),
                feature("hair", "brown_hair", "Brown hair", kasumi_ref),
                feature("hair", "asymmetrical_hair", "One side slightly longer than the other", kasumi_ref),
                feature("hair_accessory", "crescent_hair_ornament", "Crescent-shaped hair ornament", kasumi_ref),
                feature("dress", "nijigasaki_school_uniform", "Nijigasaki school uniform", kasumi_ref),
                feature("upper_body", "yellow_sweater", "Yellow sweater worn under the winter uniform blazer", kasumi_ref),
            ],
        ),
    )

    rias = "rias_gremory"
    rias_texts = {site: body(con, site, rias) for site in ("danbooru", "gelbooru")}
    rias_refs = (f"danbooru:wiki:{rias}", f"gelbooru:wiki:{rias}")
    rias_excerpt = lambda text: span(
        text,
        "She has [[blue eyes|blue]]/[[green eyes]]",
        "She usually wears the [[Kuoh Academy School Uniform]].",
    )
    write_seed(
        "rias_gremory.json",
        rias,
        [source(site, rias, rias_excerpt(text)) for site, text in rias_texts.items()],
        profile(
            rias,
            "Rias Gremory's Kuoh Academy uniform appearance",
            "Both local wikis describe long red hair and the Kuoh Academy uniform. They list her eyes as blue or green, so those colors are recorded as alternatives rather than a single fixed color.",
            [
                feature("eyes", "blue_eyes", "Blue eyes in some depictions", *rias_refs),
                feature("eyes", "green_eyes", "Green eyes in other depictions", *rias_refs),
                feature("hair", "red_hair", "Red hair", *rias_refs),
                feature("hair", "long_hair", "Long hair", *rias_refs),
                feature("hair", "hair_between_eyes", "Hair between the eyes", *rias_refs),
                feature("hair_accessory", "crossed_bangs", "Crossed bangs", *rias_refs),
                feature("hair_accessory", "ahoge", "Ahoge", *rias_refs),
                feature("dress", "kuoh_academy_school_uniform", "Kuoh Academy school uniform", *rias_refs),
            ],
        ),
    )
finally:
    con.close()
