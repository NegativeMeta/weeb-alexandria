# Weeb Alexandria

## About the project

Weeb Alexandria is a project that unifies anime, otaku, weeb, NSFW, and SFW knowledge into a single, simple, locally hosted knowledge base.

It gives local AI agents access to reliable information about the topics you ask them about, helping them retrieve grounded data and reduce hallucinations in this area of knowledge.

The project combines tag definitions, aliases, implications, characters, franchises, artists, traits, appearance/outfit cards, sources, and other useful information for anime-related research and image generation.

Coverage is growing incrementally. The long-term goal is to provide sourced, structured information for every character represented in the source databases and each meaningful appearance or outfit. This is a large ongoing effort: the current snapshot has broad tag and wiki coverage, while reviewed character and appearance profiles cover only part of that set.

## Current snapshot

The current `tag_library.db` snapshot contains approximately:

- **1.42 million unique tags**
- **1.51 million tag records** across sources
- **673,000 wiki entries**
- **592,000 wiki entries with definitions**
- **38,000 tag aliases**
- **25,000 active aliases**
- **24,000 tag implications**
- **21,000 active implications**

Database size: approximately **874 MB**.

Published appearance profiles: **1131** (base + outfit variants). Full list: [`docs/PUBLISHED_PROFILES.md`](docs/PUBLISHED_PROFILES.md).

Snapshot date: **2026-12-13**.

These counts refer to the published database snapshot and may change between releases.

## Quick Start

### 1. Get the project

Clone the repository or download its source files into a local directory:

```bash
git clone https://github.com/NegativeMeta/weeb-alexandria.git "<WEEB_ALEXANDRIA_DIR>"
```

#### Alternative: without the Git CLI

Open the GitHub repository in a browser:

```text
https://github.com/NegativeMeta/weeb-alexandria
```

Select **Code → Download ZIP**, extract the archive, and use the extracted folder as `<WEEB_ALEXANDRIA_DIR>`.

### 1.1 Set up the MCP's Python environment

Install Python 3.10 or newer. From the project directory, create the local environment and install the pinned MCP dependency:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

`.venv` is intentionally excluded from Git, so create it on each machine before running `run.bat` or the index-building commands.

For source-import scripts that read Parquet files, install the optional data dependencies too:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-data.txt
```

### 2. Download the database

Download the public database snapshot from Hugging Face:

```bash
hf download negativemeta/weeb-alexandria tag_library.db \
  --repo-type dataset \
  --local-dir "<WEEB_ALEXANDRIA_DIR>"
```

#### Alternative: without the Hugging Face CLI

Open the dataset in a browser:

```text
https://huggingface.co/datasets/negativemeta/weeb-alexandria
```

Open **Files and versions**, download `tag_library.db`, and place it in `<WEEB_ALEXANDRIA_DIR>`.

The database must be located at:

```text
<WEEB_ALEXANDRIA_DIR>\tag_library.db
```

For a snapshot created with the previous shared category map, preview the source-category repair before building indexes:

```powershell
.\.venv\Scripts\python.exe scripts\normalize_combined_tag_categories.py
.\.venv\Scripts\python.exe scripts\normalize_combined_tag_categories.py --apply
```

The preview reports whether changes are needed. `--apply` creates a backup under `data/backups/` before updating the database.

### 2.1 Build the character-context index (recommended)

The derived index helps resolve queries such as `Rika Higurashi` by separating the character name from the franchise context. It also records canonical work relations such as:

```text
furude_rika → higurashi_no_naku_koro_ni
```

Build or rebuild it with:

```bash
.venv/Scripts/python.exe scripts/build_context_index.py
```

It creates `data/character_context.sqlite` with the `character_context`, `character_work_context`, and `context_index_metadata` tables. The index is local/generated, intentionally excluded from Git, and should be rebuilt after replacing `tag_library.db`. Metadata records the source database size, SHA-256, sidecar state, row counts, and index schema version. The MCP ignores stale or incomplete context indexes and falls back to its regular resolution path.

### 2.2 Build the tag-search index (recommended)

The optional FTS5 index accelerates partial searches over tag names and aliases. Build or rebuild it after replacing `tag_library.db`:

```bash
.venv/Scripts/python.exe scripts/build_search_index.py
```

It creates `data/tag_search.sqlite`, stores the source SHA-256 and indexed row count, and is intentionally excluded from Git. The MCP validates those values (including SQLite sidecars) and automatically falls back to the main SQLite queries when the index is missing, stale, partial, malformed, or unopenable.

### 3. Connect it to Hermes

Register the local stdio MCP server:

```bash
hermes mcp add weeb-alexandria \
  --command "C:\\Windows\\System32\\cmd.exe" \
  --args /d /c "<WEEB_ALEXANDRIA_DIR>\\run.bat"
```

### 4. Connect it to LM Studio

Open **Program → Install → Edit mcp.json** and add:

```json
{
  "mcpServers": {
    "weeb-alexandria": {
      "command": "C:\\Windows\\System32\\cmd.exe",
      "args": [
        "/d",
        "/c",
        "<WEEB_ALEXANDRIA_DIR>\\run.bat"
      ]
    }
  }
}
```

Start a new chat and confirm that the six Weeb Alexandria tools are available.

### 5. Try it in a conversation

You do not need to call the MCP tools manually. Ask the model naturally, for example:

```text
Tell me what Inugami Korone looks like. You can use Weeb Alexandria to check the character information and relevant tags.
```

The model can use the appropriate Weeb Alexandria tool, such as `get_character`, `search_characters`, or `search_knowledge`, and then explain the result in normal language.

### Multi-tag searches

If `search_knowledge` receives several tags joined in one query, for example `blushing red face`, it can return `query_mode: "multi_tag"`, separate `tag_library.query_parts`, and a top-level `query_recommendation`. Agents should read `query_recommendation.queries`, call `search_knowledge` once for each query, and combine the results only after those independent searches.

A written prompt is handled the same way: the query is cut on punctuation and into short windows, quality adjectives (`finished`, `cinematic`, `controlled`, `sharp`, `focus`) are dropped, phrase rewrites fix combinations that are not tags (`adult woman` → `mature_female`), and at most 12 of the most specific parts come back, with `query_parts_total` reporting how many were found. A part whose word only matched by prefix keeps no result rather than answering with a guess (`skin` used to return `skin_fang`).

```json
{
  "query_recommendation": {
    "action": "search_each_tag_separately",
    "queries": ["blushing", "red face"]
  }
}
```

Known multi-word tags such as `red face` and `closed mouth` remain intact. Contextual character or franchise queries such as `Fuwawa Hololive` and `Mococo Hololive` are preserved instead of being split.

## Appearance and outfit cards

See [`docs/PUBLISHED_PROFILES.md`](docs/PUBLISHED_PROFILES.md) for the complete list of **1131 published appearance profiles** (base appearances and outfit variants).

Appearance data is split into a base profile and separate outfit/variant profiles. Canonical rows live in `tag_library.db`:"

- `character_appearance_profiles` — one row per base appearance or outfit variant.
- `character_appearance_features` — one row per facet/tag, such as `hair`, `eyes`, `dress`, or `footwear`.
- `appearance_facet_catalog` — controlled facet definitions and semantic groups (`visual`, `identity`, `context`).
- `character_appearance_sources` — source catalog for Danbooru, Gelbooru, reference posts, and curated seeds.
- `character_appearance_feature_sources` — feature-level evidence, counts, and conflicts.

The optional `data/character_appearance.sqlite` contains observations and `pending` candidates generated from captured wikis/post samples. Candidates are never exposed as canonical MCP facts until explicitly reviewed and promoted.

Build candidates from the local wiki snapshot:

```bash
.venv/Scripts/python.exe scripts/build_appearance_candidates.py \\
  --character inugami_korone
```

A captured Danbooru JSON/JSONL post sample can be added explicitly:

```bash
.venv/Scripts/python.exe scripts/build_appearance_candidates.py \\
  --character inugami_korone \\
  --posts-jsonl raw/appearance/danbooru/reference_posts/3466244.json
```

Promote only a reviewed seed:

```bash
.venv/Scripts/python.exe scripts/promote_appearance.py \\
  --input seeds/appearance/inugami_korone.json
```

The MCP tool is:

```text
get_character(character, variant=None, include_evidence=False, evidence_limit=100)
```

For example, `get_character("inugami_korone")` returns the base appearance plus the reviewed `1st_costume`, `street`, and `new_year` profiles. Clothing from one variant is not merged into another variant's base profile.

The controlled taxonomy includes appendage facets such as `wings`, visual detail
facets such as `markings` and `effects`, and non-visual audit facets such as
`context` and `expression`. New seeds must use the catalog names; legacy names
such as `clothing` and `hair_style` are normalized before promotion. The MCP
keeps the existing `features` grouping and additively returns `facet_metadata`.

For the complete profile contract, evidence rules, review checklist, and first five-character batch, see [`docs/CHARACTER_APPEARANCE_PROFILES.md`](docs/CHARACTER_APPEARANCE_PROFILES.md).

## Structure

```text
WeebAlexandria/
├── weeb_alexandria_mcp/   Active MCP server
├── .venv/                  Python runtime for the MCP
├── tag_library.db          Main unified knowledge base
├── raw/                    Downloaded source data
│   ├── animadex/           Original AnimaDex database
│   ├── appearance/         Captured appearance wikis/posts
│   ├── danbooru/
│   ├── e621/               Processed wiki and tag data
│   ├── gelbooru/
│   └── danbooru_wiki_extra/
├── reports/                Audits and review lists
├── scripts/                Data maintenance and fusion scripts
├── seeds/appearance/       Reviewed appearance seeds
├── data/character_context.sqlite
│                           Derived character-context index (local)
├── data/character_appearance.sqlite
│                           Derived appearance observations/candidates (local)
├── data/tag_search.sqlite
│                           Optional FTS5 tag-search index (local)
├── data/backups/           Database backups
├── CREDITS.md              Credits and source information
├── run.bat                 MCP launcher
└── README.md
```

The original AnimaDex web application, legacy MCP, and visual assets are not part of the active runtime. They are preserved reversibly at:

```text
C:\Users\johin\Code_Library\AI\WeebAlexandria_legacy_archive
```

## Databases

`tag_library.db` contains:

- Tags and categories.
- Danbooru, e621, and Gelbooru definitions.
- Aliases and implications.
- Synthetic definitions marked with `lang='llm'`.
- Owned structured character profiles and trait mappings (`character_profiles`, `trait_definitions`, and `character_traits`).
- Canonical appearance/outfit profiles and feature-level provenance (`character_appearance_profiles`, `character_appearance_features`, `character_appearance_sources`, and `character_appearance_feature_sources`).
- Artist and copyright discovery from the global `tags` table.

`raw/animadex/animadex.db` is preserved under its original name for audit and seed recovery only. The active MCP does not open it and does not require any legacy structured tables.

The historical structured seed and migration record are documented in [`docs/ANIMADEX_VALUE_ANALYSIS.md`](docs/ANIMADEX_VALUE_ANALYSIS.md). `search_knowledge` returns tag-library results; structured characters live in `search_characters`.

## MCP

Launcher:

```text
run.bat
```

Available tools:

- `search_knowledge`
- `get_knowledge`
- `search_characters`
- `resolve_character`
- `get_character`
- `get_sources_status`

Weeb Alexandria performs its queries locally and does not require the original AnimaDex Flask server.

## Response size

Every answer lands in the calling model's context, so the payloads stay bounded:

- `search_characters` shows `page_size=25` rows by default and returns `detail: "summary"`
  (each trait as `{facet, value}`). Ask for `detail: "full"` when you need `evidence_tag`:
  a 72-row page with per-trait evidence weighed 94 KB (~23 500 tokens).
- `search_knowledge` returns at most 12 `query_parts` for a written prompt, while
  `query_parts_total` reports how many segments were found.
- `scripts/mcp_payload_budget.py` measures all six tools against per-case byte budgets and
  fails when one grows past its limit.

## Glossary

See [`GLOSSARY.md`](GLOSSARY.md) for a simple explanation of the database contents and MCP tools. Spanish, Simplified Chinese, and Japanese versions are available in [`GLOSSARY.es.md`](GLOSSARY.es.md), [`GLOSSARY.zh-CN.md`](GLOSSARY.zh-CN.md), and [`GLOSSARY.ja.md`](GLOSSARY.ja.md).

## Credits and sources

- [AnimaDex](https://github.com/zetaneko/AnimaDex) — historical source of the small structured seed; retained for attribution and migration provenance, not as an active runtime dependency.
- [Danbooru](https://danbooru.donmai.us/) — wiki, tag metadata, aliases, implications, and popularity data.
- [e621](https://e621.net/) — wiki and tag metadata.
- [Gelbooru](https://gelbooru.com/) — wiki and tag metadata.
- [`CREDITS.md`](CREDITS.md) — full acknowledgements, attribution, and source details.
