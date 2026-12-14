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


def default_profile(character: str, name: str, notes: str, features: list[dict], provenance: str) -> dict:
    return {
        "appearance_key": f"{character}::default",
        "variant_tag": character,
        "display_name": name,
        "appearance_kind": "default",
        "is_default": True,
        "status": "published",
        "confidence": "high",
        "provenance": provenance,
        "notes": notes,
        "features": features,
    }


def write_seed(filename: str, character: str, sources: list[dict], profile: dict) -> None:
    path = OUT / filename
    if path.exists():
        raise RuntimeError(f"refusing to overwrite existing seed: {path}")
    path.write_text(
        json.dumps(
            {"character_tag": character, "sources": sources, "profiles": [profile]},
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )


con = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
try:
    kirino = "kousaka_kirino"
    kirino_body = body(con, "gelbooru", kirino)
    kirino_ref = f"gelbooru:wiki:{kirino}"
    write_seed(
        "kousaka_kirino.json",
        kirino,
        [
            source(
                "gelbooru",
                kirino,
                span(kirino_body, "The light brown haired female lead", "noticeable fang."),
            )
        ],
        default_profile(
            kirino,
            "Default appearance",
            "The local Gelbooru wiki describes light brown hair and a noticeable fang, but only fang has an accepted visual candidate in this snapshot.",
            [feature("face", "fang", "Noticeable fang", kirino_ref)],
            "gelbooru_wiki_reviewed",
        ),
    )

    alhaitham = "alhaitham_(genshin_impact)"
    alhaitham_dan = body(con, "danbooru", alhaitham)
    alhaitham_ref = f"danbooru:wiki:{alhaitham}"
    alhaitham_excerpt = span(
        alhaitham_dan,
        "He is portrayed with [[short hair|short]]",
        "[[black boots]].",
    )
    write_seed(
        "alhaitham_genshin_impact.json",
        alhaitham,
        [source("danbooru", alhaitham, alhaitham_excerpt)],
        default_profile(
            alhaitham,
            "Default Sumeru Akademiya appearance",
            "This profile covers the default appearance described by the Danbooru wiki. Named KFC, Flame Fusion, and Resplendent Feast looks remain separate. The cape candidates are misclassified as headwear and the ring candidate is a substring match in covering, so both are omitted.",
            [
                feature("hair", "short_hair", "Short hair", alhaitham_ref),
                feature("hair", "grey_hair", "Grey hair", alhaitham_ref),
                feature("hair", "green_hair", "Green streaks in the grey hair", alhaitham_ref),
                feature("hair", "streaked_hair", "Hair with green streaks", alhaitham_ref),
                feature("hair_accessory", "ahoge", "Two ahoge", alhaitham_ref),
                feature("eyes", "green_eyes", "Green eyes", alhaitham_ref),
                feature("upper_body", "black_shirt", "Black shirt", alhaitham_ref),
                feature("upper_body", "compression_shirt", "Black compression shirt", alhaitham_ref),
                feature("sleeves", "detached_sleeves", "Detached sleeves", alhaitham_ref),
                feature("sleeves", "long_sleeves", "Long sleeves", alhaitham_ref),
                feature("gloves", "black_gloves", "Black gloves", alhaitham_ref),
                feature("gloves", "partially_fingerless_gloves", "Partially fingerless gloves", alhaitham_ref),
                feature("lower_body", "black_pants", "Black pants", alhaitham_ref),
                feature("footwear", "knee_boots", "Knee-length boots", alhaitham_ref),
                feature("footwear", "black_boots", "Black boots", alhaitham_ref),
            ],
            "danbooru_wiki_reviewed",
        ),
    )
finally:
    con.close()

print("wrote kousaka_kirino.json and alhaitham_genshin_impact.json")
