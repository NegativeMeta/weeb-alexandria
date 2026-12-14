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


def source(site: str, title: str, url: str, excerpt: str) -> dict:
    return {
        "id": f"{site}:wiki:{title}",
        "source_site": site,
        "source_kind": "wiki",
        "source_key": title,
        "source_url": url,
        "source_tier": 1,
        "title": title.replace("_", " ").title(),
        "excerpt": excerpt,
        "captured_at": CAPTURED,
    }


def feature(facet: str, tag: str, value: str, ref: str) -> dict:
    return {"facet": facet, "canonical_tag": tag, "value": value, "source_refs": [ref]}


def profile(character: str, display_name: str, features: list[dict], notes: str) -> dict:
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

    juliana = "juliana_(pokemon)"
    juliana_body = body(con, "danbooru", juliana)
    juliana_excerpt = "* !post #6103067: [[Blueberry academy school uniform|The Indigo Disk]]"
    if juliana_excerpt not in juliana_body:
        raise RuntimeError("Juliana outfit reference changed")
    juliana_ref = f"danbooru:wiki:{juliana}"
    seeds.append(("juliana_pokemon.json", {
        "character_tag": juliana,
        "sources": [source(
            "danbooru", juliana,
            f"https://danbooru.donmai.us/wiki_pages/{juliana}.json",
            juliana_excerpt,
        )],
        "profiles": [profile(juliana, "The Indigo Disk school uniform", [
            feature("dress", "blueberry_academy_school_uniform", "Blueberry Academy school uniform (The Indigo Disk)", juliana_ref),
        ], "Only the explicitly named Indigo Disk outfit is recorded. The Scarlet/Violet default design is not described in the local wiki, and tags belonging to the separate Adventures counterpart Scarlet Koito are excluded.")],
    }))

    glaceon = "glaceon"
    glaceon_body = body(con, "e621", glaceon)
    start_marker = "A teal crest with two dangling flaps adorns its head, resembling hair or [[headgear]]."
    tail_marker = "the tip of its tail, [[feet]], and flaps are the same shade of blue."
    if start_marker not in glaceon_body or tail_marker not in glaceon_body:
        raise RuntimeError("Glaceon source excerpt changed")
    glaceon_excerpt = " ".join((start_marker, tail_marker))
    if glaceon_excerpt not in glaceon_body:
        # Keep one exact continuous source excerpt, including the sentence between these traits.
        begin = glaceon_body.index(start_marker)
        end = glaceon_body.index(tail_marker, begin) + len(tail_marker)
        glaceon_excerpt = glaceon_body[begin:end]
    glaceon_ref = f"e621:wiki:{glaceon}"
    seeds.append(("glaceon.json", {
        "character_tag": glaceon,
        "sources": [source(
            "e621", glaceon, f"https://e621.net/wiki_pages/{glaceon}", glaceon_excerpt,
        )],
        "profiles": [profile(glaceon, "Default Pokémon design", [
            feature("headwear", "headgear", "Teal head crest with two dangling flaps; source says it resembles hair or headgear", glaceon_ref),
            feature("tail", "tail", "Tail tip is dark blue", glaceon_ref),
        ], "Base Glaceon species design. The crest is explicitly described as resembling either hair or headgear; its value preserves that ambiguity. Other body/fur traits lack accepted candidate tags in this snapshot.")],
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
