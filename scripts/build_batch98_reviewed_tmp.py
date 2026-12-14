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
    rover = "female_rover_(wuthering_waves)"
    rover_texts = {site: body(con, site, rover) for site in ("danbooru", "gelbooru")}
    rover_refs = (f"danbooru:wiki:{rover}", f"gelbooru:wiki:{rover}")
    rover_excerpt = lambda text: span(
        text, "[[Tacet Mark (Wuthering Waves)|]] location: right hand", "right hand"
    )
    write_seed(
        "female_rover_wuthering_waves.json",
        rover,
        [source(site, rover, rover_excerpt(text)) for site, text in rover_texts.items()],
        profile(
            rover,
            "Default Rover appearance",
            "The local wikis do not describe Rover's outfit or general features; they locate her Tacet Mark on the right hand. Perpetual Spark is listed as a separate costume.",
            [feature("markings", "tacet_mark_(wuthering_waves)", "Tacet Mark on the right hand", *rover_refs)],
        ),
    )

    satoko = "houjou_satoko"
    satoko_texts = {site: body(con, site, satoko) for site in ("danbooru", "gelbooru")}
    satoko_refs = (f"danbooru:wiki:{satoko}", f"gelbooru:wiki:{satoko}")
    satoko_excerpt = lambda text: span(
        text, "She has [[purple eyes]]", "[[short shorts]]."
    )
    write_seed(
        "houjou_satoko.json",
        satoko,
        [source(site, satoko, satoko_excerpt(text)) for site, text in satoko_texts.items()],
        profile(
            satoko,
            "Satoko's school-uniform appearance",
            "This profile uses Satoko's school attire. Her source describes purple eyes as usual, with red or pink eyes in some drawings; her casual outfit is a separate tucked-in pink sleeveless shirt and blue short shorts.",
            [
                feature("eyes", "purple_eyes", "Usual purple eyes", *satoko_refs),
                feature("eyes", "red_eyes", "Red eyes in some drawings", *satoko_refs),
                feature("eyes", "pink_eyes", "Pink eyes in some drawings", *satoko_refs),
                feature("hair", "short_hair", "Short hair", *satoko_refs),
                feature("hair", "blonde_hair", "Blonde hair", *satoko_refs),
                feature("hair_accessory", "black_hairband", "Black hairband", *satoko_refs),
                feature("dress", "green_dress", "Green school dress", *satoko_refs),
                feature("dress", "sailor_dress", "Sailor-style dress", *satoko_refs),
                feature("neck", "white_sailor_collar", "White sailor collar", *satoko_refs),
                feature("legwear", "black_pantyhose", "Black pantyhose", *satoko_refs),
            ],
        ),
    )

    basil = "basil_(faraway)_(omori)"
    basil_texts = {site: body(con, site, basil) for site in ("danbooru", "gelbooru")}
    basil_refs = (f"danbooru:wiki:{basil}", f"gelbooru:wiki:{basil}")
    basil_excerpt = lambda text: span(
        text, "He has short [[blonde hair]]", "[[green vest]]."
    )
    write_seed(
        "basil_faraway_omori.json",
        basil,
        [source(site, basil, basil_excerpt(text)) for site, text in basil_texts.items()],
        profile(
            basil,
            "Basil's Faraway Town appearance",
            "Both local wikis describe this real-world Faraway Town look. The preteen Faraway version and the listed birthday and hospital-gown outfits are separate appearances.",
            [
                feature("hair", "blonde_hair", "Short blonde hair", *basil_refs),
                feature("hair_accessory", "hair_flower", "Pink flower in his hair", *basil_refs),
                feature("upper_body", "collared_shirt", "Collared shirt", *basil_refs),
                feature("jacket", "green_vest", "Green vest", *basil_refs),
            ],
        ),
    )

    ginko = "momose_ginko"
    ginko_texts = {site: body(con, site, ginko) for site in ("danbooru", "gelbooru")}
    ginko_refs = (f"danbooru:wiki:{ginko}", f"gelbooru:wiki:{ginko}")
    ginko_excerpt = lambda text: span(
        text, "She has [[green eyes]]", "[[black pantyhose]] with her [[hasu no sora school uniform|school uniform]]."
    )
    write_seed(
        "momose_ginko.json",
        ginko,
        [source(site, ginko, ginko_excerpt(text)) for site, text in ginko_texts.items()],
        profile(
            ginko,
            "Ginko's Hasu no Sora school-uniform appearance",
            "Both local wikis agree on Ginko's green eyes, greenish-black short hair, blunt bangs, flower ornaments, school uniform, and black pantyhose. The wiki lists many named summer and winter costumes as separate looks.",
            [
                feature("eyes", "green_eyes", "Green eyes", *ginko_refs),
                feature("hair", "black_hair", "Black hair with a green tint", *ginko_refs),
                feature("hair", "green_hair", "Greenish hair", *ginko_refs),
                feature("hair", "short_hair", "Short hair", *ginko_refs),
                feature("hair_accessory", "blunt_bangs", "Blunt bangs", *ginko_refs),
                feature("hair_accessory", "hair_flower", "Hair flower on the left", *ginko_refs),
                feature("hair_accessory", "flower_knot", "Flower knot on the left", *ginko_refs),
                feature("dress", "hasu_no_sora_school_uniform", "Hasu no Sora school uniform", *ginko_refs),
                feature("legwear", "black_pantyhose", "Black pantyhose", *ginko_refs),
            ],
        ),
    )
finally:
    con.close()
