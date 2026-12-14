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
    maya = "maya_(kancolle)"
    maya_texts = {site: body(con, site, maya) for site in ("danbooru", "gelbooru")}
    maya_refs = (f"danbooru:wiki:{maya}", f"gelbooru:wiki:{maya}")
    maya_excerpt = lambda text: span(
        text,
        "She has [[blue eyes]]",
        "and a belt around her waist.",
    )
    write_seed(
        "maya_kancolle.json",
        maya,
        [source(site, maya, maya_excerpt(text)) for site, text in maya_texts.items()],
        profile(
            maya,
            "Maya's standard Kantai Collection appearance",
            "This profile captures Maya's standard serafuku appearance. The page separately describes Kai Ni's altered midriff-baring uniform and headwear; those traits are not mixed into this default profile.",
            [
                feature("eyes", "blue_eyes", "Blue eyes", *maya_refs),
                feature("hair", "short_hair", "Short hair", *maya_refs),
                feature("hair", "brown_hair", "Brown hair", *maya_refs),
                feature("hair_accessory", "x_hair_ornament", "X-shaped hair ornament", *maya_refs),
                feature("hair_accessory", "hairclip", "Hairclip", *maya_refs),
                feature("headwear", "headgear", "Mast-like headgear", *maya_refs),
                feature("dress", "serafuku", "Blue sleeveless serafuku with a white pleated skirt", *maya_refs),
                feature("gloves", "black_gloves", "Black gloves", *maya_refs),
                feature("lower_body", "pleated_skirt", "White pleated skirt", *maya_refs),
                feature("sleeves", "sleeveless", "Sleeveless top", *maya_refs),
                feature("accessories", "belt", "Belt around the waist", *maya_refs),
            ],
        ),
    )

    laffey = "laffey_(azur_lane)"
    laffey_texts = {site: body(con, site, laffey) for site in ("danbooru", "gelbooru")}
    laffey_refs = (f"danbooru:wiki:{laffey}", f"gelbooru:wiki:{laffey}")
    laffey_excerpt = lambda site, text: span(
        text,
        "She is a petite girl",
        "a [[pink jacket]]."
        if site == "danbooru"
        else "a [[pink_jacket|pink]] [[jacket]].",
    )
    write_seed(
        "laffey_azur_lane.json",
        laffey,
        [source(site, laffey, laffey_excerpt(site, text)) for site, text in laffey_texts.items()],
        profile(
            laffey,
            "Laffey's default Azur Lane appearance",
            "Both local wikis describe the default design. The thigh-highs or thigh boots are artist-dependent; the default profile records the explicitly described white thigh-highs and rudders attached to the footwear.",
            [
                feature("body", "petite", "Petite build", *laffey_refs),
                feature("ears", "fake_animal_ears", "Fake rabbit ears", *laffey_refs),
                feature("ears", "rabbit_ears", "Rabbit ears", *laffey_refs),
                feature("eyes", "red_eyes", "Red eyes", *laffey_refs),
                feature("footwear", "rudder_footwear", "Footwear with attached rudders", *laffey_refs),
                feature("hair", "white_hair", "White hair", *laffey_refs),
                feature("hair_accessory", "twintails", "Fluffy twin tails", *laffey_refs),
                feature("hair_accessory", "hairband", "Hairband with fake rabbit ears", *laffey_refs),
                feature("jacket", "pink_jacket", "Pink jacket", *laffey_refs),
                feature("legwear", "white_thighhighs", "White thigh-highs", *laffey_refs),
                feature("lower_body", "red_skirt", "Red skirt", *laffey_refs),
                feature("lower_body", "pleated_skirt", "Pleated skirt", *laffey_refs),
            ],
        ),
    )

    leon = "leon_(pokemon)"
    leon_texts = {site: body(con, site, leon) for site in ("danbooru", "gelbooru")}
    leon_refs = (f"danbooru:wiki:{leon}", f"gelbooru:wiki:{leon}")
    leon_excerpt = lambda text: span(
        text, "He has [[dark-skinned male|dark skin]]", "and [[shoes]]."
    )
    write_seed(
        "leon_pokemon.json",
        leon,
        [source(site, leon, leon_excerpt(text)) for site, text in leon_texts.items()],
        profile(
            leon,
            "Leon's default Pokémon Sword and Shield appearance",
            "The profile records traits described for Leon's default champion uniform. The cape's extracted facet is not used because the source mapping classifies it as headwear; the profile keeps only the clearly supported cap, hair, eyes, shirt, gloves, shorts, and print details.",
            [
                feature("eyes", "yellow_eyes", "Yellow eyes with white pupils", *leon_refs),
                feature("footwear", "shoes", "Shoes", *leon_refs),
                feature("gloves", "partially_fingerless_gloves", "Partially fingerless glove", *leon_refs),
                feature("gloves", "single_glove", "Single glove", *leon_refs),
                feature("hair", "facial_hair", "Facial hair", *leon_refs),
                feature("hair", "long_hair", "Long hair", *leon_refs),
                feature("hair", "purple_hair", "Purple hair", *leon_refs),
                feature("headwear", "baseball_cap", "Baseball cap", *leon_refs),
                feature("lower_body", "short_shorts", "Short shorts", *leon_refs),
                feature("lower_body", "white_shorts", "White shorts", *leon_refs),
                feature("sleeves", "short_sleeves", "Short sleeves", *leon_refs),
                feature("upper_body", "shirt", "Shirt", *leon_refs),
                feature("accessories", "shield_print", "Shield print on the shirt", "gelbooru:wiki:leon_(pokemon)"),
                feature("accessories", "sword_print", "Sword print on the shirt", "gelbooru:wiki:leon_(pokemon)"),
            ],
        ),
    )

    changli = "changli_(wuthering_waves)"
    changli_texts = {site: body(con, site, changli) for site in ("danbooru", "gelbooru")}
    changli_refs = (f"danbooru:wiki:{changli}", f"gelbooru:wiki:{changli}")
    changli_excerpt = lambda text: span(
        text,
        "[[Tacet Mark (Wuthering Waves)|]] location: underboob",
        "[[Tacet Mark (Wuthering Waves)|]] location: underboob",
    )
    write_seed(
        "changli_wuthering_waves.json",
        changli,
        [source(site, changli, changli_excerpt(text)) for site, text in changli_texts.items()],
        profile(
            changli,
            "Changli's default appearance",
            "The local appearance page gives the Tacet Mark's location but does not describe other clothing or physical traits. The ring candidate is unsupported by the prose and is excluded.",
            [
                feature("jewelry", "tacet_mark_(wuthering_waves)", "Tacet Mark located below the bust", *changli_refs),
            ],
        ),
    )
finally:
    con.close()
