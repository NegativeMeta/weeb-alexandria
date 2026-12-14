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
    mako = "mankanshoku_mako"
    mako_text = body(con, "danbooru", mako)
    mako_ref = f"danbooru:wiki:{mako}"
    write_seed(
        "mankanshoku_mako.json",
        mako,
        [
            source(
                "danbooru",
                mako,
                span(
                    mako_text,
                    "She has short brown hair styled in a [[bob cut]]",
                    "standard blue [[serafuku]].",
                ),
            )
        ],
        profile(
            mako,
            "Mako's standard blue serafuku appearance",
            "The local wikis describe short brown bobbed hair and a standard blue serafuku.",
            [
                feature("hair", "hair", "Short brown hair styled in a bob cut", mako_ref),
                feature("dress", "serafuku", "Standard blue serafuku", mako_ref),
            ],
        ),
    )

    shioriko = "mifune_shioriko"
    shioriko_text = body(con, "danbooru", shioriko)
    shioriko_ref = f"danbooru:wiki:{shioriko}"
    write_seed(
        "mifune_shioriko.json",
        shioriko,
        [
            source(
                "danbooru",
                shioriko,
                span(
                    shioriko_text,
                    "She has [[red eyes|red]] or [[orange eyes|orange eyes]]",
                    "sometimes she wears a red [[armband]].",
                ),
            )
        ],
        profile(
            shioriko,
            "Shioriko's Nijigasaki school-uniform appearance",
            "The source reports red or orange eyes, green-black hair ranging from short to medium length, and a small side ribbon. Her anime and ALL STARS characterization differ, but the source gives the same core visual description.",
            [
                feature("eyes", "red_eyes", "Red eyes in some depictions", shioriko_ref),
                feature("eyes", "orange_eyes", "Orange eyes in other depictions", shioriko_ref),
                feature("hair", "short_hair", "Short hair in some depictions", shioriko_ref),
                feature("hair", "medium_hair", "Medium-length hair in other depictions", shioriko_ref),
                feature("hair", "green_hair", "Green hair", shioriko_ref),
                feature("hair", "black_hair", "Black hair", shioriko_ref),
                feature("hair_accessory", "swept_bangs", "Swept bangs", shioriko_ref),
                feature("hair_accessory", "hair_ribbon", "Small ribbon on the side of her hair", shioriko_ref),
                feature("face", "fang", "Fang", shioriko_ref),
                feature("dress", "nijigasaki_school_uniform", "Nijigasaki school uniform", shioriko_ref),
            ],
        ),
    )

    corrin = "female_corrin_(fire_emblem)"
    corrin_texts = {site: body(con, site, corrin) for site in ("danbooru", "gelbooru")}
    corrin_refs = (f"danbooru:wiki:{corrin}", f"gelbooru:wiki:{corrin}")
    corrin_excerpt = lambda text: span(
        text, "She has [[long hair|long]]", "[[thigh cutout]]."
    )
    write_seed(
        "female_corrin_fire_emblem.json",
        corrin,
        [source(site, corrin, corrin_excerpt(text)) for site, text in corrin_texts.items()],
        profile(
            corrin,
            "Female Corrin's default Fire Emblem Fates appearance",
            "Both local wikis describe the default avatar design. She wears a silver cuirass with gray and black accents, side buckles, a collar, and a thigh cutout; alternate game and class designs are listed separately.",
            [
                feature("hair", "long_hair", "Long hair", *corrin_refs),
                feature("hair", "wavy_hair", "Wavy hair", *corrin_refs),
                feature("hair_accessory", "black_hairband", "Black hairband", *corrin_refs),
                feature("eyes", "red_eyes", "Red eyes", *corrin_refs),
                feature("ears", "pointy_ears", "Pointed ears", *corrin_refs),
                feature("neck", "collar", "Collar with side buckles", *corrin_refs),
            ],
        ),
    )
finally:
    con.close()
