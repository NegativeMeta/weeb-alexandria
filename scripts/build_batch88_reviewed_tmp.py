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


def default_profile(character: str, name: str, notes: str, features: list[dict]) -> dict:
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
    yanagi = "tsukishiro_yanagi"
    yanagi_body = body(con, "danbooru", yanagi)
    yanagi_excerpt = span(
        yanagi_body,
        "She is a [[pink hair]]ed girl",
        "[[naginata]].",
    )
    yanagi_ref = f"danbooru:wiki:{yanagi}"
    write_seed(
        "tsukishiro_yanagi.json",
        yanagi,
        [source("danbooru", yanagi, yanagi_excerpt)],
        default_profile(
            yanagi,
            "Default Zenless Zone Zero appearance",
            "The Danbooru wiki gives the supported hair, eye, glasses, and weapon details. The cat depiction is a separate tagged look; its current snapshot has no accepted visual feature candidates.",
            [
                feature("hair", "pink_hair", "Pink hair", yanagi_ref),
                feature("eyes", "pink_eyes", "Pink eyes", yanagi_ref),
                feature("face", "glasses", "Glasses", yanagi_ref),
                feature("props", "weapon", "Wields a naginata", yanagi_ref),
            ],
        ),
    )

    gojo = "gojo_satoru"
    gojo_texts = {site: body(con, site, gojo) for site in ("danbooru", "gelbooru")}
    gojo_refs = (f"danbooru:wiki:{gojo}", f"gelbooru:wiki:{gojo}")
    write_seed(
        "gojo_satoru.json",
        gojo,
        [
            source(
                site,
                gojo,
                span(text, "He has [[white hair]]", "[[blindfold]]."),
            )
            for site, text in gojo_texts.items()
        ],
        default_profile(
            gojo,
            "Default blindfolded appearance",
            "Both local wikis describe white hair, blue eyes, and a black blindfold that usually hides his eyes. Blindfoldless depictions remain a separate look for later coverage.",
            [
                feature("hair", "white_hair", "White hair", *gojo_refs),
                feature("eyes", "blue_eyes", "Blue eyes, usually hidden by the blindfold", *gojo_refs),
                feature("face", "blindfold", "Black blindfold", *gojo_refs),
            ],
        ),
    )
finally:
    con.close()

print("wrote tsukishiro_yanagi.json and gojo_satoru.json")
