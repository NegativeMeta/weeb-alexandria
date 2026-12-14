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
    umbreon = "umbreon"
    umbreon_e621 = body(con, "e621", umbreon)
    umbreon_excerpt = span(
        umbreon_e621,
        "Umbreon, known as the Moonlight Pokémon,",
        "Umbreon's forehead and legs have yellow rings on them, which are said to glow at night.",
    )
    umbreon_ref = f"e621:wiki:{umbreon}"
    write_seed(
        "umbreon.json",
        umbreon,
        [source("e621", umbreon, umbreon_excerpt)],
        default_profile(
            umbreon,
            "Default Pokémon appearance",
            "The candidate snapshot only accepts the tail trait; forehead and leg rings, body color, and eye traits are described by the sources but do not have useful accepted candidates here.",
            [feature("tail", "tail", "Tail with yellow bands", umbreon_ref)],
        ),
    )

    mostima = "mostima_(arknights)"
    mostima_dan = body(con, "danbooru", mostima)
    mostima_gel = body(con, "gelbooru", mostima)
    mostima_start = "A messenger employee of"
    mostima_end = "making it feel like she's stopping time."
    mostima_dan_excerpt = span(mostima_dan, mostima_start, mostima_end)
    mostima_gel_excerpt = span(mostima_gel, mostima_start, mostima_end)
    mostima_refs = (f"danbooru:wiki:{mostima}", f"gelbooru:wiki:{mostima}")
    write_seed(
        "mostima_arknights.json",
        mostima,
        [source("danbooru", mostima, mostima_dan_excerpt), source("gelbooru", mostima, mostima_gel_excerpt)],
        default_profile(
            mostima,
            "Default appearance",
            "Only the two named staves are represented by a useful accepted candidate in this snapshot; costumes remain separate.",
            [feature("props", "weapon", "Two staves: Black Lock and White Key", *mostima_refs)],
        ),
    )

    curren = "curren_chan_(umamusume)"
    curren_dan = body(con, "danbooru", curren)
    curren_gel = body(con, "gelbooru", curren)
    curren_dan_excerpt = span(
        curren_dan,
        "h4. Appearance",
        "* !post #3076207: [[Tracen School Uniform]]",
    )
    curren_gel_excerpt = span(
        curren_gel,
        "h5. Examples",
        "[[Tracen School Uniform]]",
    )
    curren_refs = (f"danbooru:wiki:{curren}", f"gelbooru:wiki:{curren}")
    write_seed(
        "curren_chan_umamusume.json",
        curren,
        [source("danbooru", curren, curren_dan_excerpt), source("gelbooru", curren, curren_gel_excerpt)],
        default_profile(
            curren,
            "Tracen School Uniform appearance",
            "The uniform is identified by name and reference in both local wikis; race, casual, and named event costumes stay separate.",
            [feature("dress", "tracen_school_uniform", "Tracen School Uniform", *curren_refs)],
        ),
    )

    yamato = "yamato_(one_piece)"
    yamato_e621 = body(con, "e621", yamato)
    yamato_excerpt = span(
        yamato_e621,
        "Appearance.",
        "The symbols resemble an oden skewer.",
    )
    yamato_ref = f"e621:wiki:{yamato}"
    yamato_features = [
        feature("hair", "hair", "Long white hair fading through aqua green to blue", yamato_ref),
        feature("hair_accessory", "ponytail", "Ponytail secured by orange rods", yamato_ref),
        feature("horns", "horns", "Red horns", yamato_ref),
        feature("jewelry", "earrings", "Gold hoop earrings", yamato_ref),
        feature("dress", "kimono", "Current sleeveless kimono-derived garment", yamato_ref),
        feature("sleeves", "sleeveless", "Sleeveless current outfit", yamato_ref),
        feature("footwear", "sandals", "Sandals", yamato_ref),
    ]
    write_seed(
        "yamato_one_piece.json",
        yamato,
        [source("e621", yamato, yamato_excerpt)],
        default_profile(
            yamato,
            "Current One Piece appearance",
            "Current outfit only. Earlier long-sleeved kimono, disguise, and transformed wolf form are separate appearances. Hair, horns, earrings, clothing, and footwear details come from the e621 wiki; only accepted candidate features are published.",
            yamato_features,
        ),
    )
finally:
    con.close()

print("wrote umbreon.json, mostima_arknights.json, curren_chan_umamusume.json, yamato_one_piece.json")
