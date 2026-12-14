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
    sena = "kashiwazaki_sena"
    sena_text = body(con, "danbooru", sena)
    sena_ref = f"danbooru:wiki:{sena}"
    sena_excerpt = span(
        sena_text,
        "Main character in [[Boku wa Tomodachi ga Sukunai]].",
        "Usually wears her signature [[butterfly hair ornament]].",
    )
    write_seed(
        "kashiwazaki_sena.json",
        sena,
        [source("danbooru", sena, sena_excerpt)],
        profile(
            sena,
            "Kashiwazaki Sena's usual appearance",
            "The Danbooru wiki directly describes Sena's blonde hair and signature butterfly hair ornament. Its hat candidate comes from a false substring in the separate Gelbooru prose and is excluded.",
            [
                feature("hair", "blonde_hair", "Long blonde hair", sena_ref),
                feature("hair_accessory", "butterfly_hair_ornament", "Butterfly hair ornament", sena_ref),
            ],
        ),
    )

    tailmon = "tailmon"
    tailmon_texts = {site: body(con, site, tailmon) for site in ("danbooru", "gelbooru")}
    tailmon_refs = (f"danbooru:wiki:{tailmon}", f"gelbooru:wiki:{tailmon}")
    tailmon_excerpt = {
        "danbooru": lambda text: span(
            text,
            "An Animal [[Digimon (creature)|]]. Tailmon is a large [[white cat|white]] [[cat]]",
            "and a ring on its tail.",
        ),
        "gelbooru": lambda text: span(
            text,
            "An Animal [[Digimon]]. Tailmon is a large [[cat]]",
            "and a ring on its tail.",
        ),
    }
    write_seed(
        "tailmon.json",
        tailmon,
        [source(site, tailmon, tailmon_excerpt[site](text)) for site, text in tailmon_texts.items()],
        profile(
            tailmon,
            "Tailmon's standard appearance",
            "Both local wikis describe Tailmon as a cat with large front claws and a ring on its tail. The source does not identify the ring as jewelry worn by a person; it is part of Tailmon's appearance.",
            [
                feature("jewelry", "ring", "Ring attached to the tail", *tailmon_refs),
                feature("tail", "tail", "Tail with a ring", *tailmon_refs),
            ],
        ),
    )
finally:
    con.close()
