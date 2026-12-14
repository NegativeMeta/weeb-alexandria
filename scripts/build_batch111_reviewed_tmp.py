from __future__ import annotations

import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "tag_library.db"
OUT = ROOT / "seeds" / "appearance"
CAPTURED = "2026-09-27"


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
    return text[i:j]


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
    return {"facet": facet, "canonical_tag": tag, "value": value, "source_refs": list(refs)}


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
    kei = "kei_(blue_archive)"
    kei_texts = {site: body(con, site, kei) for site in ("danbooru", "gelbooru")}
    kei_excerpt = {
        "danbooru": span(
            kei_texts["danbooru"],
            "Originally depicted as being visually identical",
            "and a tsundere personality.",
        ),
        "gelbooru": span(
            kei_texts["gelbooru"],
            "Depicted as being visually identical",
            "[[pink eyes]].",
        ),
    }
    kei_refs = (f"danbooru:wiki:{kei}", f"gelbooru:wiki:{kei}")
    write_seed(
        "kei_blue_archive.json",
        kei,
        [source(site, kei, kei_excerpt[site]) for site in ("danbooru", "gelbooru")],
        profile(
            kei,
            "Kei's original Aris-like appearance",
            "The original presentation is described as visually identical to Aris apart from glowing pink eyes and, sometimes, a red halo. The later robot bodies and Decagrammaton white dress are separate appearances and are not merged here; these wikis do not provide candidate rows for the original body's shared traits.",
            [
                feature("eyes", "glowing_eyes", "Glowing eyes", *kei_refs),
                feature("eyes", "pink_eyes", "Pink eyes", *kei_refs),
                feature("headwear", "halo", "Red halo in some depictions", "danbooru:wiki:kei_(blue_archive)"),
            ],
        ),
    )

    lucoa = "lucoa_(maidragon)"
    lucoa_texts = {site: body(con, site, lucoa) for site in ("danbooru", "gelbooru")}
    lucoa_excerpt = {
        site: span(
            text,
            "She wears a black [[tank top]]",
            "Her [[horns]] are tube-shaped",
        )
        for site, text in lucoa_texts.items()
    }
    lucoa_refs = (f"danbooru:wiki:{lucoa}", f"gelbooru:wiki:{lucoa}")
    write_seed(
        "lucoa_maidragon.json",
        lucoa,
        [source(site, lucoa, lucoa_excerpt[site]) for site in ("danbooru", "gelbooru")],
        profile(
            lucoa,
            "Lucoa's standard appearance",
            "Both local wikis agree on her black tank top, red baseball cap, long hair and tube-shaped horns. The exact hair and eye colors and body measurements are not represented by accepted candidate rows in this snapshot and are left for later review.",
            [
                feature("hair", "long_hair", "Long hair", *lucoa_refs),
                feature("headwear", "baseball_cap", "Red baseball cap", *lucoa_refs),
                feature("horns", "horns", "Tube-shaped horns", *lucoa_refs),
                feature("upper_body", "tank_top", "Black tank top", *lucoa_refs),
            ],
        ),
    )

    specter = "specter_(arknights)"
    specter_texts = {site: body(con, site, specter) for site in ("danbooru", "gelbooru")}
    specter_excerpt = {
        site: span(text, "Uses a circular saw", "preferred weapon.")
        for site, text in specter_texts.items()
    }
    specter_refs = (f"danbooru:wiki:{specter}", f"gelbooru:wiki:{specter}")
    write_seed(
        "specter_arknights.json",
        specter,
        [source(site, specter, specter_excerpt[site]) for site in ("danbooru", "gelbooru")],
        profile(
            specter,
            "Specter's standard appearance",
            "The local wikis provide no clothing or body description, but both identify a circular saw as her preferred weapon. This sparse profile records that confirmed prop only; her listed skins and alternate form remain separate appearances for later batches.",
            [feature("props", "weapon", "Circular saw", *specter_refs)],
        ),
    )

    saki = "saki_(blue_archive)"
    saki_texts = {site: body(con, site, saki) for site in ("danbooru", "gelbooru")}
    saki_excerpt = {
        site: span(text, "She has [[short hair|short]]", "[[light machine gun]].")
        for site, text in saki_texts.items()
    }
    saki_refs = (f"danbooru:wiki:{saki}", f"gelbooru:wiki:{saki}")
    write_seed(
        "saki_blue_archive.json",
        saki,
        [source(site, saki, saki_excerpt[site]) for site in ("danbooru", "gelbooru")],
        profile(
            saki,
            "Sorai Saki's default Blue Archive appearance",
            "Both local wikis explicitly describe her short purple hair, blue eyes and default blue-and-white serafuku with a rabbit-ear helmet. The Angel's 24 uniform and swimsuit are listed separately and excluded from this default profile.",
            [
                feature("dress", "serafuku", "Blue-and-white serafuku", *saki_refs),
                feature("eyes", "blue_eyes", "Blue eyes", *saki_refs),
                feature("hair", "purple_hair", "Purple hair", *saki_refs),
                feature("hair", "short_hair", "Short hair", *saki_refs),
                feature("headwear", "helmet", "Rabbit-ear helmet", *saki_refs),
            ],
        ),
    )

    dimitri = "dimitri_alexandre_blaiddyd"
    dimitri_text = body(con, "e621", dimitri)
    dimitri_excerpt = span(
        dimitri_text,
        "Dimitri Alexandre Blaiddyd is a playable character",
        "wears an [[eyepatch]].",
    )
    dimitri_ref = f"e621:wiki:{dimitri}"
    write_seed(
        "dimitri_alexandre_blaiddyd.json",
        dimitri,
        [source("e621", dimitri, dimitri_excerpt)],
        profile(
            dimitri,
            "Dimitri Alexandre Blaiddyd's standard appearance",
            "The e621 bio confirms blonde hair and describes his route-dependent post-timeskip eyepatch: he loses an eye in all routes except Crimson Flower. Candidate hat and flower rows are substring matches from unrelated words and are excluded; detailed pre- and post-timeskip designs remain future appearance profiles.",
            [
                feature("face", "eyepatch", "Post-timeskip eyepatch except in the Crimson Flower route", dimitri_ref),
                feature("hair", "blonde_hair", "Blonde hair", dimitri_ref),
            ],
        ),
    )
finally:
    con.close()
