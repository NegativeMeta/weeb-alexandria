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
    hilbert = "hilbert_(pokemon)"
    hilbert_texts = {site: body(con, site, hilbert) for site in ("danbooru", "gelbooru")}
    hilbert_refs = (f"danbooru:wiki:{hilbert}", f"gelbooru:wiki:{hilbert}")
    hilbert_excerpt = lambda text: span(
        text, "He has [[brown eyes]]", "and carries a [[messenger bag]]."
    )
    write_seed(
        "hilbert_pokemon.json",
        hilbert,
        [source(site, hilbert, hilbert_excerpt(text)) for site, text in hilbert_texts.items()],
        profile(
            hilbert,
            "Hilbert's default Pokémon Black and White appearance",
            "Both local wikis describe the standard player-character design. The manga counterpart and Pokémon Masters EX outfits are listed separately and are not combined with this default profile.",
            [
                feature("accessories", "black_belt", "Black belt", *hilbert_refs),
                feature("accessories", "belt_buckle", "Silver metal belt buckle", *hilbert_refs),
                feature("accessories", "poke_ball_print", "Poké Ball print on the hat", *hilbert_refs),
                feature("eyes", "brown_eyes", "Brown eyes", *hilbert_refs),
                feature("footwear", "red_footwear", "Red footwear", "danbooru:wiki:hilbert_(pokemon)"),
                feature("footwear", "shoes", "Red shoes", *hilbert_refs),
                feature("hair", "brown_hair", "Brown hair", *hilbert_refs),
                feature("hair", "short_hair", "Short hair", *hilbert_refs),
                feature("headwear", "hat", "Red hat with a Poké Ball print", *hilbert_refs),
                feature("jacket", "blue_jacket", "Blue jacket", *hilbert_refs),
                feature("lower_body", "grey_pants", "Grey pants", *hilbert_refs),
                feature("sleeves", "long_sleeves", "Long sleeves", *hilbert_refs),
                feature("upper_body", "black_shirt", "Black T-shirt worn under the jacket", *hilbert_refs),
            ],
        ),
    )

    makoto = "kino_makoto"
    makoto_texts = {site: body(con, site, makoto) for site in ("danbooru", "gelbooru")}
    makoto_ref = "gelbooru:wiki:kino_makoto"
    makoto_excerpt = lambda text: span(
        text, "A brown-haired girl", "From danbooru.donmai.us/wiki_pages/12123"
    )
    write_seed(
        "kino_makoto.json",
        makoto,
        [source("gelbooru", makoto, makoto_excerpt(makoto_texts["gelbooru"]))],
        profile(
            makoto,
            "Makoto Kino's described everyday appearance",
            "The accepted local candidate is her pink rose earrings. The same Gelbooru description mentions a sea-green hair tie, but that trait is missing from the accepted candidate snapshot and is left for a future extractor or variant pass.",
            [
                feature("jewelry", "earrings", "Pink rose earrings", makoto_ref),
            ],
        ),
    )
finally:
    con.close()
