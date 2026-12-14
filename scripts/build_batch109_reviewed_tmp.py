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
    bourbon = "mihono_bourbon_(umamusume)"
    bourbon_texts = {site: body(con, site, bourbon) for site in ("danbooru", "gelbooru")}
    bourbon_excerpt = {
        "danbooru": span(
            bourbon_texts["danbooru"],
            "She has [[long hair|long]]",
            "* !post #3076169: [[Tracen School Uniform]]",
        ),
        "gelbooru": span(
            bourbon_texts["gelbooru"],
            "* !post #3076169: [[Tracen School Uniform]]",
            "* !post #7607885: Racing Outfit",
        ),
    }
    bourbon_refs = (f"danbooru:wiki:{bourbon}", f"gelbooru:wiki:{bourbon}")
    write_seed(
        "mihono_bourbon_umamusume.json",
        bourbon,
        [source(site, bourbon, bourbon_excerpt[site]) for site in ("danbooru", "gelbooru")],
        profile(
            bourbon,
            "Mihono Bourbon's standard Tracen School Uniform appearance",
            "The Danbooru wiki describes her long brown hair, double-parted bangs and metal hairband; both local wikis list the Tracen School Uniform before her separately named racing and costume variants. Generic duplicate tags and unrelated linked characters are excluded.",
            [
                feature("dress", "tracen_school_uniform", "Tracen School Uniform", *bourbon_refs),
                feature("hair", "brown_hair", "Brown hair", "danbooru:wiki:mihono_bourbon_(umamusume)"),
                feature("hair", "long_hair", "Long hair", "danbooru:wiki:mihono_bourbon_(umamusume)"),
                feature("hair_accessory", "double_parted_bangs", "Double-parted bangs", "danbooru:wiki:mihono_bourbon_(umamusume)"),
                feature("hair_accessory", "metal_hairband", "Metal hairband", "danbooru:wiki:mihono_bourbon_(umamusume)"),
            ],
        ),
    )

    kaguya = "shinomiya_kaguya"
    kaguya_texts = {site: body(con, site, kaguya) for site in ("danbooru", "gelbooru")}
    kaguya_excerpt = {
        site: span(
            text,
            "She has [[red eyes|red]]",
            "[[hair ribbon]].",
        )
        for site, text in kaguya_texts.items()
    }
    kaguya_refs = (f"danbooru:wiki:{kaguya}", f"gelbooru:wiki:{kaguya}")
    write_seed(
        "shinomiya_kaguya.json",
        kaguya,
        [source(site, kaguya, kaguya_excerpt[site]) for site in ("danbooru", "gelbooru")],
        profile(
            kaguya,
            "Shinomiya Kaguya's usual appearance",
            "Both local wikis describe the usual red-eyed, black-haired appearance with a folded ponytail, Shuchiin Academy uniform and red hair ribbon. The long hair worn down and tsurime eyes belong to the separately described Ice form and are excluded from this default profile; generic duplicates and the 'Taketori' bamboo substring are also excluded.",
            [
                feature("body", "small_breasts", "Small breasts", *kaguya_refs),
                feature("dress", "shuuchiin_academy_school_uniform", "Shuchiin Academy school uniform", *kaguya_refs),
                feature("eyes", "red_eyes", "Red eyes", *kaguya_refs),
                feature("hair", "black_hair", "Black hair", *kaguya_refs),
                feature("hair", "short_hair", "Short hair", *kaguya_refs),
                feature("hair_accessory", "folded_ponytail", "Folded ponytail", *kaguya_refs),
                feature("hair_accessory", "parted_bangs", "Parted bangs", *kaguya_refs),
                feature("hair_accessory", "red_ribbon", "Red hair ribbon", *kaguya_refs),
                feature("hair_accessory", "sidelocks", "Sidelocks", *kaguya_refs),
            ],
        ),
    )
finally:
    con.close()
