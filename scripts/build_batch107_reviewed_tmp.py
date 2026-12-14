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
        return
    path.write_text(
        json.dumps({"character_tag": character, "sources": sources, "profiles": [value]}, ensure_ascii=False, indent=2)
        + "\n",
        encoding="utf-8",
    )


con = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
try:
    toki = "tokitsukaze_(kancolle)"
    toki_texts = {site: body(con, site, toki) for site in ("danbooru", "gelbooru")}
    toki_refs = (f"danbooru:wiki:{toki}", f"gelbooru:wiki:{toki}")
    toki_excerpt = lambda text: span(
        text,
        "She has [[brown eyes]]",
        "and others.",
    )
    write_seed(
        "tokitsukaze_kancolle.json",
        toki,
        [source(site, toki, toki_excerpt(text)) for site, text in toki_texts.items()],
        profile(
            toki,
            "Tokitsukaze's standard Kantai Collection appearance",
            "The wikis describe black hair with light grey streaks at the back, a smokestack-like hat, a tied shirt, black low-leg pantyhose and red rudder heels. High stockings are an artist-dependent alternative and are excluded from this default profile. The shirt knot is compared to a dog tail but is not a literal tail feature.",
            [
                feature("eyes", "brown_eyes", "Brown eyes", *toki_refs),
                feature("footwear", "red_footwear", "Red footwear", "danbooru:wiki:tokitsukaze_(kancolle)"),
                feature("footwear", "rudder_footwear", "Rudder-like footwear", *toki_refs),
                feature("footwear", "shoes", "Red high-heeled shoes", *toki_refs),
                feature("hair", "black_hair", "Black hair", *toki_refs),
                feature("hair", "grey_hair", "Light grey streaks at the back of her hair", *toki_refs),
                feature("hair", "short_hair", "Short hair", *toki_refs),
                feature("hair_accessory", "short_hair_with_long_locks", "Short hair with long locks", *toki_refs),
                feature("hair_accessory", "sidelocks", "Long sidelocks", *toki_refs),
                feature("headwear", "hat", "Small smokestack-like hat tilted left", *toki_refs),
                feature("legwear", "black_pantyhose", "Black pantyhose", *toki_refs),
                feature("legwear", "lowleg_pantyhose", "Low-leg pantyhose", *toki_refs),
                feature("legwear", "panties_under_pantyhose", "White side-tie panties under pantyhose", *toki_refs),
                feature("legwear", "pantyhose", "Pantyhose", *toki_refs),
                feature("upper_body", "shirt", "Shirt tied in a knot at the left hip", *toki_refs),
                feature("upper_body", "tied_shirt", "Tied shirt", *toki_refs),
            ],
        ),
    )

    rowlet = "rowlet"
    rowlet_text = body(con, "e621", rowlet)
    rowlet_ref = "e621:wiki:rowlet"
    rowlet_excerpt = span(
        rowlet_text,
        "is a small, [[avian]] Pokémon resembling a young",
        "Additional leaves form its tail and line the undersides of its [[wings]].",
    )
    write_seed(
        "rowlet.json",
        rowlet,
        [source("e621", rowlet, rowlet_excerpt)],
        profile(
            rowlet,
            "Rowlet's standard appearance",
            "The detailed e621 wiki describes the bowtie-like chest leaves, black eyes, wings and leaf tail. Several additional feather and beak details have no accepted candidate rows in this snapshot.",
            [
                feature("accessories", "bow", "Two chest leaves arranged like a bowtie", rowlet_ref),
                feature("eyes", "black_eyes", "Large black eyes", rowlet_ref),
                feature("props", "leaf", "Two leaves on the chest", rowlet_ref),
                feature("tail", "tail", "Tail formed from leaves", rowlet_ref),
                feature("wings", "wings", "Wings with leaves along their undersides", rowlet_ref),
            ],
        ),
    )

    gengar = "gengar"
    gengar_text = body(con, "e621", gengar)
    gengar_ref = "e621:wiki:gengar"
    gengar_excerpt = span(
        gengar_text,
        "Gengar is a dark purple, bipedal Pokémon",
        "It also has a stubby tail.",
    )
    write_seed(
        "gengar.json",
        gengar,
        [source("e621", gengar, gengar_excerpt)],
        profile(
            gengar,
            "Gengar's standard appearance",
            "The e621 wiki explicitly describes red eyes and a stubby tail. Hat and ring candidates are false positives from unrelated words in the wiki text.",
            [
                feature("eyes", "red_eyes", "Red eyes", gengar_ref),
                feature("tail", "tail", "Stubby tail", gengar_ref),
            ],
        ),
    )

    ririmu = "makaino_ririmu"
    ririmu_texts = {site: body(con, site, ririmu) for site in ("danbooru", "gelbooru")}
    ririmu_refs = (f"danbooru:wiki:{ririmu}", f"gelbooru:wiki:{ririmu}")
    ririmu_excerpt = {
        "danbooru": lambda text: span(
            text,
            "She is portrayed with [[grey hair|grey]]",
            "* !post #9177850: [[Makaino Ririmu (4th costume)|Current default]]: Serafuku",
        ),
        "gelbooru": lambda text: span(
            text,
            "She is portrayed with [[short hair|short]]",
            "* [[Makaino Ririmu (4th costume)|Serafuku/current default]]",
        ),
    }
    write_seed(
        "makaino_ririmu.json",
        ririmu,
        [source(site, ririmu, ririmu_excerpt[site](text)) for site, text in ririmu_texts.items()],
        profile(
            ririmu,
            "Makaino Ririmu's current default Serafuku appearance",
            "The pages identify Serafuku as her current default and describe pointy ears, demon wings, red eyes, short hair, an ahoge and curled horns. Danbooru also notes alternate brown/grey hair and pink eyes; those alternatives are represented with separate accepted hair/eye tags. Distinct costumes remain separate future appearances.",
            [
                feature("dress", "serafuku", "Current default Serafuku", *ririmu_refs),
                feature("ears", "pointy_ears", "Pointy ears", *ririmu_refs),
                feature("eyes", "red_eyes", "Red eyes", *ririmu_refs),
                feature("eyes", "pink_eyes", "Pink eyes in some depictions", "danbooru:wiki:makaino_ririmu"),
                feature("hair", "brown_hair", "Brown hair in some depictions", "danbooru:wiki:makaino_ririmu"),
                feature("hair", "grey_hair", "Grey hair", *ririmu_refs),
                feature("hair", "short_hair", "Short hair", "gelbooru:wiki:makaino_ririmu"),
                feature("hair_accessory", "ahoge", "Red ahoge", "gelbooru:wiki:makaino_ririmu"),
                feature("horns", "curled_horns", "Red curled horns", "gelbooru:wiki:makaino_ririmu"),
                feature("wings", "demon_wings", "Red demon wings", *ririmu_refs),
            ],
        ),
    )
finally:
    con.close()
