from __future__ import annotations

import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "tag_library.db"
OUT = ROOT / "seeds" / "appearance"
CAPTURED = "2026-09-27"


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
    return text[i:j]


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
    return {"facet": facet, "canonical_tag": tag, "value": value, "source_refs": list(refs)}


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
        json.dumps({"character_tag": character, "sources": sources, "profiles": [value]}, ensure_ascii=False, indent=2)
        + "\n",
        encoding="utf-8",
    )


con = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
try:
    kotone = "fujita_kotone"
    kotone_texts = {site: body(con, site, kotone) for site in ("danbooru", "gelbooru")}
    kotone_refs = (f"danbooru:wiki:{kotone}", f"gelbooru:wiki:{kotone}")
    kotone_excerpt = lambda text: span(
        text, "She has [[long hair|long]]", "[[open jacket]]."
    )
    write_seed(
        "fujita_kotone.json",
        kotone,
        [source(site, kotone, kotone_excerpt(text)) for site, text in kotone_texts.items()],
        profile(
            kotone,
            "Fujita Kotone's typical outfit",
            "Both local wikis agree on Kotone's long blonde hair in low twin braids with black ribbons, a yellow shirt, a purple plaid pleated skirt and an open multicolored jacket with white, purple and green panels.",
            [
                feature("hair", "blonde_hair", "Long blonde hair", *kotone_refs),
                feature("hair", "long_hair", "Long hair", *kotone_refs),
                feature("hair_accessory", "low_twin_braids", "Low twin braids", *kotone_refs),
                feature("hair_accessory", "black_ribbon", "Black ribbons tying the braids", *kotone_refs),
                feature("hair_accessory", "hair_ribbon", "Hair ribbons", *kotone_refs),
                feature("jacket", "white_jacket", "White jacket panel", *kotone_refs),
                feature("jacket", "purple_jacket", "Purple jacket panel", *kotone_refs),
                feature("jacket", "green_jacket", "Green jacket panel", *kotone_refs),
                feature("jacket", "multicolored_jacket", "Multicolored jacket", *kotone_refs),
                feature("jacket", "open_jacket", "Open jacket", *kotone_refs),
                feature("lower_body", "purple_skirt", "Purple skirt", *kotone_refs),
                feature("lower_body", "plaid_skirt", "Plaid skirt", *kotone_refs),
                feature("lower_body", "pleated_skirt", "Pleated skirt", *kotone_refs),
                feature("upper_body", "yellow_shirt", "Yellow shirt", *kotone_refs),
            ],
        ),
    )

    kosuzu = "motoori_kosuzu"
    kosuzu_texts = {site: body(con, site, kosuzu) for site in ("danbooru", "gelbooru")}
    kosuzu_refs = (f"danbooru:wiki:{kosuzu}", f"gelbooru:wiki:{kosuzu}")
    kosuzu_excerpt = {
        "danbooru": lambda text: span(
            text, "A young girl of the Human Village", "She wears [[glasses]] when reading."
        ),
        "gelbooru": lambda text: span(
            text, "She wears a checkered kimono", "Also wears glasses when reading."
        ),
    }
    write_seed(
        "motoori_kosuzu.json",
        kosuzu,
        [source(site, kosuzu, kosuzu_excerpt[site](text)) for site, text in kosuzu_texts.items()],
        profile(
            kosuzu,
            "Motoori Kosuzu's usual appearance",
            "The standard description gives Kosuzu short red hair styled in twin tails or two-side-up with bells, red eyes, a checkered kimono and apron. She wears glasses while reading. The separately listed Student Librarian costume is not mixed into this default profile.",
            [
                feature("accessories", "apron", "Apron", *kosuzu_refs),
                feature("dress", "kimono", "Checkered kimono", *kosuzu_refs),
                feature("eyes", "red_eyes", "Red eyes", *kosuzu_refs),
                feature("face", "glasses", "Glasses when reading", *kosuzu_refs),
                feature("hair", "red_hair", "Red hair", *kosuzu_refs),
                feature("hair", "short_hair", "Short hair", *kosuzu_refs),
                feature("hair_accessory", "hair_bell", "Bells in her hair", *kosuzu_refs),
                feature("hair_accessory", "twintails", "Twin tails", *kosuzu_refs),
                feature("hair_accessory", "two_side_up", "Two-side-up hairstyle", "danbooru:wiki:motoori_kosuzu"),
            ],
        ),
    )

    naka = "naka_(kancolle)"
    naka_texts = {site: body(con, site, naka) for site in ("danbooru", "gelbooru")}
    naka_refs = (f"danbooru:wiki:{naka}", f"gelbooru:wiki:{naka}")
    naka_excerpt = lambda text: span(
        text,
        "The Sendai-class wear a orange and white petaled",
        "Naka herself has her hair in [[double_bun|odango]] with [[antenna hair]].",
    )
    write_seed(
        "naka_kancolle.json",
        naka,
        [source(site, naka, naka_excerpt(text)) for site, text in naka_texts.items()],
        profile(
            naka,
            "Naka's unremodelled Kantai Collection appearance",
            "The local wikis first describe the shared Sendai-class sailor uniform, skirt, scarf and gloves, then Naka's brown hair, brown eyes and antenna hair. Traits explicitly tied to her second remodel or Christmas portraits are excluded from this unremodelled profile.",
            [
                feature("dress", "serafuku", "Orange and white petaled serafuku", *naka_refs),
                feature("eyes", "brown_eyes", "Brown eyes", *naka_refs),
                feature("gloves", "gloves", "Elbow gloves", *naka_refs),
                feature("hair", "antenna_hair", "Antenna hair", *naka_refs),
                feature("hair", "brown_hair", "Medium-length brown hair", *naka_refs),
                feature("lower_body", "skirt", "Black skirt", *naka_refs),
                feature("neck", "scarf", "Black scarf", *naka_refs),
            ],
        ),
    )
finally:
    con.close()
