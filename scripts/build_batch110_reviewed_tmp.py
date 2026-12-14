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
    laios = "laios_touden"
    laios_texts = {site: body(con, site, laios) for site in ("danbooru", "gelbooru", "e621")}
    laios_excerpts = {
        "danbooru": span(laios_texts["danbooru"], "wields a [[sword]]", "usually worn [[short hair|short]]."),
        "gelbooru": span(laios_texts["gelbooru"], "wields a [[sword]]", "usually worn [[short hair|short]]."),
        "e621": span(laios_texts["e621"], "He is a human male with short blonde hair", "as the need arrives."),
    }
    laios_refs = tuple(f"{site}:wiki:{laios}" for site in ("danbooru", "gelbooru", "e621"))
    write_seed(
        "laios_touden.json",
        laios,
        [source(site, laios, laios_excerpts[site]) for site in ("danbooru", "gelbooru", "e621")],
        profile(
            laios,
            "Laios Touden's standard adventurer appearance",
            "The wikis describe short blonde hair, brown eyes, and plate armor; e621 instead calls his eyes yellow, so the eye-color discrepancy is recorded here while the candidate supported by Danbooru and Gelbooru is retained. The e621 description also specifies a chain-mail skirt and long sword. Variant forms such as Chimera and Demon King are not merged into this profile.",
            [
                feature("eyes", "brown_eyes", "Brown eyes (Danbooru and Gelbooru; e621 differs)", "danbooru:wiki:laios_touden", "gelbooru:wiki:laios_touden"),
                feature("hair", "blonde_hair", "Platinum-blonde hair", *laios_refs),
                feature("hair", "short_hair", "Short hair", *laios_refs),
                feature("lower_body", "skirt", "Chain-mail skirt", "e621:wiki:laios_touden"),
                feature("props", "weapon", "Long sword", "e621:wiki:laios_touden"),
                feature("upper_body", "plate_armor", "Plate armor / half-plate armor", *laios_refs),
            ],
        ),
    )

    yuffie = "yuffie_kisaragi"
    yuffie_texts = {site: body(con, site, yuffie) for site in ("danbooru", "gelbooru", "e621")}
    yuffie_excerpts = {
        "danbooru": span(yuffie_texts["danbooru"], "She has [[short hair|short]]", "[[materia]]."),
        "gelbooru": span(yuffie_texts["gelbooru"], "Yuffie has [[short hair|short]]", "[[materia]]."),
        "e621": span(yuffie_texts["e621"], "[b]Yuffie Kisaragi[/b] is a playable character", "materia."),
    }
    yuffie_refs = tuple(f"{site}:wiki:{yuffie}" for site in ("danbooru", "gelbooru"))
    write_seed(
        "yuffie_kisaragi.json",
        yuffie,
        [source(site, yuffie, yuffie_excerpts[site]) for site in ("danbooru", "gelbooru", "e621")],
        profile(
            yuffie,
            "Yuffie Kisaragi's standard appearance",
            "The character wikis describe her usual crop-top outfit, asymmetrical legwear, gloves and sneakers. Eye color, breast size and shorts color are explicitly variable across depictions, so both listed options are retained with their conditional meanings. Costume-specific candidate rows (including Bunny Apron and seasonal outfits) and misclassified leg armor are excluded from this default profile.",
            [
                feature("body", "medium_breasts", "Medium-breast depictions", "gelbooru:wiki:yuffie_kisaragi"),
                feature("body", "small_breasts", "Small-breast depictions", "gelbooru:wiki:yuffie_kisaragi"),
                feature("eyes", "brown_eyes", "Brown eyes in some depictions", *yuffie_refs),
                feature("eyes", "grey_eyes", "Grey eyes in some depictions", *yuffie_refs),
                feature("footwear", "orange_shoes", "Orange shoes", "danbooru:wiki:yuffie_kisaragi"),
                feature("footwear", "sneakers", "Sneakers", *yuffie_refs),
                feature("gloves", "fingerless_gloves", "Fingerless gloves", *yuffie_refs),
                feature("gloves", "fishnet_gloves", "Fishnet gloves", "danbooru:wiki:yuffie_kisaragi"),
                feature("gloves", "orange_gloves", "Orange gloves", *yuffie_refs),
                feature("hair", "black_hair", "Black hair", "danbooru:wiki:yuffie_kisaragi", "gelbooru:wiki:yuffie_kisaragi", "e621:wiki:yuffie_kisaragi"),
                feature("hair", "short_hair", "Short hair", *yuffie_refs),
                feature("legwear", "asymmetrical_legwear", "Asymmetrical legwear: armor on one leg and fishnet on the other", *yuffie_refs),
                feature("legwear", "fishnet_thighhighs", "Fishnet thighhigh on the left leg", *yuffie_refs),
                feature("lower_body", "grey_shorts", "Grey short shorts in some depictions", *yuffie_refs),
                feature("lower_body", "short_shorts", "Short shorts", *yuffie_refs),
                feature("lower_body", "yellow_shorts", "Yellow short shorts in some depictions", *yuffie_refs),
                feature("sleeves", "single_sleeve", "Single sleeve on the left arm", *yuffie_refs),
                feature("sleeves", "sleeveless_turtleneck", "Sleeveless turtleneck", *yuffie_refs),
                feature("sleeves", "yellow_sleeves", "Yellow sleeve on the left arm", *yuffie_refs),
                feature("upper_body", "crop_top", "Cropped top", *yuffie_refs),
                feature("upper_body", "green_shirt", "Green shirt", *yuffie_refs),
                feature("upper_body", "shoulder_armor", "Shoulder armor", *yuffie_refs),
            ],
        ),
    )

    takao = "takao_(azur_lane)"
    takao_texts = {site: body(con, site, takao) for site in ("danbooru", "gelbooru")}
    takao_excerpt = {
        site: span(
            text,
            "She wears a white [[military uniform]]",
            "and like her sister she has [[large_breasts|large breasts]].",
        )
        for site, text in takao_texts.items()
    }
    takao_refs = (f"danbooru:wiki:{takao}", f"gelbooru:wiki:{takao}")
    write_seed(
        "takao_azur_lane.json",
        takao,
        [source(site, takao, takao_excerpt[site]) for site in ("danbooru", "gelbooru")],
        profile(
            takao,
            "Takao's standard Azur Lane appearance",
            "Both local wikis describe Takao's white uniform, black hair in a ponytail, black pantyhose and folded dog ears. Hair flaps or hair ears are described as artist substitutions for the ears and are excluded from the standard profile; ring, tail and hat are substring false positives from the historical prose.",
            [
                feature("dress", "military_uniform", "White military uniform", *takao_refs),
                feature("ears", "dog_ears", "Folded-down dog ears", *takao_refs),
                feature("hair", "black_hair", "Black hair", *takao_refs),
                feature("hair", "long_hair", "Long hair", *takao_refs),
                feature("hair_accessory", "ponytail", "Ponytail", *takao_refs),
                feature("legwear", "black_pantyhose", "Black pantyhose", *takao_refs),
                feature("lower_body", "miniskirt", "Miniskirt", *takao_refs),
                feature("lower_body", "pleated_skirt", "Pleated skirt", *takao_refs),
            ],
        ),
    )
finally:
    con.close()
