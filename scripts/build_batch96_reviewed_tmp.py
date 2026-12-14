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
    z1 = "z1_leberecht_maass_(kancolle)"
    z1_texts = {site: body(con, site, z1) for site in ("danbooru", "gelbooru")}
    z1_refs = (f"danbooru:wiki:{z1}", f"gelbooru:wiki:{z1}")
    z1_excerpt = lambda text: span(
        text,
        "In-game, Z1 Leberecht Maass has",
        "a [[sailor dress]] that matches [[z3 max schultz (kancolle)|Z3 Max Schultz's]].",
    )
    write_seed(
        "z1_leberecht_maass_kancolle.json",
        z1,
        [source(site, z1, z1_excerpt(text)) for site, text in z1_texts.items()],
        profile(
            z1,
            "Default Kantai Collection appearance",
            "Both local wikis describe this in-game sailor-uniform design. Her fourth-anniversary and summer outfits are separate looks and are not mixed into the default profile.",
            [
                feature("hair", "short_hair", "Short hair", *z1_refs),
                feature("hair", "grey_hair", "Grey hair", *z1_refs),
                feature("eyes", "blue_eyes", "Blue eyes", *z1_refs),
                feature("headwear", "sailor_hat", "Sailor hat", *z1_refs),
                feature("dress", "sailor_dress", "Sailor dress matching Z3 Max Schultz's", *z1_refs),
            ],
        ),
    )

    rider = "rider"
    rider_text = body(con, "gelbooru", rider)
    rider_ref = "gelbooru:wiki:rider"
    write_seed(
        "rider_fate_stay_night.json",
        rider,
        [
            source(
                "gelbooru",
                rider,
                span(rider_text, "Rider (ライダー)", "forehead_mark on her forehead."),
            )
        ],
        profile(
            rider,
            "Rider (Medusa) common Fate/Stay Night appearance",
            "The source identifies Rider from Fate/Stay Night and Fate/Hollow Ataraxia. It describes very long purple hair, purple eyes, and a black sleeveless mini-dress with thigh boots, elbow gloves, and a purple collar. The eye covering varies between glasses and a blindfold; both are recorded as alternatives.",
            [
                feature("hair", "purple_hair", "Very long purple hair", rider_ref),
                feature("eyes", "purple_eyes", "Purple eyes", rider_ref),
                feature("face", "glasses", "Glasses in some depictions", rider_ref),
                feature("face", "blindfold", "Blindfold in other depictions", rider_ref),
                feature("dress", "dress", "Black sleeveless mini-dress", rider_ref),
                feature("sleeves", "sleeveless", "Sleeveless outfit", rider_ref),
                feature("footwear", "thigh_boots", "Black thigh boots", rider_ref),
                feature("gloves", "elbow_gloves", "Black and purple elbow gloves", rider_ref),
                feature("neck", "collar", "Purple collar", rider_ref),
            ],
        ),
    )

    toru = "asakura_toru"
    toru_texts = {site: body(con, site, toru) for site in ("danbooru", "gelbooru")}
    toru_refs = (f"danbooru:wiki:{toru}", f"gelbooru:wiki:{toru}")
    toru_excerpt = lambda text: span(
        text, "She has [[short hair|short]]", "[[cardigan around waist|around her waist]]"
    )
    write_seed(
        "asakura_toru.json",
        toru,
        [source(site, toru, toru_excerpt(text)) for site, text in toru_texts.items()],
        profile(
            toru,
            "Noctchill school-uniform appearance",
            "Both local wikis agree on this school-uniform look, including Toru's purple-to-blue hair gradient and blue cardigan tied around her waist. The breast pocket is often shown with a pen.",
            [
                feature("hair", "short_hair", "Short hair", *toru_refs),
                feature("hair", "purple_hair", "Purple hair", *toru_refs),
                feature("hair", "blue_hair", "Blue hair", *toru_refs),
                feature("hair", "gradient_hair", "Purple-to-blue gradient hair", *toru_refs),
                feature("hair_accessory", "ahoge", "Ahoge", *toru_refs),
                feature("eyes", "blue_eyes", "Blue eyes", *toru_refs),
                feature("jewelry", "earrings", "Earrings", *toru_refs),
                feature("dress", "school_uniform", "School uniform", *toru_refs),
                feature("upper_body", "white_shirt", "White shirt", *toru_refs),
                feature("lower_body", "grey_skirt", "Grey skirt", *toru_refs),
                feature("lower_body", "plaid_skirt", "Plaid skirt", *toru_refs),
                feature("lower_body", "pleated_skirt", "Pleated skirt", *toru_refs),
                feature("legwear", "black_socks", "Black socks", *toru_refs),
                feature("jacket", "blue_cardigan", "Blue cardigan", *toru_refs),
                feature("jacket", "cardigan_around_waist", "Cardigan tied around the waist", *toru_refs),
                feature("accessories", "breast_pocket", "Breast pocket, often holding a pen", *toru_refs),
            ],
        ),
    )
finally:
    con.close()
