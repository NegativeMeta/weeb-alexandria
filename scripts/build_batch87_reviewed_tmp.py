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
    qiqi = "qiqi_(genshin_impact)"
    qiqi_texts = {site: body(con, site, qiqi) for site in ("danbooru", "gelbooru")}
    qiqi_excerpt = span(
        qiqi_texts["danbooru"],
        '"Blessed" by the adepti',
        "Qiqi's memory is like a sieve.",
    )
    qiqi_refs = (f"danbooru:wiki:{qiqi}", f"gelbooru:wiki:{qiqi}")
    write_seed(
        "qiqi_genshin_impact.json",
        qiqi,
        [source(site, qiqi, span(text, '"Blessed" by the adepti', "Qiqi's memory is like a sieve."))
         for site, text in qiqi_texts.items()],
        default_profile(
            qiqi,
            "Default appearance",
            "The local wikis only support the petite build trait in this candidate snapshot; Halloween, Suibian, concert, and other named looks remain separate.",
            [feature("body", "petite", "Petite build", *qiqi_refs)],
        ),
    )

    hibiki = "hibiki_(blue_archive)"
    hibiki_gel = body(con, "gelbooru", hibiki)
    hibiki_excerpt = span(
        hibiki_gel, "Uses a 60mm ANTOS", "[[mortar (weapon)|]]."
    )
    hibiki_ref = f"gelbooru:wiki:{hibiki}"
    write_seed(
        "hibiki_blue_archive.json",
        hibiki,
        [source("gelbooru", hibiki, hibiki_excerpt)],
        default_profile(
            hibiki,
            "Default appearance",
            "The default art is identified by the local wiki; this snapshot accepts only her specific 60mm ANTOS mortar as a useful appearance feature. Cheer Squad is a separate outfit.",
            [feature("props", "mortar_(weapon)", "60mm ANTOS mortar", hibiki_ref)],
        ),
    )

    azusa = "azusa_(blue_archive)"
    azusa_texts = {site: body(con, site, azusa) for site in ("danbooru", "gelbooru")}
    azusa_excerpt = span(
        azusa_texts["danbooru"],
        "She has [[long hair|long]]",
        "[[puffy long sleeves]].",
    )
    azusa_refs = (f"danbooru:wiki:{azusa}", f"gelbooru:wiki:{azusa}")
    azusa_features = [
        feature("hair", "long_hair", "Long hair", *azusa_refs),
        feature("hair", "white_hair", "White hair", *azusa_refs),
        feature("hair", "hair_between_eyes", "Hair reaches between the eyes", *azusa_refs),
        feature("hair_accessory", "crossed_bangs", "Crossed bangs", *azusa_refs),
        feature("eyes", "purple_eyes", "Purple eyes shading toward pink", *azusa_refs),
        feature("wings", "angel_wings", "Angel wings", *azusa_refs),
        feature("wings", "feathered_wings", "Feathered wings", *azusa_refs),
        feature("wings", "low_wings", "Low-set wings", *azusa_refs),
        feature("wings", "white_wings", "White wings", *azusa_refs),
        feature("headwear", "halo", "Yellow crescent halo", *azusa_refs),
        feature("dress", "black_dress", "Black dress", *azusa_refs),
        feature("dress", "frilled_dress", "Frilled dress", *azusa_refs),
        feature("dress", "dress_flower", "Flower detail on the dress", *azusa_refs),
        feature("hair_accessory", "black_ribbon", "Black hair ribbon", *azusa_refs),
        feature("hair_accessory", "hair_ribbon", "Hair ribbon", *azusa_refs),
        feature("hair_accessory", "hair_flower", "Flower in the hair", *azusa_refs),
        feature("legwear", "black_socks", "Black socks", *azusa_refs),
        feature("legwear", "frilled_socks", "Frilled socks", *azusa_refs),
        feature("legwear", "loose_socks", "Loose socks", *azusa_refs),
        feature("footwear", "white_shoes", "White shoes", *azusa_refs),
        feature("footwear", "mary_janes", "Mary Jane shoes", *azusa_refs),
        feature("neck", "black_sailor_collar", "Black sailor collar", *azusa_refs),
        feature("neck", "sailor_collar", "Sailor collar", *azusa_refs),
        feature("jacket", "open_jacket", "Open jacket", *azusa_refs),
        feature("jacket", "white_jacket", "White jacket", *azusa_refs),
        feature("sleeves", "puffy_long_sleeves", "Puffy long sleeves", *azusa_refs),
        feature("props", "ankle_flower", "Flower detail at the ankle", *azusa_refs),
    ]
    write_seed(
        "azusa_blue_archive.json",
        azusa,
        [
            source(
                site,
                azusa,
                span(text, "She has [[long hair|long]]", "[[puffy long sleeves]]."),
            )
            for site, text in azusa_texts.items()
        ],
        default_profile(
            azusa,
            "Default Make-Up Work Club appearance",
            "Default appearance described in both local wikis. Eye color is described as purple to pink; the selected purple candidate records that range. Swimsuit, Trinity uniform, and sportswear looks remain separate. The conflicting yellow neckwear descriptions are omitted.",
            azusa_features,
        ),
    )

    kirito = "kirito"
    kirito_texts = {site: body(con, site, kirito) for site in ("danbooru", "gelbooru")}
    kirito_excerpt = span(
        kirito_texts["danbooru"],
        "He has [[short hair|short]]",
        "appearance are identical.",
    )
    kirito_refs = (f"danbooru:wiki:{kirito}", f"gelbooru:wiki:{kirito}")
    write_seed(
        "kirito.json",
        kirito,
        [
            source(
                site,
                kirito,
                span(text, "He has [[short hair|short]]", "appearance are identical."),
            )
            for site, text in kirito_texts.items()
        ],
        default_profile(
            kirito,
            "Aincrad / real-world appearance",
            "The local wikis say Kirito's real-life appearance and Sword Art Online avatar are identical. ALO and GGO avatars have separate variant tags and are not included here.",
            [
                feature("hair", "short_hair", "Short hair", *kirito_refs),
                feature("hair", "black_hair", "Black hair", *kirito_refs),
                feature("eyes", "black_eyes", "Black eyes", *kirito_refs),
            ],
        ),
    )
finally:
    con.close()

print(
    "wrote qiqi_genshin_impact.json, hibiki_blue_archive.json, "
    "azusa_blue_archive.json, kirito.json"
)
