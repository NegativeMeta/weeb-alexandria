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
    subaru = "natsuki_subaru"
    subaru_texts = {site: body(con, site, subaru) for site in ("danbooru", "gelbooru")}
    subaru_refs = (f"danbooru:wiki:{subaru}", f"gelbooru:wiki:{subaru}")
    write_seed(
        "natsuki_subaru.json",
        subaru,
        [
            source(
                site,
                subaru,
                span(text, "He has [[brown eyes]]", "[[sneakers]]."),
            )
            for site, text in subaru_texts.items()
        ],
        default_profile(
            subaru,
            "Default tracksuit appearance",
            "Both local wikis agree on Subaru's everyday tracksuit. Alternate-universe versions and Natsumi Schwarz are separate appearances.",
            [
                feature("eyes", "brown_eyes", "Brown eyes", *subaru_refs),
                feature("hair", "short_hair", "Short hair", *subaru_refs),
                feature("hair", "black_hair", "Black hair", *subaru_refs),
                feature("jacket", "track_jacket", "Two-tone track jacket", *subaru_refs),
                feature("jacket", "black_jacket", "Black half of the two-tone jacket", *subaru_refs),
                feature("jacket", "white_jacket", "White half of the two-tone jacket", *subaru_refs),
                feature("lower_body", "track_pants", "Track pants", *subaru_refs),
                feature("lower_body", "black_pants", "Black pants", *subaru_refs),
                feature("footwear", "sneakers", "Sneakers", *subaru_refs),
                feature("footwear", "black_footwear", "Black footwear", *subaru_refs),
            ],
            "danbooru_gelbooru_wiki_reviewed",
        ),
    )

    leon = "leon_s._kennedy"
    leon_texts = {site: body(con, site, leon) for site in ("danbooru", "gelbooru")}
    leon_refs = (f"danbooru:wiki:{leon}", f"gelbooru:wiki:{leon}")
    write_seed(
        "leon_s_kennedy.json",
        leon,
        [
            source(
                site,
                leon,
                span(text, "Leon is a tall man", "knee pad]]."),
            )
            for site, text in leon_texts.items()
        ],
        default_profile(
            leon,
            "Resident Evil 2 R.P.D. appearance",
            "This profile centers on Leon's police-uniform design from Resident Evil 2. The pages also describe later Resident Evil 4 and 6 outfits, which remain separate. Hair is described as blonde or brown across designs; the 1998 R.P.D. version adds body armor.",
            [
                feature("hair", "blonde_hair", "Blonde hair in some designs", *leon_refs),
                feature("hair", "brown_hair", "Brown hair in some designs", *leon_refs),
                feature("hair", "curtained_hair", "Curtained hair", *leon_refs),
                feature("eyes", "blue_eyes", "Blue eyes", *leon_refs),
                feature("dress", "police_uniform", "Raccoon Police Department uniform", *leon_refs),
                feature("upper_body", "blue_shirt", "Blue shirt", *leon_refs),
                feature("lower_body", "blue_pants", "Blue pants", *leon_refs),
                feature("accessories", "elbow_pads", "Elbow pads", *leon_refs),
                feature("gloves", "fingerless_gloves", "Fingerless gloves", *leon_refs),
                feature("footwear", "boots", "Black boots", *leon_refs),
                feature("footwear", "black_footwear", "Black footwear", *leon_refs),
                feature("upper_body", "body_armor", "Body armor in the 1998 version", *leon_refs),
            ],
            "danbooru_gelbooru_wiki_reviewed",
        ),
    )

    rurino = "osawa_rurino"
    rurino_dan = body(con, "danbooru", rurino)
    rurino_gel = body(con, "gelbooru", rurino)
    rurino_dan_ref = f"danbooru:wiki:{rurino}"
    rurino_refs = (rurino_dan_ref, f"gelbooru:wiki:{rurino}")
    write_seed(
        "osawa_rurino.json",
        rurino,
        [
            source(
                "danbooru",
                rurino,
                span(
                    rurino_dan,
                    "She has [[blue eyes]]",
                    "* !post #6057341: [[Hasu no Sora school uniform]]",
                ),
            ),
            source(
                "gelbooru",
                rurino,
                span(rurino_gel, "She has [[blue eyes]]", "single [[fang]]."),
            ),
        ],
        default_profile(
            rurino,
            "Default 103rd-term appearance",
            "Both local wikis describe her blue eyes, blonde-to-blue gradient hair, twin tails, parted bangs, hair flowers, and fang. The wedding ring appears from her third year; younger Rurino is a separate appearance. Costumes are listed separately on the Danbooru page.",
            [
                feature("eyes", "blue_eyes", "Blue eyes", *rurino_refs),
                feature("hair", "long_hair", "Long hair", *rurino_refs),
                feature("hair", "blonde_hair", "Blonde roots fading to blue", *rurino_refs),
                feature("hair", "gradient_hair", "Blonde-to-blue gradient hair", *rurino_refs),
                feature("hair", "blue_hair", "Blue gradient ends", rurino_dan_ref),
                feature("hair_accessory", "twintails", "Twintails", *rurino_refs),
                feature("hair_accessory", "parted_bangs", "Parted bangs", *rurino_refs),
                feature("hair_accessory", "hair_flower", "White and pink flowers in her hair", *rurino_refs),
                feature("props", "white_flower", "White hair flower", *rurino_refs),
                feature("props", "pink_flower", "Pink hair flower", *rurino_refs),
                feature("face", "fang", "Single fang", *rurino_refs),
                feature("jewelry", "wedding_ring", "Wedding ring on the right ring finger from her third year", rurino_dan_ref),
            ],
            "danbooru_gelbooru_wiki_reviewed",
        ),
    )

    miku = "maekawa_miku"
    miku_texts = {site: body(con, site, miku) for site in ("danbooru", "gelbooru")}
    miku_refs = (f"danbooru:wiki:{miku}", f"gelbooru:wiki:{miku}")
    write_seed(
        "maekawa_miku.json",
        miku,
        [
            source(
                site,
                miku,
                span(text, "She is obsessed with cats,", "with her costume,"),
            )
            for site, text in miku_texts.items()
        ],
        default_profile(
            miku,
            "Cat-themed costume appearance",
            "The local wikis say Miku likes wearing cat ears and a cat tail with her costume. Other unit and idol costumes remain separate; only these accepted cat traits are represented here.",
            [
                feature("ears", "cat_ears", "Cat ears worn with her costume", *miku_refs),
                feature("tail", "cat_tail", "Cat tail worn with her costume", *miku_refs),
            ],
            "danbooru_gelbooru_wiki_reviewed",
        ),
    )
finally:
    con.close()

print("wrote natsuki_subaru.json, leon_s_kennedy.json, osawa_rurino.json, maekawa_miku.json")
