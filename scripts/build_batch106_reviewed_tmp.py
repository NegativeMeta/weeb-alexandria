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
    raccoon = "common_raccoon_(kemono_friends)"
    raccoon_texts = {site: body(con, site, raccoon) for site in ("danbooru", "gelbooru")}
    raccoon_refs = (f"danbooru:wiki:{raccoon}", f"gelbooru:wiki:{raccoon}")
    raccoon_excerpt = lambda text: span(
        text, "A [[Kemono Friends]] character.", "A [[raccoon girl]]."
    )
    write_seed(
        "common_raccoon_kemono_friends.json",
        raccoon,
        [source(site, raccoon, raccoon_excerpt(text)) for site, text in raccoon_texts.items()],
        profile(
            raccoon,
            "Common Raccoon's Kemono Friends appearance",
            "Both local wikis identify her as a raccoon girl. The hat mentioned elsewhere is Kaban's hat that Common Raccoon believes was stolen, not something the page says she wears.",
            [feature("species", "raccoon_girl", "Raccoon girl", *raccoon_refs)],
        ),
    )

    urakaze = "urakaze_(kancolle)"
    urakaze_texts = {site: body(con, site, urakaze) for site in ("danbooru", "gelbooru")}
    urakaze_refs = (f"danbooru:wiki:{urakaze}", f"gelbooru:wiki:{urakaze}")
    urakaze_excerpt = lambda text: span(
        text,
        "Urakaze, wears a white and blue button-up",
        "and [[blue eyes]].",
    )
    write_seed(
        "urakaze_kancolle.json",
        urakaze,
        [source(site, urakaze, urakaze_excerpt(text)) for site, text in urakaze_texts.items()],
        profile(
            urakaze,
            "Urakaze's default Kantai Collection appearance",
            "Both local wikis describe her white and blue sailor uniform, rolled sleeves, pleated skirt, elbow gloves, blue hair, sailor hat and blue eyes. Twin buns and the yellow neckerchief are explicit in the prose but lack accepted candidate rows.",
            [
                feature("dress", "serafuku", "White and blue button-up serafuku", *urakaze_refs),
                feature("eyes", "blue_eyes", "Blue eyes", *urakaze_refs),
                feature("gloves", "elbow_gloves", "Elbow gloves", *urakaze_refs),
                feature("hair", "blue_hair", "Medium-length blue hair", *urakaze_refs),
                feature("headwear", "sailor_hat", "Sailor hat", *urakaze_refs),
                feature("legwear", "socks", "White socks", *urakaze_refs),
                feature("legwear", "white_socks", "White socks", "danbooru:wiki:urakaze_(kancolle)"),
                feature("lower_body", "pleated_skirt", "Pleated skirt", *urakaze_refs),
                feature("sleeves", "sleeves_rolled_up", "Rolled-up sleeves", *urakaze_refs),
            ],
        ),
    )

    ethan = "ethan_(pokemon)"
    ethan_texts = {site: body(con, site, ethan) for site in ("danbooru", "gelbooru")}
    ethan_refs = (f"danbooru:wiki:{ethan}", f"gelbooru:wiki:{ethan}")
    ethan_excerpt = lambda text: span(
        text, "He has [[grey eyes]]", "and carries a [[grey bag|grey]] [[backpack]]."
    )
    write_seed(
        "ethan_pokemon.json",
        ethan,
        [source(site, ethan, ethan_excerpt(text)) for site, text in ethan_texts.items()],
        profile(
            ethan,
            "Ethan's Pokémon HeartGold and SoulSilver appearance",
            "Both local wikis describe Ethan's HGSS design. Gold, his Pokémon Adventures counterpart, has separate yellow eyes and goggles and is not merged into this profile. The Pokégear and backpack are explicit but are absent from the accepted candidate snapshot.",
            [
                feature("accessories", "zipper_pull_tab", "Zipper pull tab on the jacket", *ethan_refs),
                feature("eyes", "grey_eyes", "Grey eyes", *ethan_refs),
                feature("footwear", "red_footwear", "Red footwear", "danbooru:wiki:ethan_(pokemon)"),
                feature("footwear", "sneakers", "Red sneakers", *ethan_refs),
                feature("hair", "black_hair", "Black hair", *ethan_refs),
                feature("hair", "short_hair", "Short hair", *ethan_refs),
                feature("headwear", "backwards_hat", "Backwards baseball cap", *ethan_refs),
                feature("headwear", "baseball_cap", "Baseball cap", *ethan_refs),
                feature("jacket", "red_jacket", "Red jacket", *ethan_refs),
                feature("lower_body", "black_pants", "Black pants", *ethan_refs),
                feature("sleeves", "long_sleeves", "Long sleeves", *ethan_refs),
                feature("upper_body", "black_shirt", "Black shirt", *ethan_refs),
            ],
        ),
    )

    saten = "saten_ruiko"
    saten_texts = {site: body(con, site, saten) for site in ("danbooru", "gelbooru")}
    saten_refs = (f"danbooru:wiki:{saten}", f"gelbooru:wiki:{saten}")
    saten_excerpt = lambda text: span(text, "* [b]Physical traits[/b]", "[[hair flower]]")
    write_seed(
        "saten_ruiko.json",
        saten,
        [source(site, saten, saten_excerpt(text)) for site, text in saten_texts.items()],
        profile(
            saten,
            "Saten Ruiko's Toaru appearance",
            "Both local wikis describe her long black hair, blue eyes, medium bust, Sakugawa Middle School uniform and hair flower. The Blue Archive crossover halo and firearm are a separate appearance context and are excluded here.",
            [
                feature("body", "medium_breasts", "Medium breasts", *saten_refs),
                feature("dress", "sakugawa_school_uniform", "Sakugawa Middle School uniform", *saten_refs),
                feature("eyes", "blue_eyes", "Blue eyes", *saten_refs),
                feature("hair", "black_hair", "Black hair", *saten_refs),
                feature("hair", "long_hair", "Long hair", *saten_refs),
                feature("hair_accessory", "hair_flower", "Hair flower", *saten_refs),
            ],
        ),
    )
finally:
    con.close()
