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
    elysia = "elysia_(miss_pink_elf)_(honkai_impact)"
    elysia_texts = {site: body(con, site, elysia) for site in ("danbooru", "gelbooru")}
    elysia_refs = (f"danbooru:wiki:{elysia}", f"gelbooru:wiki:{elysia}")
    write_seed(
        "elysia_miss_pink_elf_honkai_impact.json",
        elysia,
        [
            source(
                site,
                elysia,
                span(text, 'Her "Miss Pink Elf" outfit consists of ', "on her left hand."),
            )
            for site, text in elysia_texts.items()
        ],
        default_profile(
            elysia,
            "Miss Pink Elf battlesuit",
            "This is Elysia's default Miss Pink Elf battlesuit. Summer Miss Elf, Miss Pink, and XMas Cottage are separate outfits. The candidate snapshot does not support the strapless top or black shrug, so those details are left out.",
            [
                feature("upper_body", "white_shirt", "White top", *elysia_refs),
                feature("lower_body", "black_shorts", "Black short shorts", *elysia_refs),
                feature("lower_body", "short_shorts", "Short shorts", *elysia_refs),
                feature("legwear", "black_thighhighs", "Black thigh-high legwear", *elysia_refs),
                feature("footwear", "thigh_boots", "Thigh-high boots", *elysia_refs),
                feature("footwear", "high_heel_boots", "High-heeled boots", *elysia_refs),
                feature("gloves", "black_gloves", "Single black glove on the left hand", *elysia_refs),
                feature("gloves", "single_glove", "Single glove on the left hand", *elysia_refs),
            ],
            "danbooru_gelbooru_wiki_reviewed",
        ),
    )

    seaport = "seaport_princess"
    seaport_dan = body(con, "danbooru", seaport)
    seaport_gel = body(con, "gelbooru", seaport)
    seaport_refs = (f"danbooru:wiki:{seaport}", f"gelbooru:wiki:{seaport}")
    write_seed(
        "seaport_princess.json",
        seaport,
        [
            source(
                "danbooru",
                seaport,
                span(seaport_dan, "She is depicted with ", "[[ribbed dress]]."),
            ),
            source(
                "gelbooru",
                seaport,
                seaport_gel.strip(),
            ),
        ],
        default_profile(
            seaport,
            "Default Kantai Collection appearance",
            "The local visual descriptions support long white hair, red eyes, a single horn, and a short ribbed dress. The ring candidate is a substring match from during the event description and is omitted.",
            [
                feature("hair", "very_long_hair", "Very long hair", *seaport_refs),
                feature("hair", "white_hair", "White hair", *seaport_refs),
                feature("eyes", "red_eyes", "Red eyes", *seaport_refs),
                feature("horns", "single_horn", "Single horn", *seaport_refs),
                feature("dress", "short_dress", "Short dress", *seaport_refs),
                feature("dress", "ribbed_dress", "Ribbed dress", *seaport_refs),
            ],
            "danbooru_gelbooru_wiki_reviewed",
        ),
    )

    charizard = "charizard"
    charizard_dan = body(con, "danbooru", charizard)
    charizard_e621 = body(con, "e621", charizard)
    charizard_refs = (f"danbooru:wiki:{charizard}", f"e621:wiki:{charizard}")
    write_seed(
        "charizard.json",
        charizard,
        [
            source(
                "danbooru",
                charizard,
                span(charizard_dan, "A large, [[dragon|draconic]] creature", "flaming tail tip]]."),
            ),
            source(
                "e621",
                charizard,
                span(
                    charizard_e621,
                    "Charizard is a draconic, bipedal Pokémon.",
                    "cream-colored soles under its feet.",
                ),
            ),
        ],
        default_profile(
            charizard,
            "Canon feral appearance",
            "This profile follows the canon feral design. Mega X, Mega Y, Gigantamax, and anthro depictions are separate forms. Only accepted candidate traits are recorded, so colors and limb details from e621 remain unstructured for now.",
            [
                feature("horns", "horns", "Horns", *charizard_refs),
                feature("wings", "wings", "Wings", *charizard_refs),
                feature("tail", "tail", "Tail with a flame at the tip", *charizard_refs),
                feature("face", "fangs", "Two visible upper-jaw fangs", f"e621:wiki:{charizard}"),
            ],
            "danbooru_e621_wiki_reviewed",
        ),
    )

    atlanta = "atlanta_(kancolle)"
    atlanta_texts = {site: body(con, site, atlanta) for site in ("danbooru", "gelbooru")}
    atlanta_refs = (f"danbooru:wiki:{atlanta}", f"gelbooru:wiki:{atlanta}")
    write_seed(
        "atlanta_kancolle.json",
        atlanta,
        [
            source(
                site,
                atlanta,
                span(text, "Visually, she is tall", "four [[turret]]s and a [[crane_(machine)|]]."),
            )
            for site, text in atlanta_texts.items()
        ],
        default_profile(
            atlanta,
            "Default Kantai Collection appearance",
            "Both local wikis agree on this design. Ship machinery is in the excerpt but not modeled as a personal clothing feature. The ring candidate is unrelated prose and is omitted.",
            [
                feature("hair", "long_hair", "Long hair", *atlanta_refs),
                feature("hair", "brown_hair", "Brown hair", *atlanta_refs),
                feature("hair_accessory", "two_side_up", "Two side-up hairstyle", *atlanta_refs),
                feature("hair_accessory", "anchor_hair_ornament", "Anchor hair ornament", *atlanta_refs),
                feature("eyes", "grey_eyes", "Grey eyes", *atlanta_refs),
                feature("headwear", "garrison_cap", "Black garrison cap numbered 51", *atlanta_refs),
                feature("jewelry", "star_earrings", "Silver star earrings", *atlanta_refs),
                feature("upper_body", "white_shirt", "White dress shirt", *atlanta_refs),
                feature("dress", "dress_shirt", "Dress shirt", *atlanta_refs),
                feature("sleeves", "long_sleeves", "Long sleeves", *atlanta_refs),
                feature("lower_body", "high_waist_skirt", "High-waisted skirt", *atlanta_refs),
                feature("lower_body", "black_skirt", "Black skirt", *atlanta_refs),
                feature("lower_body", "suspender_skirt", "Suspender skirt", *atlanta_refs),
                feature("legwear", "garter_straps", "Garter straps below the skirt", *atlanta_refs),
                feature("footwear", "rudder_footwear", "Rudder-shaped boots", *atlanta_refs),
                feature("footwear", "black_footwear", "Black footwear", *atlanta_refs),
                feature("gloves", "white_gloves", "White gloves", *atlanta_refs),
                feature("gloves", "partially_fingerless_gloves", "Partially fingerless gloves", *atlanta_refs),
            ],
            "danbooru_gelbooru_wiki_reviewed",
        ),
    )
finally:
    con.close()

print(
    "wrote elysia_miss_pink_elf_honkai_impact.json, seaport_princess.json, "
    "charizard.json, atlanta_kancolle.json"
)
