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
    kana = "arima_kana"
    kana_dan = body(con, "danbooru", kana)
    kana_gel = body(con, "gelbooru", kana)
    kana_start = "She has [[red eyes]]"
    kana_end = "or [[hat]]."
    kana_dan_excerpt = span(kana_dan, kana_start, kana_end)
    kana_gel_excerpt = span(kana_gel, kana_start, kana_end)
    kana_refs = (f"danbooru:wiki:{kana}", f"gelbooru:wiki:{kana}")
    kana_features = [
        feature("eyes", "red_eyes", "Red eyes", *kana_refs),
        feature("hair", "short_hair", "Short hair", *kana_refs),
        feature("hair", "red_hair", "Red hair", *kana_refs),
        feature("hair_accessory", "blunt_bangs", "Blunt bangs", *kana_refs),
        feature("headwear", "beret", "Usually wears a beret; its color varies", *kana_refs),
    ]
    write_seed(
        "arima_kana.json",
        kana,
        [source("danbooru", kana, kana_dan_excerpt), source("gelbooru", kana, kana_gel_excerpt)],
        default_profile(
            kana,
            "Default appearance",
            "The character wiki's typical appearance. The beret is blue or black across depictions, so the profile records the beret without fixing its color.",
            kana_features,
        ),
    )

    hiryuu = "hiryuu_(kancolle)"
    hiryuu_dan = body(con, "danbooru", hiryuu)
    hiryuu_gel = body(con, "gelbooru", hiryuu)
    hiryuu_start = "She wears a yellow kimono top"
    hiryuu_end = "Much like Souryuu, she has [[large breasts]]."
    hiryuu_dan_excerpt = span(hiryuu_dan, hiryuu_start, hiryuu_end)
    hiryuu_gel_excerpt = span(hiryuu_gel, hiryuu_start, hiryuu_end)
    hiryuu_refs = (f"danbooru:wiki:{hiryuu}", f"gelbooru:wiki:{hiryuu}")
    hiryuu_features = [
        feature("dress", "kimono", "Kimono top", *hiryuu_refs),
        feature("lower_body", "skirt", "Pleated skirt", *hiryuu_refs),
        feature("accessories", "apron", "Flight-deck apron", *hiryuu_refs),
        feature("hair", "short_hair", "Short hair", *hiryuu_refs),
        feature("hair", "brown_hair", "Brown hair", *hiryuu_refs),
    ]
    write_seed(
        "hiryuu_kancolle.json",
        hiryuu,
        [source("danbooru", hiryuu, hiryuu_dan_excerpt), source("gelbooru", hiryuu, hiryuu_gel_excerpt)],
        default_profile(
            hiryuu,
            "Base Kantai Collection appearance",
            "Base carrier-girl design only. The yellow-to-gray/red sleeve gradient and green skirt colors are preserved in evidence text but have no matching accepted candidate tags here. Kai Ni's headband and tan are separate changes.",
            hiryuu_features,
        ),
    )

    kozue = "otomune_kozue"
    kozue_dan = body(con, "danbooru", kozue)
    kozue_gel = body(con, "gelbooru", kozue)
    kozue_dan_excerpt = span(
        kozue_dan,
        "She has [[green eyes]]",
        "* !post #6057308: [[Hasu no Sora school uniform]]",
    )
    kozue_gel_excerpt = span(
        kozue_gel,
        "She has [[green eyes]]",
        "Sometimes, a [[lone nape hair]] is visible.",
    )
    kozue_refs = (f"danbooru:wiki:{kozue}", f"gelbooru:wiki:{kozue}")
    kozue_features = [
        feature("eyes", "green_eyes", "Green eyes", *kozue_refs),
        feature("hair", "long_hair", "Long hair", *kozue_refs),
        feature("hair", "purple_hair", "Purple hair", *kozue_refs),
        feature("hair_accessory", "side_ponytail", "Side ponytail", *kozue_refs),
        feature("hair_accessory", "sidelocks", "Sidelocks", *kozue_refs),
        feature("hair_accessory", "hair_flower", "Hair flower", *kozue_refs),
        feature("hair_accessory", "tassel_hair_ornament", "Tassel hair ornament", kozue_refs[0]),
        feature("props", "red_flower", "Red flower in her hair", *kozue_refs),
        feature("dress", "hasu_no_sora_school_uniform", "Hasu no Sora school uniform", kozue_refs[0]),
    ]
    write_seed(
        "otomune_kozue.json",
        kozue,
        [source("danbooru", kozue, kozue_dan_excerpt), source("gelbooru", kozue, kozue_gel_excerpt)],
        default_profile(
            kozue,
            "Typical school-idol appearance",
            "The usual school-idol hairstyle and school uniform. Her first-year low ponytail, named costumes, and post-graduation looks are separate appearances. The page also describes a single side bun, but this candidate snapshot has no accepted tag for it.",
            kozue_features,
        ),
    )
finally:
    con.close()

print("wrote arima_kana.json, hiryuu_kancolle.json, otomune_kozue.json")
