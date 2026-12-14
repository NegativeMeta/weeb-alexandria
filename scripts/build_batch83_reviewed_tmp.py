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


def default_profile(character: str, name: str, notes: str, features: list[dict]) -> dict:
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


def write_seed(filename: str, character: str, sources: list[dict], profile: dict) -> None:
    path = OUT / filename
    if path.exists():
        raise RuntimeError(f"refusing to overwrite existing seed: {path}")
    path.write_text(
        json.dumps(
            {"character_tag": character, "sources": sources, "profiles": [profile]},
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )


con = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
try:
    anis = "anis_(nikke)"
    anis_dan = body(con, "danbooru", anis)
    anis_gel = body(con, "gelbooru", anis)
    anis_start = "She has [[short hair|short]]"
    anis_end = "[[40mm grenade]]s strapped to her default gear."
    anis_dan_excerpt = span(anis_dan, anis_start, anis_end)
    anis_gel_excerpt = span(
        anis_gel,
        "She has [[yellow eyes|yellow]]/",
        anis_end,
    )
    anis_refs = (f"danbooru:wiki:{anis}", f"gelbooru:wiki:{anis}")
    anis_features = [
        feature("hair", "short_hair", "Short hair", *anis_refs),
        feature("hair", "brown_hair", "Brown hair", *anis_refs),
        feature("headwear", "beret", "Black beret", *anis_refs),
        feature("jacket", "black_jacket", "Black jacket", *anis_refs),
        feature("upper_body", "crop_top", "Crop top; the sources vary between gray and white", *anis_refs),
        feature("lower_body", "black_shorts", "Black shorts", *anis_refs),
        feature("lower_body", "short_shorts", "Short shorts", *anis_refs),
        feature("gloves", "fingerless_gloves", "Fingerless gloves", *anis_refs),
        feature("legwear", "black_thighhighs", "Black thigh-highs", *anis_refs),
        feature("footwear", "black_shoes", "Black shoes", anis_refs[0]),
    ]
    write_seed(
        "anis_nikke.json",
        anis,
        [source("danbooru", anis, anis_dan_excerpt), source("gelbooru", anis, anis_gel_excerpt)],
        default_profile(
            anis,
            "Default Counters squad appearance",
            "Anis's default Counters squad equipment. Eye color and crop-top color vary across the local descriptions, so no fixed color is recorded. Sparkling Summer, STAR/T.T. Star, and the later Overspec appearance remain separate.",
            anis_features,
        ),
    )

    naoto = "shirogane_naoto"
    naoto_text = body(con, "danbooru", naoto)
    naoto_excerpt = span(
        naoto_text,
        "Naoto is [[androgynous]] in appearance",
        "[[large breasts]].",
    )
    naoto_ref = f"danbooru:wiki:{naoto}"
    naoto_features = [
        feature("hair", "short_hair", "Short hair", naoto_ref),
        feature("hair", "blue_hair", "Blue hair", naoto_ref),
        feature("eyes", "grey_eyes", "Gray eyes in the Persona 4 game appearance", naoto_ref),
        feature("dress", "yasogami_school_uniform", "Yasogami High school uniform", naoto_ref),
    ]
    write_seed(
        "shirogane_naoto.json",
        naoto,
        [source("danbooru", naoto, naoto_excerpt)],
        default_profile(
            naoto,
            "Persona 4 game appearance",
            "Game appearance only; the cited wiki notes blue eyes in The Animation and Arena. Formal outfits and other adaptation-specific looks stay separate.",
            naoto_features,
        ),
    )

    hilda = "hilda_valentine_goneril"
    hilda_dan = body(con, "danbooru", hilda)
    hilda_gel = body(con, "gelbooru", hilda)
    hilda_start = "She has [[long_hair|long]]"
    hilda_end = "[[large breasts]]."
    hilda_dan_excerpt = span(hilda_dan, hilda_start, hilda_end)
    hilda_gel_excerpt = span(hilda_gel, hilda_start, hilda_end)
    hilda_refs = (f"danbooru:wiki:{hilda}", f"gelbooru:wiki:{hilda}")
    hilda_features = [
        feature("hair", "long_hair", "Long hair", *hilda_refs),
        feature("hair", "pink_hair", "Pink hair", *hilda_refs),
        feature("eyes", "pink_eyes", "Pink eyes", *hilda_refs),
    ]
    write_seed(
        "hilda_valentine_goneril.json",
        hilda,
        [source("danbooru", hilda, hilda_dan_excerpt), source("gelbooru", hilda, hilda_gel_excerpt)],
        default_profile(
            hilda,
            "Base Three Houses appearance",
            "Only stable base-design hair and eye traits are included; winter, summer, timeskip, and class designs are separate appearances.",
            hilda_features,
        ),
    )

    tsukasa = "hiiragi_tsukasa"
    tsukasa_text = body(con, "danbooru", tsukasa)
    tsukasa_excerpt = span(
        tsukasa_text,
        "She has [[short hair|short]]",
        "[[blue eyes]].",
    )
    tsukasa_ref = f"danbooru:wiki:{tsukasa}"
    tsukasa_features = [
        feature("hair", "short_hair", "Short hair", tsukasa_ref),
        feature("hair", "purple_hair", "Purple hair", tsukasa_ref),
        feature("hair_accessory", "yellow_hairband", "Yellow hairband tied on top", tsukasa_ref),
        feature("eyes", "blue_eyes", "Blue eyes", tsukasa_ref),
    ]
    write_seed(
        "hiiragi_tsukasa.json",
        tsukasa,
        [source("danbooru", tsukasa, tsukasa_excerpt)],
        default_profile(
            tsukasa,
            "Default appearance",
            "The basic Lucky Star design. Miko depictions and other costume contexts are not merged into this profile.",
            tsukasa_features,
        ),
    )
finally:
    con.close()

print("wrote anis_nikke.json, shirogane_naoto.json, hilda_valentine_goneril.json, hiiragi_tsukasa.json")
