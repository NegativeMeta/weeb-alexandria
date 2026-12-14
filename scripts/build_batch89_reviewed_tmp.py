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


def default_profile(
    character: str, name: str, notes: str, features: list[dict], provenance: str,
) -> dict:
    return {
        "appearance_key": f"{character}::default",
        "variant_tag": character,
        "display_name": name,
        "appearance_kind": "default",
        "is_default": True,
        "status": "published",
        "confidence": "high",
        "provenance": provenance,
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
    faust = "faust_(project_moon)"
    faust_texts = {site: body(con, site, faust) for site in ("danbooru", "gelbooru")}
    faust_refs = (f"danbooru:wiki:{faust}", f"gelbooru:wiki:{faust}")
    write_seed(
        "faust_project_moon.json",
        faust,
        [
            source(
                site,
                faust,
                span(text, "She has [[medium hair|medium length]]", "shoulders]]."),
            )
            for site, text in faust_texts.items()
        ],
        default_profile(
            faust,
            "Limbus Company base identity",
            "This profile covers Faust's base identity: the modified Sinner uniform and torn coat worn over her shoulders. The text says she wears a turtleneck instead of the standard white collared shirt, so the white-shirt candidates are intentionally excluded.",
            [
                feature("hair", "medium_hair", "Medium-length hair", *faust_refs),
                feature("hair", "white_hair", "White hair", *faust_refs),
                feature("eyes", "blue_eyes", "Blue eyes", *faust_refs),
                feature("dress", "uniform", "Limbus Company Sinner uniform", *faust_refs),
                feature("accessories", "belt", "Belt", *faust_refs),
                feature("jacket", "black_vest", "Black vest", *faust_refs),
                feature("lower_body", "black_pants", "Black pants", *faust_refs),
                feature("neck", "red_necktie", "Red necktie", *faust_refs),
                feature("upper_body", "turtleneck_sweater", "Turtleneck sweater", *faust_refs),
                feature("jacket", "black_coat", "Black coat", *faust_refs),
                feature("jacket", "torn_coat", "Torn coat", *faust_refs),
                feature("jacket", "coat_on_shoulders", "Coat worn over the shoulders", *faust_refs),
            ],
            "danbooru_gelbooru_wiki_reviewed",
        ),
    )

    mitsuri = "kanroji_mitsuri"
    mitsuri_texts = {site: body(con, site, mitsuri) for site in ("danbooru", "gelbooru")}
    mitsuri_refs = (f"danbooru:wiki:{mitsuri}", f"gelbooru:wiki:{mitsuri}")
    write_seed(
        "kanroji_mitsuri.json",
        mitsuri,
        [source(site, mitsuri, text.strip()) for site, text in mitsuri_texts.items()],
        default_profile(
            mitsuri,
            "Default appearance",
            "Both local wikis describe pink-to-green gradient hair and two moles below the eyes. A specific tag for the mole placement is available from Danbooru; the shared prose supports the same detail.",
            [
                feature("hair", "gradient_hair", "Pink-to-green gradient hair", *mitsuri_refs),
                feature("hair", "pink_hair", "Pink portion of the hair gradient", *mitsuri_refs),
                feature("hair", "green_hair", "Green portion of the hair gradient", *mitsuri_refs),
                feature("face", "mole_under_each_eye", "Two moles, one under each eye", *mitsuri_refs),
            ],
            "danbooru_gelbooru_wiki_reviewed",
        ),
    )

    zhu = "zhu_yuan"
    zhu_texts = {site: body(con, site, zhu) for site in ("danbooru", "gelbooru")}
    zhu_ref = f"danbooru:wiki:{zhu}"
    write_seed(
        "zhu_yuan.json",
        zhu,
        [
            source(
                "danbooru",
                zhu,
                span(zhu_texts["danbooru"], "She is portrayed with ", "and [[blue shoes]]."),
            )
        ],
        default_profile(
            zhu,
            "Default New Eridu Public Security appearance",
            "This is Zhu Yuan's profile-art police uniform. Features follow the Danbooru appearance description; the substring-derived tail candidate is not a real trait and is excluded.",
            [
                feature("hair", "long_hair", "Long hair", zhu_ref),
                feature("hair", "black_hair", "Black hair", zhu_ref),
                feature("hair", "orange_hair", "Orange streaks in the black hair", zhu_ref),
                feature("hair", "streaked_hair", "Hair with orange streaks", zhu_ref),
                feature("hair_accessory", "ahoge", "Ahoge", zhu_ref),
                feature("hair_accessory", "ponytail", "Ponytail", zhu_ref),
                feature("eyes", "orange_eyes", "Orange eyes", zhu_ref),
                feature("upper_body", "white_shirt", "White shirt", zhu_ref),
                feature("upper_body", "collared_shirt", "Collared shirt", zhu_ref),
                feature("neck", "checkered_necktie", "Checkered necktie", zhu_ref),
                feature("jacket", "blue_jacket", "Blue jacket", zhu_ref),
                feature("jacket", "print_jacket", "Jacket printed with the name PubSec", zhu_ref),
                feature("gloves", "black_gloves", "Black gloves", zhu_ref),
                feature("lower_body", "high_waist_pants", "High-waisted pants", zhu_ref),
                feature("lower_body", "black_pants", "Black pants", zhu_ref),
                feature("footwear", "blue_shoes", "Blue shoes", zhu_ref),
            ],
            "danbooru_wiki_reviewed",
        ),
    )

    wakamo = "wakamo_(blue_archive)"
    wakamo_dan = body(con, "danbooru", wakamo)
    wakamo_ref = f"danbooru:wiki:{wakamo}"
    wakamo_excerpt = span(
        wakamo_dan,
        "She has [[long hair|long]]",
        "[[bayonet]].",
    )
    write_seed(
        "wakamo_blue_archive.json",
        wakamo,
        [source("danbooru", wakamo, wakamo_excerpt)],
        default_profile(
            wakamo,
            "Default fox-mask appearance",
            "Default Blue Archive look only. Her eyes are described as yellow normally and glowing red when she wears the fox mask. Swimsuit and Valentine costumes are separate looks. The source names a fox mask, but this candidate snapshot has no accepted mask feature, so it is not listed as a feature.",
            [
                feature("hair", "long_hair", "Long hair", wakamo_ref),
                feature("hair", "brown_hair", "Brown hair", wakamo_ref),
                feature("hair", "multicolored_hair", "Brown hair with a red tint", wakamo_ref),
                feature("hair", "red_hair", "Red tint in the brown hair", wakamo_ref),
                feature("eyes", "yellow_eyes", "Yellow eyes", wakamo_ref),
                feature("eyes", "glowing_eyes", "Eyes glow when she wears the fox mask", wakamo_ref),
                feature("eyes", "red_eyes", "Eyes glow red behind the fox mask", wakamo_ref),
                feature("ears", "fox_ears", "Fox ears", wakamo_ref),
                feature("tail", "fox_tail", "Fox tail", wakamo_ref),
                feature("hair_accessory", "tail_ribbon", "Ribbon adorning the tail", wakamo_ref),
                feature("dress", "black_kimono", "Black kimono", wakamo_ref),
                feature("accessories", "floral_print", "Floral print on the kimono", wakamo_ref),
                feature("neck", "flower_choker", "Flower choker", wakamo_ref),
                feature("footwear", "high_heel_boots", "High-heel boots", wakamo_ref),
                feature("legwear", "single_thighhigh", "Single thigh-high stocking", wakamo_ref),
                feature("legwear", "torn_thighhighs", "Torn thigh-high stocking", wakamo_ref),
            ],
            "danbooru_wiki_reviewed",
        ),
    )
finally:
    con.close()

print(
    "wrote faust_project_moon.json, kanroji_mitsuri.json, "
    "zhu_yuan.json, wakamo_blue_archive.json"
)
