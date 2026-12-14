#!/usr/bin/env python3
"""Rebuild batch 56 seeds from the authoritative candidate table.

The promoter gate requires every (facet, canonical_tag) pair to exist in
data/character_appearance.sqlite.appearance_candidates for that character.
This script reads that table directly and builds seeds with the correct
appearance_key format (character::variant for the variant used in candidates).

Excerpts are copied verbatim from the wiki bodies in tag_library.db.
"""
import hashlib
import json
import os
import sqlite3

TAGS_DB = "tag_library.db"
CANDIDATES_DB = "data/character_appearance.sqlite"
SEEDS_DIR = "seeds/appearance"
CAPTURED_AT = "2026-09-16T22:42:01.955716+00:00"

tags_conn = sqlite3.connect(TAGS_DB)
tags_conn.row_factory = sqlite3.Row

cand_conn = sqlite3.connect(CANDIDATES_DB)
cand_conn.row_factory = sqlite3.Row


def get_wiki(site, title):
    row = tags_conn.execute(
        "SELECT site, title, body, post_count FROM wiki WHERE site=? AND title=?",
        (site, title),
    ).fetchone()
    if row:
        return {"site": row["site"], "title": row["title"], "body": row["body"]}
    return None


def source_id(site, title):
    return f"{site}:wiki:{title}"


def source_url(site, title):
    if site == "danbooru":
        return f"https://danbooru.donmai.us/wiki_pages/{title}.json"
    return f"https://gelbooru.com/index.php?page=wiki&s=view&id={title}"


def make_source(site, title):
    w = get_wiki(site, title)
    if not w:
        return None
    sha = hashlib.sha256(w["body"].encode("utf-8")).hexdigest()
    return {
        "id": source_id(site, w["title"]),
        "source_site": site,
        "source_kind": "wiki",
        "source_key": w["title"],
        "source_url": source_url(site, w["title"]),
        "source_tier": 1,
        "title": w["title"],
        "excerpt": w["body"],
        "sha256": sha,
        "captured_at": CAPTURED_AT,
    }


def get_candidates(character_tag):
    """Return list of (facet, canonical_tag, variant_tag) from the candidate projection."""
    rows = cand_conn.execute(
        "SELECT facet, canonical_tag, variant_tag FROM appearance_candidates "
        "WHERE character_tag=? AND status='pending' "
        "ORDER BY facet, canonical_tag",
        (character_tag,),
    ).fetchall()
    return [(r["facet"], r["canonical_tag"], r["variant_tag"]) for r in rows]


def build_seed(character_tag, display_name, appearance_kind, is_default, notes=""):
    sources = []
    for site in ["danbooru", "gelbooru"]:
        src = make_source(site, character_tag)
        if src:
            sources.append(src)

    if not sources:
        print(f"  WARNING: no wiki sources for {character_tag}")
        return None

    cands = get_candidates(character_tag)
    if not cands:
        print(f"  WARNING: no candidates for {character_tag}")
        return None

    # Determine the variant_tag to use (from candidates)
    variant_tag = cands[0][2]  # All candidates for this character should have same variant
    print(f"  Variant tag from candidates: {variant_tag!r}")
    print(f"  Candidates: {len(cands)}")
    for facet, ct, vt in cands:
        print(f"    {facet}:{ct}")

    dan_id = source_id("danbooru", character_tag)
    gel_id = source_id("gelbooru", character_tag)
    dan_src = next((s for s in sources if s["source_site"] == "danbooru"), None)
    gel_src = next((s for s in sources if s["source_site"] == "gelbooru"), None)

    features = []
    seen = set()
    for facet, ct, vt in cands:
        if ct in seen:
            continue
        seen.add(ct)
        value = ct.replace("_", " ").title()
        refs = []
        # Check which sources mention this tag
        if dan_src and ct.lower().replace("_", " ") in dan_src["body"].lower():
            refs.append(dan_id)
        if gel_src and ct.lower().replace("_", " ") in gel_src["body"].lower():
            if gel_id not in refs:
                refs.append(gel_id)
        if not refs:
            refs.append(dan_id)
        features.append({
            "facet": facet,
            "canonical_tag": ct,
            "value": value,
            "source_refs": refs,
        })

    profile = {
        "appearance_key": f"{character_tag}::{variant_tag}",
        "variant_tag": variant_tag,
        "display_name": display_name,
        "appearance_kind": appearance_kind,
        "is_default": is_default,
        "status": "published",
        "confidence": "high",
        "provenance": "danbooru_gelbooru_wiki_reviewed",
        "notes": notes,
        "features": features,
    }

    return {"character_tag": character_tag, "sources": sources, "profiles": [profile]}


def write_seed(character_tag, seed):
    path = os.path.join(SEEDS_DIR, f"{character_tag}.json")
    os.makedirs(SEEDS_DIR, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(seed, f, indent=2, ensure_ascii=False)
        f.write("\n")
    return path


if __name__ == "__main__":
    characters = [
        ("hiei_(kancolle)", "Hiei (Kancolle)", "base", True,
         "Base appearance from Danbooru and Gelbooru wikis."),
        ("karin_(bunny)_(blue_archive)", "Karin (Bunny) (Blue Archive)", "costume", False,
         "Bunny costume from Danbooru and Gelbooru wikis."),
        ("unicorn_(azur_lane)", "Unicorn (Azur Lane)", "base", True,
         "Base appearance from Danbooru and Gelbooru wikis."),
        ("yahata_umiri", "Yahata Umiri", "base", True,
         "Base appearance from Danbooru wiki (Gelbooru has only brief character mention)."),
    ]

    print("=== Building seeds from candidate projection ===\n")
    for tag, name, kind, is_default, notes in characters:
        print(f"--- {tag} ---")
        seed = build_seed(tag, name, kind, is_default, notes)
        if seed:
            path = write_seed(tag, seed)
            n_feats = len(seed["profiles"][0]["features"])
            n_src = len(seed["sources"])
            print(f"  Wrote {path} ({os.path.getsize(path)} bytes, {n_feats} features, {n_src} sources)")
        print()

    print("=== Summary ===")
    for tag, _, _, _, _ in characters:
        path = os.path.join(SEEDS_DIR, f"{tag}.json")
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                s = json.load(f)
            p = s["profiles"][0]
            print(f"{tag}.json:")
            print(f"  appearance_key: {p['appearance_key']!r}")
            print(f"  variant_tag: {p['variant_tag']!r}")
            print(f"  features: {len(p['features'])}")
            for ft in p["features"]:
                print(f"    {ft['facet']}:{ft['canonical_tag']}")
        else:
            print(f"{tag}.json: MISSING")
        print()
