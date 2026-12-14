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
    z3 = "z3_max_schultz_(kancolle)"
    z3_texts = {site: body(con, site, z3) for site in ("danbooru", "gelbooru")}
    z3_refs = (f"danbooru:wiki:{z3}", f"gelbooru:wiki:{z3}")
    write_seed(
        "z3_max_schultz_kancolle.json",
        z3,
        [
            source(
                site,
                z3,
                span(
                    text,
                    "In Kantai Collection, Z3 Max Schultz has",
                    "Maass']].",
                ),
            )
            for site, text in z3_texts.items()
        ],
        default_profile(
            z3,
            "Default Kantai Collection appearance",
            "Base Kantai Collection design only: short red hair, brown eyes, sailor hat, and matching sailor dress. The white sailor bikini and its bow belong to a separate summer appearance. The ring candidate is a substring match in during and is omitted.",
            [
                feature("hair", "short_hair", "Short hair", *z3_refs),
                feature("hair", "red_hair", "Red hair", *z3_refs),
                feature("eyes", "brown_eyes", "Brown eyes", *z3_refs),
                feature("headwear", "sailor_hat", "Sailor hat", *z3_refs),
                feature("dress", "sailor_dress", "Sailor dress matching Z1 Leberecht Maass", *z3_refs),
            ],
            "danbooru_gelbooru_wiki_reviewed",
        ),
    )

    lyn = "lyn_(fire_emblem)"
    lyn_texts = {site: body(con, site, lyn) for site in ("danbooru", "gelbooru")}
    lyn_refs = (f"danbooru:wiki:{lyn}", f"gelbooru:wiki:{lyn}")
    write_seed(
        "lyn_fire_emblem.json",
        lyn,
        [
            source(
                site,
                lyn,
                span(text, "She has [[green eyes]]", "usually in a [[ponytail]]."),
            )
            for site, text in lyn_texts.items()
        ],
        default_profile(
            lyn,
            "The Blazing Blade appearance",
            "Default description shared by both local wikis. Hero, seasonal, and alternate-form costumes listed on the pages remain separate. The generic tail candidate is unsupported by the character description and is omitted.",
            [
                feature("eyes", "green_eyes", "Green eyes", *lyn_refs),
                feature("hair", "green_hair", "Green hair", *lyn_refs),
                feature("hair", "very_long_hair", "Very long hair", *lyn_refs),
                feature("hair_accessory", "ponytail", "Ponytail", *lyn_refs),
            ],
            "danbooru_gelbooru_wiki_reviewed",
        ),
    )

    mydei = "mydei_(honkai:_star_rail)"
    mydei_texts = {site: body(con, site, mydei) for site in ("danbooru", "gelbooru")}
    mydei_refs = (f"danbooru:wiki:{mydei}", f"gelbooru:wiki:{mydei}")
    write_seed(
        "mydei_honkai_star_rail.json",
        mydei,
        [
            source(
                site,
                mydei,
                span(text, "He has [[blonde hair]]", "and a [[red cape]]."),
            )
            for site, text in mydei_texts.items()
        ],
        default_profile(
            mydei,
            "Default Mydeimos appearance",
            "Default outfit only; younger, chef, alternate-spacetime, Chimerric Park, and other listed designs stay separate. Cape and armor candidates have mismatched facets in the candidate index, so the profile keeps only the accurately classified accepted traits.",
            [
                feature("hair", "blonde_hair", "Blonde hair", *mydei_refs),
                feature("hair", "gradient_hair", "Blonde hair with red gradient ends", *mydei_refs),
                feature("hair", "red_hair", "Red gradient at the hair ends", *mydei_refs),
                feature("eyes", "red_eyes", "Red eyes", *mydei_refs),
                feature("footwear", "boots", "Armored boots", *mydei_refs),
            ],
            "danbooru_gelbooru_wiki_reviewed",
        ),
    )

    hanako = "hanako_(swimsuit)_(blue_archive)"
    hanako_dan = body(con, "danbooru", hanako)
    hanako_ref = f"danbooru:wiki:{hanako}"
    write_seed(
        "hanako_swimsuit_blue_archive.json",
        hanako,
        [
            source(
                "danbooru",
                hanako,
                span(
                    hanako_dan,
                    "In this costume, Hanako's [[ahoge]]",
                    "[[black sandals]].",
                ),
            )
        ],
        default_profile(
            hanako,
            "Swimsuit costume",
            "This character tag is Hanako's named swimsuit costume. The source supports a larger ahoge, pink bikini, oversized white shirt, and black sandals. The uncertain bikini-bottom detail and substring-derived ring candidate are omitted.",
            [
                feature("hair_accessory", "huge_ahoge", "Much larger ahoge than in her standard costume", hanako_ref),
                feature("upper_body", "pink_bikini", "Pink bikini with blue outlines and strings", hanako_ref),
                feature("upper_body", "oversized_shirt", "Oversized shirt worn over the bikini", hanako_ref),
                feature("upper_body", "white_shirt", "White shirt", hanako_ref),
                feature("footwear", "black_sandals", "Black sandals", hanako_ref),
            ],
            "danbooru_wiki_reviewed",
        ),
    )
finally:
    con.close()

print(
    "wrote z3_max_schultz_kancolle.json, lyn_fire_emblem.json, "
    "mydei_honkai_star_rail.json, hanako_swimsuit_blue_archive.json"
)
