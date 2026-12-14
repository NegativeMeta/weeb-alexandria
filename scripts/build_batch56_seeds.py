#!/usr/bin/env python3
"""Build and verify appearance seeds for batch 56."""
import hashlib
import json
import os
import sqlite3

DB = "tag_library.db"
SEEDS_DIR = "seeds/appearance"
CAPTURED_AT = "2026-09-16T22:42:01.955716+00:00"

conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row


def get_wiki(site, title):
    row = conn.execute(
        "SELECT site, title, body, post_count FROM wiki WHERE site=? AND title=?",
        (site, title),
    ).fetchone()
    if row:
        return {
            "site": row["site"],
            "title": row["title"],
            "body": row["body"],
            "post_count": row["post_count"],
        }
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


def verify_excerpts(sources, feature_candidates):
    """feature_candidates: list of (facet, canonical_tag, literal_text, value)"""
    results = {}
    for src in sources:
        body = src["excerpt"]
        site_key = f"{src['source_site']}:{src['source_kind']}:{src['source_key']}"
        results[site_key] = {}
        for facet, canon, literal, value in feature_candidates:
            found = literal.lower() in body.lower()
            results[site_key][canon] = found
    return results


def build_seed(character_tag, variant_tag, display_name, appearance_kind, is_default,
               feature_list, sources, notes=""):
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
        "features": feature_list,
    }
    return {
        "character_tag": character_tag,
        "sources": sources,
        "profiles": [profile],
    }


def write_seed(character_tag, seed):
    path = os.path.join(SEEDS_DIR, f"{character_tag}.json")
    os.makedirs(SEEDS_DIR, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(seed, f, indent=2, ensure_ascii=False)
        f.write("\n")
    return path


# ============================================================
# hiei_(kancolle)
# ============================================================
print("=== hiei_(kancolle) ===")
sources_hiei = [
    s for s in [
        make_source("danbooru", "hiei_(kancolle)"),
        make_source("gelbooru", "hiei_(kancolle)"),
    ]
    if s
]

dan_body_hiei = next((s["excerpt"] for s in sources_hiei if s["source_site"] == "danbooru"), "")
gel_body_hiei = next((s["excerpt"] for s in sources_hiei if s["source_site"] == "gelbooru"), "")

features_def_hiei = [
    # (facet, canonical_tag, literal_to_find, display_value)
    ("hair", "short_hair", "short hair", "Short Hair"),
    ("hair", "brown_hair", "brown hair", "Brown Hair"),
    ("hair", "flipped_hair", "flipped hair", "Flipped Hair"),
    ("hair_accessory", "hairband", "hairband", "Hairband"),
    ("lower_body", "green_skirt", "green_skirt", "Green Skirt"),
    ("lower_body", "skirt", "skirt", "Skirt"),
    ("footwear", "thigh_boots", "thigh boots", "Thigh Boots"),
    ("dress", "uniform", "uniform", "Uniform"),
    ("context", "miko", "miko", "Miko"),
    ("context", "nontraditional_miko", "nontraditional_miko", "Nontraditional Miko"),
    ("jewelry", "ring", "ring", "Ring"),
]

verification_hiei = {}
for src in sources_hiei:
    body = src["excerpt"]
    sk = f"{src['source_site']}:wiki:{src['source_key']}"
    verification_hiei[sk] = {}
    for facet, canon, literal, value in features_def_hiei:
        verification_hiei[sk][canon] = literal.lower() in body.lower()

print("Verification:")
for sk, checks in verification_hiei.items():
    print(f"  {sk}:")
    for canon, found in checks.items():
        print(f"    {canon}: {found}")

feature_list_hiei = []
for facet, canon, literal, value in features_def_hiei:
    dan_ok = verification_hiei.get("danbooru:wiki:hiei_(kancolle)", {}).get(canon, False)
    gel_ok = verification_hiei.get("gelbooru:wiki:hiei_(kancolle)", {}).get(canon, False)
    refs = []
    if dan_ok:
        refs.append(source_id("danbooru", "hiei_(kancolle)"))
    if gel_ok:
        refs.append(source_id("gelbooru", "hiei_(kancolle)"))
    if refs:
        feature_list_hiei.append({
            "facet": facet,
            "canonical_tag": canon,
            "value": value,
            "source_refs": refs,
        })

print(f"Features to publish: {len(feature_list_hiei)}")
seed_hiei = build_seed(
    "hiei_(kancolle)", "hiei_(kancolle)", "Hiei (Kancolle)", "base", True,
    feature_list_hiei, sources_hiei,
    notes="Base appearance from Danbooru and Gelbooru wikis.",
)
path_hiei = write_seed("hiei_(kancolle)", seed_hiei)
print(f"Wrote {path_hiei} ({os.path.getsize(path_hiei)} bytes, {len(feature_list_hiei)} features)")

# ============================================================
# karin_(bunny)_(blue_archive)
# ============================================================
print("\n=== karin_(bunny)_(blue_archive) ===")
sources_karin = [
    s for s in [
        make_source("danbooru", "karin_(bunny)_(blue_archive)"),
        make_source("gelbooru", "karin_(bunny)_(blue_archive)"),
    ]
    if s
]

dan_body_karin = next((s["excerpt"] for s in sources_karin if s["source_site"] == "danbooru"), "")
gel_body_karin = next((s["excerpt"] for s in sources_karin if s["source_site"] == "gelbooru"), "")

features_def_karin = [
    ("species", "playboy_bunny", "playboy bunny", "Playboy Bunny"),
    ("ears", "fake_animal_ears", "fake animal ears", "Fake Animal Ears"),
    ("ears", "rabbit_ears", "rabbit ears", "Rabbit Ears"),
    ("tail", "fake_tail", "fake tail", "Fake Tail"),
    ("tail", "rabbit_tail", "rabbit tail", "Rabbit Tail"),
    ("dress", "black_leotard", "black leotard", "Black Leotard"),
    ("footwear", "black_footwear", "black footwear", "Black Footwear"),
    ("footwear", "pumps", "pumps", "Pumps"),
    ("neck", "blue_bowtie", "blue bowtie", "Blue Bowtie"),
    ("neck", "collar", "collar", "Collar"),
    ("neck", "detached_collar", "detached collar", "Detached Collar"),
    ("neck", "white_collar", "white collar", "White Collar"),
    ("neck", "wing_collar", "wing collar", "Wing Collar"),
    ("legwear", "fishnet_pantyhose", "fishnet pantyhose", "Fishnet Pantyhose"),
    ("legwear", "pantyhose", "pantyhose", "Pantyhose"),
    ("hair", "hair", " hair ", "Hair"),
    ("hair", "very_long_hair", "very long hair", "Very Long Hair"),
    ("hair_accessory", "hair_intakes", "hair intakes", "Hair Intakes"),
    ("hair_accessory", "official_alternate_hairstyle", "official alternate hairstyle", "Official Alternate Hairstyle"),
    ("hair_accessory", "ponytail", "ponytail", "Ponytail"),
    ("hair_accessory", "sidelocks", "sidelocks", "Sidelocks"),
    ("accessories", "bow", " bow", "Bow"),
]

verification_karin = {}
for src in sources_karin:
    body = src["excerpt"]
    sk = f"{src['source_site']}:wiki:{src['source_key']}"
    verification_karin[sk] = {}
    for facet, canon, literal, value in features_def_karin:
        verification_karin[sk][canon] = literal.lower() in body.lower()

print("Verification:")
for sk, checks in verification_karin.items():
    print(f"  {sk}:")
    for canon, found in checks.items():
        print(f"    {canon}: {found}")

feature_list_karin = []
for facet, canon, literal, value in features_def_karin:
    dan_ok = verification_karin.get("danbooru:wiki:karin_(bunny)_(blue_archive)", {}).get(canon, False)
    gel_ok = verification_karin.get("gelbooru:wiki:karin_(bunny)_(blue_archive)", {}).get(canon, False)
    refs = []
    if dan_ok:
        refs.append(source_id("danbooru", "karin_(bunny)_(blue_archive)"))
    if gel_ok:
        refs.append(source_id("gelbooru", "karin_(bunny)_(blue_archive)"))
    if refs:
        feature_list_karin.append({
            "facet": facet,
            "canonical_tag": canon,
            "value": value,
            "source_refs": refs,
        })

print(f"Features to publish: {len(feature_list_karin)}")
seed_karin = build_seed(
    "karin_(bunny)_(blue_archive)", "karin_(bunny)_(blue_archive)",
    "Karin (Bunny) (Blue Archive)", "costume", False,
    feature_list_karin, sources_karin,
    notes="Bunny costume from Danbooru and Gelbooru wikis.",
)
path_karin = write_seed("karin_(bunny)_(blue_archive)", seed_karin)
print(f"Wrote {path_karin} ({os.path.getsize(path_karin)} bytes, {len(feature_list_karin)} features)")

# ============================================================
# unicorn_(azur_lane)
# ============================================================
print("\n=== unicorn_(azur_lane) ===")
sources_unicorn = [
    s for s in [
        make_source("danbooru", "unicorn_(azur_lane)"),
        make_source("gelbooru", "unicorn_(azur_lane)"),
    ]
    if s
]

dan_body_u = next((s["excerpt"] for s in sources_unicorn if s["source_site"] == "danbooru"), "")
gel_body_u = next((s["excerpt"] for s in sources_unicorn if s["source_site"] == "gelbooru"), "")

features_def_unicorn = [
    ("body", "petite", "petite", "Petite"),
    ("hair", "long_hair", "long hair", "Long Hair"),
    ("hair", "purple_hair", "purple hair", "Purple Hair"),
    ("eyes", "purple_eyes", "purple eyes", "Purple Eyes"),
    ("dress", "white_dress", "white dress", "White Dress"),
    ("dress", "dress", "dress", "Dress"),
    ("jewelry", "ring", "ring", "Ring"),
]

verification_unicorn = {}
for src in sources_unicorn:
    body = src["excerpt"]
    sk = f"{src['source_site']}:wiki:{src['source_key']}"
    verification_unicorn[sk] = {}
    for facet, canon, literal, value in features_def_unicorn:
        verification_unicorn[sk][canon] = literal.lower() in body.lower()

print("Verification:")
for sk, checks in verification_unicorn.items():
    print(f"  {sk}:")
    for canon, found in checks.items():
        print(f"    {canon}: {found}")

feature_list_unicorn = []
for facet, canon, literal, value in features_def_unicorn:
    dan_ok = verification_unicorn.get("danbooru:wiki:unicorn_(azur_lane)", {}).get(canon, False)
    gel_ok = verification_unicorn.get("gelbooru:wiki:unicorn_(azur_lane)", {}).get(canon, False)
    refs = []
    if dan_ok:
        refs.append(source_id("danbooru", "unicorn_(azur_lane)"))
    if gel_ok:
        refs.append(source_id("gelbooru", "unicorn_(azur_lane)"))
    if refs:
        feature_list_unicorn.append({
            "facet": facet,
            "canonical_tag": canon,
            "value": value,
            "source_refs": refs,
        })

print(f"Features to publish: {len(feature_list_unicorn)}")
seed_unicorn = build_seed(
    "unicorn_(azur_lane)", "unicorn_(azur_lane)", "Unicorn (Azur Lane)", "base", True,
    feature_list_unicorn, sources_unicorn,
    notes="Base appearance from Danbooru and Gelbooru wikis.",
)
path_unicorn = write_seed("unicorn_(azur_lane)", seed_unicorn)
print(f"Wrote {path_unicorn} ({os.path.getsize(path_unicorn)} bytes, {len(feature_list_unicorn)} features)")

# ============================================================
# yahata_umiri
# ============================================================
print("\n=== yahata_umiri ===")
sources_yahata = [
    s for s in [
        make_source("danbooru", "yahata_umiri"),
        make_source("gelbooru", "yahata_umiri"),
    ]
    if s
]

dan_body_y = next((s["excerpt"] for s in sources_yahata if s["source_site"] == "danbooru"), "")
gel_body_y = next((s["excerpt"] for s in sources_yahata if s["source_site"] == "gelbooru"), "")

# Danbooru has the full description; Gelbooru is brief
features_def_yahata = [
    ("dress", "hanasakigawa_school_uniform", "hanasakigawa school uniform", "Hanasakigawa School Uniform"),
    ("dress", "uniform", "uniform", "Uniform"),
]

verification_yahata = {}
for src in sources_yahata:
    body = src["excerpt"]
    sk = f"{src['source_site']}:wiki:{src['source_key']}"
    verification_yahata[sk] = {}
    for facet, canon, literal, value in features_def_yahata:
        verification_yahata[sk][canon] = literal.lower() in body.lower()

print("Verification:")
for sk, checks in verification_yahata.items():
    print(f"  {sk}:")
    for canon, found in checks.items():
        print(f"    {canon}: {found}")

feature_list_yahata = []
for facet, canon, literal, value in features_def_yahata:
    dan_ok = verification_yahata.get("danbooru:wiki:yahata_umiri", {}).get(canon, False)
    gel_ok = verification_yahata.get("gelbooru:wiki:yahata_umiri", {}).get(canon, False)
    refs = []
    if dan_ok:
        refs.append(source_id("danbooru", "yahata_umiri"))
    if gel_ok:
        refs.append(source_id("gelbooru", "yahata_umiri"))
    if refs:
        feature_list_yahata.append({
            "facet": facet,
            "canonical_tag": canon,
            "value": value,
            "source_refs": refs,
        })

print(f"Features to publish: {len(feature_list_yahata)}")
seed_yahata = build_seed(
    "yahata_umiri", "yahata_umiri", "Yahata Umiri", "base", True,
    feature_list_yahata, sources_yahata,
    notes="Base appearance from Danbooru wiki (Gelbooru has only brief character mention).",
)
path_yahata = write_seed("yahata_umiri", seed_yahata)
print(f"Wrote {path_yahata} ({os.path.getsize(path_yahata)} bytes, {len(feature_list_yahata)} features)")

# ============================================================
# Summary
# ============================================================
print("\n=== SUMMARY ===")
for tag in ["hiei_(kancolle)", "karin_(bunny)_(blue_archive)", "unicorn_(azur_lane)", "yahata_umiri"]:
    path = os.path.join(SEEDS_DIR, f"{tag}.json")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            s = json.load(f)
        n_feats = len(s["profiles"][0]["features"])
        n_src = len(s["sources"])
        print(f"{tag}.json: {n_feats} features, {n_src} sources, {os.path.getsize(path)} bytes")
    else:
        print(f"{tag}.json: MISSING")
