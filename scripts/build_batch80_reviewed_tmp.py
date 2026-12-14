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


def excerpt(con: sqlite3.Connection, site: str, title: str, start_marker: str, end_marker: str) -> str:
    text = body(con, site, title)
    start = text.index(start_marker)
    end = text.index(end_marker, start)
    value = text[start:end].strip()
    if not value or value not in text:
        raise RuntimeError(f"excerpt is not literal source text: {site}:{title}")
    return value


def source(site: str, title: str, text: str) -> dict:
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
        "excerpt": text,
        "captured_at": CAPTURED,
    }


def feature(facet: str, tag: str, value: str, ref: str) -> dict:
    return {"facet": facet, "canonical_tag": tag, "value": value, "source_refs": [ref]}


def profile(character: str, features: list[dict], notes: str, display_name: str = "Default appearance") -> dict:
    return {
        "appearance_key": f"{character}::default",
        "variant_tag": character,
        "display_name": display_name,
        "appearance_kind": "default",
        "is_default": True,
        "status": "published",
        "confidence": "high",
        "provenance": "danbooru_gelbooru_wiki_reviewed",
        "notes": notes,
        "features": features,
    }


con = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
try:
    seeds = []

    lopunny = "lopunny"
    lopunny_text = excerpt(
        con, "e621", lopunny,
        "Lopunny[/b] (Japanese:",
        "\n\nLopunny should usually be tagged",
    )
    lopunny_ref = f"e621:wiki:{lopunny}"
    seeds.append(("lopunny.json", {
        "character_tag": lopunny,
        "sources": [source("e621", lopunny, lopunny_text)],
        "profiles": [profile(lopunny, [
            feature("eyes", "pink_eyes", "Pink eyes with black sclera", lopunny_ref),
            feature("tail", "tail", "Short, round tail", lopunny_ref),
        ], "Base Lopunny species design only. Mega Lopunny and anthropomorphic or humanoid fan interpretations are kept separate.")],
    }))

    illustrious = "illustrious_(azur_lane)"
    illustrious_text = excerpt(
        con, "danbooru", illustrious,
        "She is portrayed as an elegant lady",
        "\r\n\r\nh4. Appearance",
    )
    illustrious_ref = f"danbooru:wiki:{illustrious}"
    seeds.append(("illustrious_azur_lane.json", {
        "character_tag": illustrious,
        "sources": [source("danbooru", illustrious, illustrious_text)],
        "profiles": [profile(illustrious, [
            feature("dress", "strapless_dress", "Strapless dress", illustrious_ref),
            feature("dress", "white_dress", "White dress", illustrious_ref),
            feature("headwear", "sun_hat", "Sun hat", illustrious_ref),
            feature("headwear", "white_hat", "White hat", illustrious_ref),
            feature("gloves", "white_gloves", "White gloves", illustrious_ref),
            feature("gloves", "elbow_gloves", "Elbow-length gloves", illustrious_ref),
            feature("legwear", "white_thighhighs", "White thigh-high stockings", illustrious_ref),
        ], "Default outfit only; the named skins, Muse form, and Little Illustrious are separate appearances.")],
    }))

    elysia = "elysia_(herrscher_of_human:_ego)_(honkai_impact)"
    elysia_text = excerpt(
        con, "danbooru", elysia,
        "Her default Herrscher of Human: Ego battlesuit consists",
        "\r\n\r\nAccompanied by",
    )
    elysia_ref = f"danbooru:wiki:{elysia}"
    seeds.append(("elysia_herrscher_human_ego.json", {
        "character_tag": elysia,
        "sources": [source("danbooru", elysia, elysia_text)],
        "profiles": [profile(elysia, [
            feature("dress", "sleeveless_dress", "Sleeveless dress", elysia_ref),
            feature("dress", "white_dress", "White dress", elysia_ref),
            feature("lower_body", "shorts", "Black shorts-like bottom", elysia_ref),
            feature("gloves", "white_gloves", "White gloves", elysia_ref),
            feature("footwear", "knee_boots", "Knee-high boots", elysia_ref),
            feature("footwear", "white_shoes", "White footwear", elysia_ref),
            feature("headwear", "halo", "Halo of crystal shards", elysia_ref),
        ], "Herrscher of Human: Ego battlesuit only; Peachy Spring, summer suits, and other Elysia designs are separate.", "Herrscher of Human: Ego battlesuit")],
    }))

    rina = "tennoji_rina"
    rina_text = excerpt(
        con, "danbooru", rina,
        "She has [[yellow eyes]]",
        "\r\n\r\nHer birthday is",
    )
    rina_ref = f"danbooru:wiki:{rina}"
    seeds.append(("tennoji_rina.json", {
        "character_tag": rina,
        "sources": [source("danbooru", rina, rina_text)],
        "profiles": [profile(rina, [
            feature("eyes", "yellow_eyes", "Yellow eyes", rina_ref),
            feature("hair", "medium_hair", "Medium-length hair", rina_ref),
            feature("hair", "pink_hair", "Pink hair", rina_ref),
            feature("hair", "kishimen_hair", "Kishimen-style hair", rina_ref),
            feature("hair_accessory", "blunt_bangs", "Blunt bangs", rina_ref),
            feature("hair_accessory", "ahoge", "Ahoge", rina_ref),
            feature("jacket", "blue_jacket", "Blue jacket", rina_ref),
            feature("jacket", "hooded_jacket", "Hooded jacket", rina_ref),
            feature("sleeves", "sleeves_past_fingers", "Sleeves extending past her fingers", rina_ref),
        ], "Signature blue hooded jacket and stable character traits. School uniforms and song-specific costumes remain separate; her Rina-chan Board is not included because it has no accepted candidate here.")],
    }))

    OUT.mkdir(parents=True, exist_ok=True)
    for name, seed in seeds:
        path = OUT / name
        if path.exists():
            raise FileExistsError(path)
        path.write_text(json.dumps(seed, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(path)
finally:
    con.close()
