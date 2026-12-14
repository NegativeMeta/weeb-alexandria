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
    emma = "emma_verde"
    emma_texts = {site: body(con, site, emma) for site in ("danbooru", "gelbooru")}
    emma_excerpt = {
        "danbooru": span(
            emma_texts["danbooru"],
            "She has [[blue eyes]]",
            "Her usual hairstyle consists of [[low twin braids]].",
        ),
        "gelbooru": span(
            emma_texts["gelbooru"],
            "She has freckles",
            "Her image color is Light Green",
        ),
    }
    emma_refs = (f"danbooru:wiki:{emma}", f"gelbooru:wiki:{emma}")
    write_seed(
        "emma_verde.json",
        emma,
        [source(site, emma, emma_excerpt[site]) for site in ("danbooru", "gelbooru")],
        profile(
            emma,
            "Emma Verde's standard appearance",
            "Danbooru describes blue eyes, freckles, brown hair and low twin braids. Her hair is described as long or medium depending on the depiction; performance costumes listed on the page are kept separate.",
            [
                feature("eyes", "blue_eyes", "Blue eyes", "danbooru:wiki:emma_verde"),
                feature("face", "freckles", "Freckles", *emma_refs),
                feature("hair", "brown_hair", "Brown hair", "danbooru:wiki:emma_verde"),
                feature("hair", "long_hair", "Long-haired depictions", "danbooru:wiki:emma_verde"),
                feature("hair", "medium_hair", "Medium-length-haired depictions", "danbooru:wiki:emma_verde"),
                feature("hair_accessory", "low_twin_braids", "Low twin braids", "danbooru:wiki:emma_verde"),
            ],
        ),
    )

    hk = "hk416_(girls'_frontline)"
    hk_text = body(con, "danbooru", hk)
    hk_excerpt = span(
        hk_text,
        "She has [[long hair|long]]",
        "[[black thighhighs]].",
    )
    hk_ref = f"danbooru:wiki:{hk}"
    write_seed(
        "hk416_girls_frontline.json",
        hk,
        [source("danbooru", hk, hk_excerpt)],
        profile(
            hk,
            "HK416's standard Girls' Frontline appearance",
            "The local wiki lists grey, aqua or white hair across depictions; grey is used for the standard profile while other colors remain alternate depictions. It also directly describes green eyes, a black beret, military jacket, plaid skirt and black thighhighs. The Fang row comes from a named skin and the 404 row is squad membership, not species.",
            [
                feature("eyes", "green_eyes", "Green eyes", hk_ref),
                feature("hair", "grey_hair", "Grey hair in the standard appearance", hk_ref),
                feature("hair", "long_hair", "Long hair", hk_ref),
                feature("headwear", "beret", "Black beret", hk_ref),
                feature("jacket", "military_jacket", "Black military jacket", hk_ref),
                feature("legwear", "black_thighhighs", "Black thighhighs", hk_ref),
                feature("lower_body", "plaid_skirt", "Plaid skirt", hk_ref),
            ],
        ),
    )

    tomori = "takamatsu_tomori"
    tomori_text = body(con, "danbooru", tomori)
    tomori_excerpt = span(
        tomori_text,
        "She has [[short hair|short]]",
        "* !post #10595784: [[MyGO!!!!! (bang dream!)|]] Live Costume",
    )
    tomori_ref = f"danbooru:wiki:{tomori}"
    write_seed(
        "takamatsu_tomori.json",
        tomori,
        [source("danbooru", tomori, tomori_excerpt)],
        profile(
            tomori,
            "Takamatsu Tomori's standard appearance",
            "Danbooru describes short grey hair and brown eyes and lists the Haneoka School Uniform as her first appearance, followed by live and casual outfits. Hair and eye traits are supported directly; the named school uniform is recorded without inferring garment colors or construction.",
            [
                feature("dress", "haneoka_school_uniform", "Haneoka School Uniform (named in the appearance list)", tomori_ref),
                feature("eyes", "brown_eyes", "Brown eyes", tomori_ref),
                feature("hair", "grey_hair", "Grey hair", tomori_ref),
                feature("hair", "short_hair", "Short hair", tomori_ref),
            ],
        ),
    )

    erza = "erza_scarlet"
    erza_texts = {site: body(con, site, erza) for site in ("danbooru", "gelbooru")}
    erza_excerpt = {
        "danbooru": span(
            erza_texts["danbooru"],
            "Known for her scarlet [[red hair]]",
            "and has [[large breasts]].",
        ),
        "gelbooru": span(
            erza_texts["gelbooru"],
            "Her standard outfit is some knight armor",
            "She favors swords in combat and is skilled at using more than one type of sword.",
        ),
    }
    erza_refs = (f"danbooru:wiki:{erza}", f"gelbooru:wiki:{erza}")
    write_seed(
        "erza_scarlet.json",
        erza,
        [source(site, erza, erza_excerpt[site]) for site in ("danbooru", "gelbooru")],
        profile(
            erza,
            "Erza Scarlet's standard appearance",
            "Danbooru and Gelbooru support her red hair and armor; Gelbooru names the standard knight armor and miniskirt and her preference for swords. The candidate scar is a substring match from the surname Scarlet, not her guild tattoo, which lacks an accepted candidate row.",
            [
                feature("eyes", "brown_eyes", "Brown eyes", "danbooru:wiki:erza_scarlet"),
                feature("hair", "red_hair", "Red hair", *erza_refs),
                feature("lower_body", "miniskirt", "Miniskirt", "gelbooru:wiki:erza_scarlet"),
                feature("props", "weapon", "Swords", *erza_refs),
                feature("upper_body", "armor", "Knight armor covering the torso", *erza_refs),
            ],
        ),
    )

    sumireko = "usami_sumireko"
    sumireko_texts = {site: body(con, site, sumireko) for site in ("danbooru", "gelbooru")}
    sumireko_excerpt = {
        "danbooru": span(
            sumireko_texts["danbooru"],
            "She has [[short_hair|short]]",
            "white [[bow|hat bow]].",
        ),
        "gelbooru": span(
            sumireko_texts["gelbooru"],
            "She wears red-framed_eyewear",
            "with a Quimbaya_airplane clasp.",
        ),
    }
    sumireko_refs = (f"danbooru:wiki:{sumireko}", f"gelbooru:wiki:{sumireko}")
    write_seed(
        "usami_sumireko.json",
        sumireko,
        [source(site, sumireko, sumireko_excerpt[site]) for site in ("danbooru", "gelbooru")],
        profile(
            sumireko,
            "Usami Sumireko's standard appearance",
            "The wikis agree on brown short hair with low twintails and red glasses. Danbooru describes her hat with a white bow, plaid vest and skirt styled as a school uniform, and a high-collar cloak. The airplane clasp and inner runes have no accepted candidates in this snapshot, so they are not published as features.",
            [
                feature("accessories", "bow", "White bow on the hat", "danbooru:wiki:usami_sumireko"),
                feature("dress", "school_uniform", "School-uniform styling", *sumireko_refs),
                feature("face", "glasses", "Red-framed glasses", *sumireko_refs),
                feature("hair", "brown_hair", "Brown hair", *sumireko_refs),
                feature("hair", "short_hair", "Short hair", *sumireko_refs),
                feature("hair_accessory", "low_twintails", "Low twintails", *sumireko_refs),
                feature("headwear", "hat", "Black hat", "danbooru:wiki:usami_sumireko"),
                feature("jacket", "plaid_vest", "Plaid vest", "danbooru:wiki:usami_sumireko"),
                feature("lower_body", "plaid_skirt", "Plaid skirt", "danbooru:wiki:usami_sumireko"),
                feature("neck", "high_collar", "High collar on the cloak", "danbooru:wiki:usami_sumireko"),
            ],
        ),
    )
finally:
    con.close()
