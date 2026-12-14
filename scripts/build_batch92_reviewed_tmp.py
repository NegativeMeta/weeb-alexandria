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
    nian = "nian_(arknights)"
    nian_texts = {site: body(con, site, nian) for site in ("danbooru", "gelbooru")}
    nian_refs = (f"danbooru:wiki:{nian}", f"gelbooru:wiki:{nian}")
    write_seed(
        "nian_arknights.json",
        nian,
        [
            source(
                site,
                nian,
                span(text, "She is portrayed with [[long hair|long]]", "distinctive red pattern on the chest side."),
            )
            for site, text in nian_texts.items()
        ],
        default_profile(
            nian,
            "Default Arknights appearance",
            "Default look only; Elite II and Unfettered Freedom designs are separate. Features follow the two local wikis, including the flame-tipped tail detail.",
            [
                feature("hair", "long_hair", "Long hair", *nian_refs),
                feature("hair", "grey_hair", "Grey hair", *nian_refs),
                feature("hair_accessory", "sidelocks", "Sidelocks", *nian_refs),
                feature("eyes", "purple_eyes", "Purple eyes", *nian_refs),
                feature("ears", "pointy_ears", "Pointed ears", *nian_refs),
                feature("horns", "red_horns", "Two red horns", *nian_refs),
                feature("tail", "tail", "Flame-tipped tail", *nian_refs),
                feature("upper_body", "tube_top", "Red bandeau-style tube top", *nian_refs),
                feature("accessories", "black_belt", "Black belt", *nian_refs),
                feature("lower_body", "white_shorts", "White shorts", *nian_refs),
                feature("footwear", "boots", "Greyish-white boots", *nian_refs),
                feature("jacket", "white_jacket", "White jacket with a red chest-side pattern", *nian_refs),
            ],
            "danbooru_gelbooru_wiki_reviewed",
        ),
    )

    syaro = "kirima_syaro"
    syaro_texts = {site: body(con, site, syaro) for site in ("danbooru", "gelbooru")}
    syaro_refs = (f"danbooru:wiki:{syaro}", f"gelbooru:wiki:{syaro}")
    write_seed(
        "kirima_syaro.json",
        syaro,
        [
            source(
                site,
                syaro,
                span(text, "She has [[short hair|short]]", "or [[green eyes]]."),
            )
            for site, text in syaro_texts.items()
        ],
        default_profile(
            syaro,
            "Default appearance",
            "Both local wikis agree on her hair and bangs. Eye color is explicitly described as aqua, blue, or green across depictions, so all three accepted color candidates are contextualized rather than treated as simultaneous.",
            [
                feature("hair", "short_hair", "Short hair", *syaro_refs),
                feature("hair", "wavy_hair", "Wavy hair", *syaro_refs),
                feature("hair", "blonde_hair", "Blonde hair", *syaro_refs),
                feature("hair_accessory", "blunt_bangs", "Blunt bangs", *syaro_refs),
                feature("eyes", "aqua_eyes", "Aqua eyes in some depictions", *syaro_refs),
                feature("eyes", "blue_eyes", "Blue eyes in some depictions", *syaro_refs),
                feature("eyes", "green_eyes", "Green eyes in some depictions", *syaro_refs),
            ],
            "danbooru_gelbooru_wiki_reviewed",
        ),
    )

    seele = "seele_vollerei"
    seele_texts = {site: body(con, site, seele) for site in ("danbooru", "gelbooru")}
    seele_refs = (f"danbooru:wiki:{seele}", f"gelbooru:wiki:{seele}")
    write_seed(
        "seele_vollerei.json",
        seele,
        [
            source(
                site,
                seele,
                span(text, "She has [[blue eyes]]", "overall theme is changed from blue to red."),
            )
            for site, text in seele_texts.items()
        ],
        default_profile(
            seele,
            "Default blue-themed appearance",
            "This profile records the shared base description: blue eyes and black-and-blue two-tone hair. The alter-ego takeover changes the overall theme to red, and the many named forms and costumes listed on the pages remain separate. The root ring and wings candidates are not supported by the descriptive passage and are omitted.",
            [
                feature("eyes", "blue_eyes", "Blue eyes", *seele_refs),
                feature("hair", "two_tone_hair", "Black-and-blue two-tone hair", *seele_refs),
                feature("hair", "black_hair", "Black portion of the two-tone hair", *seele_refs),
                feature("hair", "blue_hair", "Blue portion of the two-tone hair", *seele_refs),
            ],
            "danbooru_gelbooru_wiki_reviewed",
        ),
    )

    tomoe = "tomoe_gozen_(fate)"
    tomoe_texts = {site: body(con, site, tomoe) for site in ("danbooru", "gelbooru")}
    tomoe_refs = (f"danbooru:wiki:{tomoe}", f"gelbooru:wiki:{tomoe}")
    write_seed(
        "tomoe_gozen_fate.json",
        tomoe,
        [
            source(
                site,
                tomoe,
                span(text, "Has [[black horns]]", "showing some [[sideboob]]."),
            )
            for site, text in tomoe_texts.items()
        ],
        default_profile(
            tomoe,
            "Fate/Grand Order appearance family",
            "This source describes several ascension looks: black horns become visible from second ascension and turn red in the third; hair color ranges across aqua, light blue, and grey. The standard outfit is a short white kimono with detached sleeves and hakama. Her later sleeveless-turtleneck outfit and swimsuit Saber form remain separate. Weapon details are included as character equipment, not as clothing.",
            [
                feature("horns", "black_horns", "Black horns visible from second ascension", *tomoe_refs),
                feature("horns", "red_horns", "Horns turn red in third ascension", *tomoe_refs),
                feature("hair", "very_long_hair", "Very long hair", *tomoe_refs),
                feature("hair", "aqua_hair", "Aqua hair in some depictions", *tomoe_refs),
                feature("hair", "light_blue_hair", "Light blue hair in some depictions", *tomoe_refs),
                feature("hair", "grey_hair", "Grey hair in some depictions", *tomoe_refs),
                feature("hair_accessory", "ponytail", "Sometimes wears a ponytail", *tomoe_refs),
                feature("eyes", "red_eyes", "Red eyes", *tomoe_refs),
                feature("accessories", "red_bow", "Sometimes wears a red bow", *tomoe_refs),
                feature("dress", "short_kimono", "Short kimono", *tomoe_refs),
                feature("dress", "white_kimono", "White kimono", *tomoe_refs),
                feature("sleeves", "detached_sleeves", "Detached sleeves", *tomoe_refs),
                feature("lower_body", "hakama_pants", "Hakama pants", *tomoe_refs),
                feature("props", "bow_(weapon)", "Uses a bow as one of her weapons", *tomoe_refs),
                feature("props", "weapon", "Wields a sword, naginata, and bow", *tomoe_refs),
            ],
            "danbooru_gelbooru_wiki_reviewed",
        ),
    )

    kiso = "kiso_(kancolle)"
    kiso_texts = {site: body(con, site, kiso) for site in ("danbooru", "gelbooru")}
    kiso_refs = (f"danbooru:wiki:{kiso}", f"gelbooru:wiki:{kiso}")
    write_seed(
        "kiso_kancolle.json",
        kiso,
        [
            source(
                site,
                kiso,
                span(text, "The Kuma-class", "probably a fake as well)."),
            )
            for site, text in kiso_texts.items()
        ],
        default_profile(
            kiso,
            "Kantai Collection base appearance",
            "Base form only: short blue or green hair, a right-eye eyepatch, green left eye, hat, right-shoulder pauldron, and Kiso's skirted serafuku. Kai Ni's cape and cutlass are a separate appearance. The yellow right eye is only described in a damaged depiction and may be fake; the substring-derived ring candidate is excluded.",
            [
                feature("hair", "short_hair", "Short hair", *kiso_refs),
                feature("hair", "blue_hair", "Blue-haired depiction", *kiso_refs),
                feature("hair", "green_hair", "Green-haired depiction", *kiso_refs),
                feature("face", "eyepatch", "Eyepatch over the right eye", *kiso_refs),
                feature("eyes", "green_eyes", "Green left eye", *kiso_refs),
                feature("eyes", "yellow_eyes", "Right eye may appear yellow in a damaged depiction", *kiso_refs),
                feature("headwear", "hat", "Hat", *kiso_refs),
                feature("dress", "serafuku", "White-and-green serafuku", *kiso_refs),
                feature("lower_body", "skirt", "Skirt", *kiso_refs),
                feature("sleeves", "single_pauldron", "Single pauldron on the right shoulder", *kiso_refs),
            ],
            "danbooru_gelbooru_wiki_reviewed",
        ),
    )
finally:
    con.close()

print(
    "wrote nian_arknights.json, kirima_syaro.json, seele_vollerei.json, "
    "tomoe_gozen_fate.json, kiso_kancolle.json"
)
