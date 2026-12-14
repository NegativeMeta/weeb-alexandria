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


def first_paragraph(text: str) -> str:
    value = text.split("\n\n", 1)[0].strip()
    if not value or value not in text:
        raise RuntimeError("paragraph is not literal source text")
    return value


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


def profile(
    character: str,
    variant: str,
    display_name: str,
    appearance_kind: str,
    features: list[dict],
    notes: str,
) -> dict:
    key = f"{character}::default" if variant == character else f"{character}::{variant}"
    return {
        "appearance_key": key,
        "variant_tag": variant,
        "display_name": display_name,
        "appearance_kind": appearance_kind,
        "is_default": variant == character,
        "status": "published",
        "confidence": "high",
        "provenance": "danbooru_gelbooru_wiki_reviewed",
        "notes": notes,
        "features": features,
    }


def write_seed(filename: str, character: str, sources: list[dict], profiles: list[dict]) -> None:
    if len(profiles) != 1:
        raise RuntimeError("the batch validator accepts one profile per seed")
    path = OUT / filename
    if path.exists():
        raise RuntimeError(f"refusing to overwrite existing seed: {path}")
    path.write_text(
        json.dumps(
            {"character_tag": character, "sources": sources, "profiles": profiles},
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )


con = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
try:
    # Luigi's base wiki yields only gloves as a useful accepted feature; the
    # ranked candidate supports a far richer, explicitly named Golf outfit.
    luigi = "luigi"
    golf = "luigi_(golf)"
    golf_text = {
        site: first_paragraph(body(con, site, golf)) for site in ("danbooru", "gelbooru")
    }
    golf_refs = tuple(f"{site}:wiki:{golf}" for site in ("danbooru", "gelbooru"))
    golf_features = [
        feature("upper_body", "green_shirt", "Green short-sleeved shirt", *golf_refs),
        feature("neck", "white_collar", "White collar", *golf_refs),
        feature("sleeves", "short_sleeves", "Short sleeves", *golf_refs),
        feature("accessories", "zipper", "Shirt zipper", *golf_refs),
        feature("accessories", "pocket", "Shirt pocket", *golf_refs),
        feature("lower_body", "white_pants", "White pants", *golf_refs),
        feature("accessories", "blue_belt", "Blue belt", *golf_refs),
        feature("footwear", "white_footwear", "White footwear", *golf_refs),
        feature("footwear", "sneakers", "Sneakers", *golf_refs),
        feature("headwear", "green_hat", "Green visor", *golf_refs),
        feature("headwear", "visor_cap", "Visor cap", *golf_refs),
        feature("gloves", "single_glove", "One glove", *golf_refs),
        feature("gloves", "white_gloves", "White glove", *golf_refs),
    ]
    write_seed(
        "luigi.json",
        luigi,
        [source(site, golf, golf_text[site]) for site in ("danbooru", "gelbooru")],
        [
            profile(
                luigi,
                golf,
                "Mario Golf outfit",
                "costume",
                golf_features,
                "The Mario Golf series design only. The Mario Kart Tour redesign is visually distinct and remains a separate appearance; the main Luigi design and other costumes are also separate.",
            )
        ],
    )

    # Murano's school design is pinned to her first/second-year twin-tail look;
    # her third-year half-updo and named costumes are kept distinct.
    murano = "murano_sayaka"
    murano_dan = body(con, "danbooru", murano)
    murano_gel = body(con, "gelbooru", murano)
    murano_dan_excerpt = span(
        murano_dan,
        "She has [[blue eyes]]",
        "[[cardigan]].",
    )
    murano_gel_excerpt = span(
        murano_gel,
        "She has [[blue eyes]]",
        "[[cardigan]].",
    )
    murano_refs = (f"danbooru:wiki:{murano}", f"gelbooru:wiki:{murano}")
    murano_features = [
        feature("eyes", "blue_eyes", "Blue eyes", *murano_refs),
        feature("hair", "blue_hair", "Blue hair", murano_refs[0]),
        feature("hair", "long_hair", "Long hair", *murano_refs),
        feature("hair_accessory", "low_twintails", "Low twin tails", *murano_refs),
        feature("hair_accessory", "blue_ribbon", "Blue hair ribbons", *murano_refs),
        feature("face", "mole_on_neck", "Mole on her neck", *murano_refs),
        feature("dress", "winter_uniform", "Winter school uniform", *murano_refs),
        feature("dress", "hasu_no_sora_school_uniform", "Hasu no Sora school uniform", *murano_refs),
        feature("jacket", "open_cardigan", "Open cardigan", *murano_refs),
        feature("jacket", "brown_cardigan", "Brown cardigan", *murano_refs),
    ]
    write_seed(
        "murano_sayaka.json",
        murano,
        [
            source("danbooru", murano, murano_dan_excerpt),
            source("gelbooru", murano, murano_gel_excerpt),
        ],
        [
            profile(
                murano,
                murano,
                "School uniform, first/second-year hairstyle",
                "default",
                murano_features,
                "The Hasu no Sora winter school uniform and her first/second-year low twin tails. Her third-year half-updo with red and blue ribbons plus a star ornament, and named stage or seasonal costumes, remain separate appearances.",
            )
        ],
    )

    # Tamamo's core Fate/Extra design only; ascensions, Tamamo variants, and
    # named alternate costumes are not merged into this appearance.
    tamamo = "tamamo_no_mae_(fate/extra)"
    tamamo_dan = body(con, "danbooru", tamamo)
    tamamo_gel = body(con, "gelbooru", tamamo)
    tamamo_start = "She's a magical [[fox girl]]"
    tamamo_end = "[[blue bow]]."
    tamamo_excerpt_dan = span(tamamo_dan, tamamo_start, tamamo_end)
    tamamo_excerpt_gel = span(tamamo_gel, tamamo_start, tamamo_end)
    tamamo_refs = (f"danbooru:wiki:{tamamo}", f"gelbooru:wiki:{tamamo}")
    tamamo_features = [
        feature("species", "fox_girl", "Fox girl", *tamamo_refs),
        feature("hair", "pink_hair", "Pink hair", *tamamo_refs),
        feature("eyes", "yellow_eyes", "Yellow eyes", *tamamo_refs),
        feature("dress", "japanese_clothes", "Stylized Japanese robes", *tamamo_refs),
        feature("dress", "robe", "Blue robe", *tamamo_refs),
        feature("hair_accessory", "split_ponytail", "Split ponytail", *tamamo_refs),
        feature("accessories", "blue_bow", "Blue bow", *tamamo_refs),
        feature("tail", "tail", "Fox tail", *tamamo_refs),
        feature("props", "weapon", "Mirror used as her weapon", *tamamo_refs),
    ]
    write_seed(
        "tamamo_no_mae_fate_extra.json",
        tamamo,
        [
            source("danbooru", tamamo, tamamo_excerpt_dan),
            source("gelbooru", tamamo, tamamo_excerpt_gel),
        ],
        [
            profile(
                tamamo,
                tamamo,
                "Fate/Extra core appearance",
                "default",
                tamamo_features,
                "Tamamo-no-Mae's core Caster design. Ascensions, Tamamo variants, and her official alternate costumes remain separate appearances.",
            )
        ],
    )
finally:
    con.close()

print("wrote luigi.json, murano_sayaka.json, tamamo_no_mae_fate_extra.json")
