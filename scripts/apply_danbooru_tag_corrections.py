#!/usr/bin/env python3
"""Create an auditable corrected JSONL sidecar from Danbooru post metadata.

The input post JSONL is never modified. Corrections are joined by exact
Danbooru post ID from the pinned Grio43/Tag_cleaning Parquet manifest, and the
result can be passed to build_appearance_candidates.py with --posts-jsonl.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import tempfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parents[1]
DATASET_NAME = "Grio43/Tag_cleaning"
DATASET_REVISION = "0b2315d72d6d6e078c67b56860eeeb5be5f93975"
DATASET_SHA256 = "fccaf30a495dddc429796bdef53599db753f3dddd3b0b309fb234eb8b09d5806"

CATEGORY_KEYS = {
    "gen": ("general", "tag_string_general", "general_tags"),
    "char": ("character", "tag_string_character", "character_tags"),
    "copyright": ("copyright", "tag_string_copyright", "copyright_tags"),
    "artist": ("artist", "tag_string_artist", "artist_tags"),
    "meta": ("meta", "tag_string_meta", "meta_tags"),
}
ID_FIELDS = ("post_id", "id", "source_key")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def read_jsonl(path: Path) -> Iterable[tuple[int, dict[str, Any]]]:
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_number}: invalid JSON: {exc}") from exc
            if not isinstance(record, dict):
                raise ValueError(f"{path}:{line_number}: expected a JSON object")
            yield line_number, record


def danbooru_post_id(record: dict[str, Any]) -> str | None:
    site = str(record.get("source_site") or record.get("site") or "").strip().casefold()
    if not site:
        source_url = str(record.get("source_url") or "").casefold()
        if "danbooru.donmai.us/" in source_url:
            site = "danbooru"
    if site != "danbooru":
        return None
    for field in ID_FIELDS:
        value = record.get(field)
        if value is None or isinstance(value, bool):
            continue
        post_id = str(value).strip()
        if re.fullmatch(r"\d+", post_id):
            return post_id
    return None


def _tag_set(value: Any) -> set[str]:
    if isinstance(value, str):
        return {tag for tag in value.split() if tag}
    if isinstance(value, list):
        return {str(tag).strip() for tag in value if str(tag).strip()}
    return set()


def _read_category(record: dict[str, Any], category: str) -> set[str]:
    keys = CATEGORY_KEYS[category]
    nested = record.get("tags")
    if isinstance(nested, dict):
        for key in keys:
            if key in nested:
                return _tag_set(nested[key])
    for key in keys:
        if key in record:
            return _tag_set(record[key])
    return set()


def _format_like(value: Any, tags: set[str]) -> str | list[str]:
    ordered = sorted(tags)
    return ordered if isinstance(value, list) else " ".join(ordered)


def _write_category(record: dict[str, Any], category: str, tags: set[str]) -> None:
    keys = CATEGORY_KEYS[category]
    nested = record.get("tags")
    if isinstance(nested, dict):
        present = [key for key in keys if key in nested]
        for key in present:
            nested[key] = _format_like(nested[key], tags)
        if not present:
            nested[keys[0]] = sorted(tags)
    present = [key for key in keys[1:] if key in record]
    for key in present:
        record[key] = _format_like(record[key], tags)
    # The appearance candidate builder reads tag_string_character directly;
    # keep this canonical field synchronized even for nested input schemas.
    canonical_field = keys[1]
    record[canonical_field] = " ".join(sorted(tags))


def _sync_character_selection(record: dict[str, Any]) -> list[str]:
    """Keep preselected appearance identity consistent with corrected char tags."""
    character_tag = str(record.get("character_tag") or "").strip()
    if not character_tag:
        return []
    character_tags = _read_category(record, "char")
    if character_tag not in character_tags:
        record["character_tag"] = ""
        record["variant_tag"] = ""
        return ["selected character tag was removed; candidate builder will skip this post"]

    variants = sorted(
        tag for tag in character_tags
        if tag != character_tag and tag.startswith(character_tag + "_(")
    )
    current_variant = str(record.get("variant_tag") or "").strip()
    effects: list[str] = []
    if current_variant and current_variant != character_tag and current_variant not in character_tags:
        effects.append("selected variant tag was removed by the correction")
    if len(variants) > 1 and current_variant not in variants:
        record["variant_tag"] = ""
        effects.append("multiple variant tags remain; candidate builder needs an explicit choice")
    elif len(variants) == 1 and current_variant in {"", character_tag}:
        record["variant_tag"] = variants[0]
        if current_variant != variants[0]:
            effects.append("selected variant from corrected character tags")
    elif current_variant not in variants and len(variants) == 0:
        record["variant_tag"] = character_tag
        if current_variant and current_variant != character_tag:
            effects.append("fell back to the character's base appearance after variant removal")
    elif current_variant and current_variant != character_tag and current_variant not in variants:
        record["variant_tag"] = variants[0] if len(variants) == 1 else ""
    return effects


def collect_post_ids(posts_path: Path) -> tuple[set[str], Counter[str]]:
    ids: set[str] = set()
    counts: Counter[str] = Counter()
    for _, record in read_jsonl(posts_path):
        counts["records"] += 1
        site = str(record.get("source_site") or record.get("site") or "").strip().casefold()
        if not site and "danbooru.donmai.us/" in str(record.get("source_url") or "").casefold():
            site = "danbooru"
        if site != "danbooru":
            counts["non_danbooru_or_unidentified"] += 1
            continue
        counts["danbooru_records"] += 1
        post_id = danbooru_post_id(record)
        if post_id is None:
            counts["danbooru_records_without_numeric_id"] += 1
            continue
        ids.add(post_id)
    counts["unique_danbooru_post_ids"] = len(ids)
    return ids, counts


def read_manifest(path: Path, post_ids: set[str]) -> dict[str, dict[str, dict[str, set[str]]]]:
    try:
        import pyarrow.parquet as parquet
    except ImportError as exc:
        raise RuntimeError(
            "Parquet support is optional; install it with "
            "`.venv\\Scripts\\python.exe -m pip install -r requirements-data.txt`."
        ) from exc

    actual_sha256 = sha256_file(path)
    if actual_sha256 != DATASET_SHA256:
        raise ValueError(
            f"manifest SHA-256 mismatch: expected {DATASET_SHA256}, got {actual_sha256}; "
            "review and pin a new dataset revision before using it"
        )

    try:
        parquet_file = parquet.ParquetFile(path)
    except Exception as exc:
        raise ValueError(f"could not read correction manifest {path}: {exc}") from exc
    required = {"post_id", "add", "remove"}
    missing = required.difference(parquet_file.schema_arrow.names)
    if missing:
        raise ValueError(f"correction manifest is missing columns: {sorted(missing)}")

    result: dict[str, dict[str, dict[str, set[str]]]] = {}
    for batch in parquet_file.iter_batches(
        batch_size=100_000, columns=["post_id", "add", "remove"]
    ):
        for post_id, additions, removals in zip(
            batch.column(0).to_pylist(),
            batch.column(1).to_pylist(),
            batch.column(2).to_pylist(),
        ):
            post_id = str(post_id)
            if post_id not in post_ids:
                continue
            categories = result.setdefault(post_id, {})
            for action, values in (("add", additions), ("remove", removals)):
                for item in values or []:
                    prefix, separator, tag = str(item).partition(":")
                    if not separator or prefix not in CATEGORY_KEYS or not tag.strip():
                        raise ValueError(
                            f"unsupported manifest action for post {post_id}: {item!r}"
                        )
                    categories.setdefault(prefix, {"add": set(), "remove": set()})[
                        action
                    ].add(tag.strip())
    return result


def apply_corrections(record: dict[str, Any], changes: dict[str, dict[str, set[str]]]) -> tuple[int, int]:
    lineage: dict[str, dict[str, list[str]]] = {}
    added_effective = removed_effective = 0
    for category, delta in sorted(changes.items()):
        current = _read_category(record, category)
        additions = delta["add"]
        removals = delta["remove"]
        added_effective += len(additions - current)
        removed_effective += len(removals & current)
        updated = (current | additions) - removals
        _write_category(record, category, updated)
        lineage[category] = {
            "add": sorted(additions),
            "remove": sorted(removals),
        }
    if lineage:
        record["tag_correction_lineage"] = {
            "dataset": DATASET_NAME,
            "revision": DATASET_REVISION,
            "sha256": DATASET_SHA256,
            "categories": lineage,
        }
        if "char" in changes:
            identity_effects = _sync_character_selection(record)
            if identity_effects:
                record["tag_correction_lineage"]["identity_effects"] = identity_effects
    return added_effective, removed_effective


def apply_manifest(posts_path: Path, manifest_path: Path, output_path: Path,
                   overwrite: bool = False) -> dict[str, Any]:
    posts_path = posts_path.resolve()
    manifest_path = manifest_path.resolve()
    output_path = output_path.resolve()
    if posts_path == output_path:
        raise ValueError("output JSONL must not overwrite the input posts JSONL")
    if output_path.exists() and not overwrite:
        raise FileExistsError(f"output already exists; pass --overwrite to replace it: {output_path}")

    source_size = posts_path.stat().st_size
    source_sha256 = sha256_file(posts_path)
    post_ids, input_counts = collect_post_ids(posts_path)
    corrections = read_manifest(manifest_path, post_ids)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    fd, temp_name = tempfile.mkstemp(
        prefix=f".{output_path.name}.", suffix=".tmp", dir=output_path.parent
    )
    os.close(fd)
    temp_path = Path(temp_name)
    matched_ids = set(corrections)
    modified_records = changed_tags_added = changed_tags_removed = 0
    action_counts: dict[str, Counter[str]] = defaultdict(Counter)
    try:
        with temp_path.open("w", encoding="utf-8", newline="\n") as output:
            for _, original in read_jsonl(posts_path):
                record = dict(original)
                post_id = danbooru_post_id(record)
                changes = corrections.get(post_id or "")
                if changes:
                    modified_records += 1
                    added, removed = apply_corrections(record, changes)
                    changed_tags_added += added
                    changed_tags_removed += removed
                    for category, delta in changes.items():
                        action_counts[category]["add_declared"] += len(delta["add"])
                        action_counts[category]["remove_declared"] += len(delta["remove"])
                output.write(json.dumps(record, ensure_ascii=False) + "\n")
        if posts_path.stat().st_size != source_size or sha256_file(posts_path) != source_sha256:
            raise RuntimeError("input posts JSONL changed while applying corrections")
        if sha256_file(manifest_path) != DATASET_SHA256:
            raise RuntimeError("correction manifest changed while applying corrections")
        if output_path.exists() and not overwrite:
            raise FileExistsError(
                f"output appeared during processing; refusing to replace it: {output_path}"
            )
        os.replace(temp_path, output_path)
    except Exception:
        temp_path.unlink(missing_ok=True)
        raise

    return {
        "input_records": input_counts["records"],
        "danbooru_records": input_counts["danbooru_records"],
        "records_skipped_non_danbooru_or_unidentified": input_counts[
            "non_danbooru_or_unidentified"
        ],
        "unique_danbooru_post_ids": input_counts["unique_danbooru_post_ids"],
        "matched_manifest_posts": len(matched_ids),
        "records_with_corrections": modified_records,
        "declared_actions_by_category": {
            category: dict(sorted(counts.items()))
            for category, counts in sorted(action_counts.items())
        },
        "effective_tags_added": changed_tags_added,
        "effective_tags_removed": changed_tags_removed,
        "dataset": DATASET_NAME,
        "revision": DATASET_REVISION,
        "manifest_sha256": DATASET_SHA256,
        "input_sha256": source_sha256,
        "output_sha256": sha256_file(output_path),
        "output": str(output_path),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--posts-jsonl", required=True, type=Path,
                        help="Captured Danbooru post metadata; images are not needed.")
    parser.add_argument("--corrections-parquet", required=True, type=Path,
                        help="Local copy of the pinned Grio43/Tag_cleaning Parquet file.")
    parser.add_argument("--output-jsonl", required=True, type=Path,
                        help="New corrected sidecar JSONL; input is never overwritten.")
    parser.add_argument("--overwrite", action="store_true",
                        help="Allow replacing an existing output sidecar.")
    args = parser.parse_args()
    summary = apply_manifest(
        args.posts_jsonl, args.corrections_parquet, args.output_jsonl,
        overwrite=args.overwrite,
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
