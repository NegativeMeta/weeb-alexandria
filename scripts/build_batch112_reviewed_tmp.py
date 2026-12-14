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


def profile(
    character: str,
    name: str,
    notes: str,
    features: list[dict],
    *,
    variant: str | None = None,
    appearance_kind: str = "default",
) -> dict:
    variant_tag = variant or character
    return {
        "appearance_key": f"{character}::{variant_tag if variant else 'default'}",
        "variant_tag": variant_tag,
        "display_name": name,
        "appearance_kind": appearance_kind,
        "is_default": variant is None,
        "status": "published",
        "confidence": "high",
        "provenance": "local_booru_wiki_reviewed",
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
    shadow = "shadow_the_hedgehog"
    shadow_text = body(con, "danbooru", shadow)
    shadow_excerpt = span(
        shadow_text,
        "He wears hover shoes",
        "both wrists and ankles.",
    )
    shadow_ref = f"danbooru:wiki:{shadow}"
    write_seed(
        "shadow_the_hedgehog.json",
        shadow,
        [source("danbooru", shadow, shadow_excerpt)],
        profile(
            shadow,
            "Shadow the Hedgehog's standard appearance",
            "The Danbooru wiki describes hover shoes and inhibitor rings on both wrists and ankles. The wings candidate comes from Super Shadow/Doom forms, so it is not merged into the standard profile; the official alternate costumes remain separate appearances.",
            [
                feature("footwear", "shoes", "Hover shoes", shadow_ref),
                feature("jewelry", "ring", "Inhibitor rings worn on both wrists and ankles", shadow_ref),
            ],
        ),
    )

    akigumo = "akigumo_(kancolle)"
    akigumo_texts = {site: body(con, site, akigumo) for site in ("danbooru", "gelbooru")}
    akigumo_excerpt = {
        site: span(text, "She wears a [[school uniform]]", "Her iconic [[grin]] is often parodied.")
        for site, text in akigumo_texts.items()
    }
    akigumo_refs = (f"danbooru:wiki:{akigumo}", f"gelbooru:wiki:{akigumo}")
    write_seed(
        "akigumo_kancolle.json",
        akigumo,
        [source(site, akigumo, akigumo_excerpt[site]) for site in ("danbooru", "gelbooru")],
        profile(
            akigumo,
            "Akigumo's standard Kantai Collection appearance",
            "Both local wikis describe her Yuugumo-class school uniform and long brown hair, green eyes, ponytail, brown hair ribbon and mole under the right eye. The casual Fall/Christmas outfits are distinct variants; the promotional bowl, hat, ring and tail rows are accidental substring or scene matches and are excluded.",
            [
                feature("dress", "school_uniform", "Yuugumo-class school uniform", *akigumo_refs),
                feature("eyes", "green_eyes", "Green eyes", *akigumo_refs),
                feature("face", "mole_under_eye", "Mole beneath the right eye (sometimes omitted by fan artists)", *akigumo_refs),
                feature("hair", "brown_hair", "Brown hair", *akigumo_refs),
                feature("hair", "long_hair", "Long hair", *akigumo_refs),
                feature("hair_accessory", "hair_ribbon", "Brown hair ribbon", *akigumo_refs),
                feature("hair_accessory", "ponytail", "Ponytail", *akigumo_refs),
                feature("jacket", "vest", "Vest", *akigumo_refs),
                feature("legwear", "pantyhose", "Pantyhose", *akigumo_refs),
                feature("lower_body", "pleated_skirt", "Pleated skirt", *akigumo_refs),
            ],
        ),
    )

    hoshino = "hoshino_(swimsuit)_(blue_archive)"
    hoshino_text = body(con, "danbooru", hoshino)
    hoshino_excerpt = span(
        hoshino_text,
        "In this costume, Hoshino wears a simple",
        "whale-shaped floatie as seen in the character art.",
    )
    hoshino_ref = f"danbooru:wiki:{hoshino}"
    write_seed(
        "hoshino_swimsuit_blue_archive.json",
        hoshino,
        [source("danbooru", hoshino, hoshino_excerpt)],
        profile(
            hoshino,
            "Hoshino's official summer swimsuit appearance",
            "The Danbooru wiki identifies this tag as Hoshino's official summer costume and describes the white frilled bikini, blue jacket and sunglasses on her head. The ring candidate comes from the unrelated phrase about wearing a school swimsuit and is excluded.",
            [
                feature("face", "glasses", "Sunglasses resting on top of her head", hoshino_ref),
                feature("jacket", "blue_jacket", "Blue jacket", hoshino_ref),
                feature("upper_body", "frilled_bikini", "Frilled bikini", hoshino_ref),
                feature("upper_body", "white_bikini", "White bikini", hoshino_ref),
            ],
        ),
    )

    theresa = "theresa_apocalypse"
    pledge = "theresa_apocalypse_(valkyrie_pledge)"
    pledge_texts = {site: body(con, site, pledge) for site in ("danbooru", "gelbooru")}
    pledge_excerpt = {
        "danbooru": span(
            pledge_texts["danbooru"],
            "The default outfit of [[Honkai Impact 3rd]]'s [[Theresa Apocalypse]]",
            "used by the Schicksal (of which she is a part of).",
        ),
        "gelbooru": span(
            pledge_texts["gelbooru"],
            "Universal Valkyria uniform used by the Schicksal",
            "A very historical piece of clothing.",
        ),
    }
    pledge_refs = (f"danbooru:wiki:{pledge}", f"gelbooru:wiki:{pledge}")
    write_seed(
        "theresa_apocalypse_valkyrie_pledge.json",
        theresa,
        [source(site, pledge, pledge_excerpt[site]) for site in ("danbooru", "gelbooru")],
        profile(
            theresa,
            "Theresa Apocalypse's Valkyrie Pledge appearance",
            "Danbooru identifies Valkyrie Pledge as the outfit Theresa wears when first encountered in Honkai Impact 3rd; both wikis identify it as the Universal Valkyria uniform. The default character page only lists outfits, so this named costume is stored as its own appearance rather than as a generic base look.",
            [
                feature("dress", "black_dress", "Black layer of the nun-themed dress", "danbooru:wiki:theresa_apocalypse_(valkyrie_pledge)"),
                feature("dress", "layered_dress", "Layered nun-themed dress", "danbooru:wiki:theresa_apocalypse_(valkyrie_pledge)"),
                feature("dress", "uniform", "Universal Valkyria uniform", *pledge_refs),
                feature("dress", "white_dress", "White layer of the nun-themed dress", "danbooru:wiki:theresa_apocalypse_(valkyrie_pledge)"),
                feature("footwear", "black_footwear", "Black footwear", "danbooru:wiki:theresa_apocalypse_(valkyrie_pledge)"),
                feature("footwear", "knee_boots", "Knee boots", "danbooru:wiki:theresa_apocalypse_(valkyrie_pledge)"),
                feature("legwear", "kneehighs", "White kneehighs", "danbooru:wiki:theresa_apocalypse_(valkyrie_pledge)"),
                feature("legwear", "white_socks", "White socks", "danbooru:wiki:theresa_apocalypse_(valkyrie_pledge)"),
                feature("sleeves", "long_sleeves", "Long sleeves", "danbooru:wiki:theresa_apocalypse_(valkyrie_pledge)"),
            ],
            variant=pledge,
            appearance_kind="costume",
        ),
    )
finally:
    con.close()
