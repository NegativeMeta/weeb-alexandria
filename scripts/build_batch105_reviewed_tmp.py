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
    warspite = "warspite_(kancolle)"
    warspite_texts = {site: body(con, site, warspite) for site in ("danbooru", "gelbooru")}
    warspite_refs = (f"danbooru:wiki:{warspite}", f"gelbooru:wiki:{warspite}")
    warspite_excerpt = lambda text: span(
        text, "She has [[long hair|long]]", "a [[scepter]]-like mast in her right hand."
    )
    write_seed(
        "warspite_kancolle.json",
        warspite,
        [source(site, warspite, warspite_excerpt(text)) for site, text in warspite_texts.items()],
        profile(
            warspite,
            "Warspite's standard Kantai Collection appearance",
            "Both local descriptions agree on the white off-shoulder dress, half-up braid, crown-side hairband and legwear. The prose places the red rose ribbon at the front of the dress; that candidate was omitted because the snapshot classifies ribbons only as hair accessories.",
            [
                feature("dress", "white_dress", "White off-shoulder dress", *warspite_refs),
                feature("eyes", "blue_eyes", "Blue eyes", *warspite_refs),
                feature("footwear", "black_footwear", "Black footwear", *warspite_refs),
                feature("footwear", "mary_janes", "Black Mary Jane shoes", *warspite_refs),
                feature("hair", "blonde_hair", "Long blonde hair", *warspite_refs),
                feature("hair", "long_hair", "Long hair", *warspite_refs),
                feature("hair_accessory", "braid", "Braid", *warspite_refs),
                feature("hair_accessory", "hairband", "Black hairband with a mini crown", *warspite_refs),
                feature("hair_accessory", "half_up_braid", "Half-up braid", *warspite_refs),
                feature("legwear", "garter_straps", "Garter straps", *warspite_refs),
                feature("legwear", "thighhighs", "White thigh-highs", *warspite_refs),
                feature("neck", "necklace", "A couple of silver necklaces", *warspite_refs),
                feature("sleeves", "long_sleeves", "Long sleeves", *warspite_refs),
            ],
        ),
    )

    lysithea = "lysithea_von_ordelia"
    lysithea_texts = {site: body(con, site, lysithea) for site in ("danbooru", "gelbooru")}
    lysithea_refs = (f"danbooru:wiki:{lysithea}", f"gelbooru:wiki:{lysithea}")
    lysithea_excerpt = lambda text: span(
        text, "She has [[long_hair|long]]", "[[flat_chest|flat-chested]]."
    )
    write_seed(
        "lysithea_von_ordelia.json",
        lysithea,
        [source(site, lysithea, lysithea_excerpt(text)) for site, text in lysithea_texts.items()],
        profile(
            lysithea,
            "Lysithea's base appearance",
            "The base character prose describes long white hair and pink eyes. Winter, summerwear, timeskip and other listed outfits are distinct appearance variants and are not merged into this base profile.",
            [
                feature("eyes", "pink_eyes", "Pink eyes", *lysithea_refs),
                feature("hair", "long_hair", "Long hair", *lysithea_refs),
                feature("hair", "white_hair", "White hair", *lysithea_refs),
            ],
        ),
    )

    mayano = "mayano_top_gun_(umamusume)"
    mayano_texts = {site: body(con, site, mayano) for site in ("danbooru", "gelbooru")}
    mayano_refs = (f"danbooru:wiki:{mayano}", f"gelbooru:wiki:{mayano}")
    mayano_excerpt = {
        "danbooru": lambda text: span(
            text,
            "A little maverick of a throughbred",
            "* !post #3076236: [[Tracen School Uniform]]",
        ),
        "gelbooru": lambda text: span(
            text,
            "A little Maverick of a throughbred",
            "* !post #3076236: [[Tracen School Uniform]]",
        ),
    }
    write_seed(
        "mayano_top_gun_umamusume.json",
        mayano,
        [source(site, mayano, mayano_excerpt[site](text)) for site, text in mayano_texts.items()],
        profile(
            mayano,
            "Mayano Top Gun in the Tracen school uniform",
            "The local page identifies Mayano as a horse girl and explicitly lists the Tracen School Uniform as an appearance. Other appearance entries list distinct racing, casual and event outfits without describing their visual details.",
            [
                feature("dress", "tracen_school_uniform", "Tracen School Uniform", *mayano_refs),
                feature("species", "horse_girl", "Horse girl", *mayano_refs),
            ],
        ),
    )

    kanon = "shibuya_kanon"
    kanon_texts = {site: body(con, site, kanon) for site in ("danbooru", "gelbooru")}
    kanon_refs = (f"danbooru:wiki:{kanon}", f"gelbooru:wiki:{kanon}")
    kanon_excerpt = lambda text: span(
        text, "She has [[long hair|long]]", "[[purple eyes]]."
    )
    write_seed(
        "shibuya_kanon.json",
        kanon,
        [source(site, kanon, kanon_excerpt(text)) for site, text in kanon_texts.items()],
        profile(
            kanon,
            "Shibuya Kanon's usual appearance",
            "Both local wikis describe orange hair and purple eyes. The Danbooru page adds that her hair flips up to the left and describes its length as long or medium.",
            [
                feature("eyes", "purple_eyes", "Purple eyes", *kanon_refs),
                feature("hair", "long_hair", "Long hair (source also allows medium length)", *kanon_refs),
                feature("hair", "medium_hair", "Medium-length hair (source also allows long length)", *kanon_refs),
                feature("hair", "orange_hair", "Orange hair", *kanon_refs),
                feature("hair_accessory", "flipped_bangs", "Bangs flipped up to the left", "danbooru:wiki:shibuya_kanon"),
            ],
        ),
    )

    swan = "black_swan_(honkai:_star_rail)"
    swan_texts = {site: body(con, site, swan) for site in ("danbooru", "gelbooru")}
    swan_refs = (f"danbooru:wiki:{swan}", f"gelbooru:wiki:{swan}")
    swan_excerpt = {
        "danbooru": lambda text: span(text, "She is portrayed with [[long hair|long]]", "and a [[purple veil]]."),
        "gelbooru": lambda text: span(text, "She is portrayed with [[long hair|long]]", "and a purple [[veil]]."),
    }
    write_seed(
        "black_swan_honkai_star_rail.json",
        swan,
        [source(site, swan, swan_excerpt[site](text)) for site, text in swan_texts.items()],
        profile(
            swan,
            "Black Swan's default Honkai: Star Rail appearance",
            "Both local wikis describe her default outfit. The purple veil is explicit in the source but lacks an accepted candidate row, so it is kept out of this structured feature set.",
            [
                feature("dress", "purple_dress", "Skin-tight purple dress", *swan_refs),
                feature("eyes", "purple_eyes", "Purple eyes", *swan_refs),
                feature("footwear", "black_boots", "Black boots", "danbooru:wiki:black_swan_(honkai:_star_rail)"),
                feature("footwear", "thigh_boots", "Black thigh boots", "danbooru:wiki:black_swan_(honkai:_star_rail)"),
                feature("gloves", "black_gloves", "Black gloves", *swan_refs),
                feature("hair", "long_hair", "Long hair", *swan_refs),
                feature("hair", "purple_hair", "Light purple hair", *swan_refs),
                feature("legwear", "black_pantyhose", "Black pantyhose", *swan_refs),
                feature("sleeves", "detached_sleeves", "Detached sleeves", *swan_refs),
            ],
        ),
    )
finally:
    con.close()
