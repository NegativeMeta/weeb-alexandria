from __future__ import annotations

import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
DB = ROOT / "tag_library.db"
CANDS = ROOT / "data" / "character_appearance.sqlite"

from weeb_alexandria_mcp.appearance_schema import DEFAULT_FACETS  # noqa: E402

print("== DEFAULT_FACETS ==")
print(DEFAULT_FACETS)
print()

con = sqlite3.connect(f"file:{CANDS.as_posix()}?mode=ro", uri=True)
print("== observation source keys ==")
for row in con.execute(
    """
    select character_tag, variant_tag, source_site, source_kind, observed_tag
    from appearance_tag_observations
    where character_tag in ('mash_kyrielight_(dangerous_beast)','katsuragi_misato','miyafuji_yoshika')
      and observed_tag in ('ring','tail','hat','oni','weapon','hair','collar','vest','uniform','shirt','gloves','shoes','socks','shorts','dress','jacket','weapon','machine_gun')
    order by character_tag, observed_tag
    """
):
    print("   ", " | ".join(str(v) for v in row))
con.close()

wiki = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)

TARGETS = {
    "gran_(granblue_fantasy)": ["ring", "weapon", "hair", "oni", "dancer", "samurai"],
    "mash_kyrielight_(dangerous_beast)": ["ring", "craft_essence", "fur_trim", "revealing_clothes", "cosplay", "halloween"],
    "katsuragi_misato": ["tail", "ring", "dress", "hat", "beret", "jacket", "shirt", "shorts", "socks", "shoes"],
    "miyafuji_yoshika": ["hat", "ring", "tail", "hair", "uniform", "school_swimsuit", "tabi", "katana", "elf", "oni", "machine_gun"],
}

for character, terms in TARGETS.items():
    bodies = {
        row[0]: (row[1], row[2])
        for row in wiki.execute(
            "select site, title, body from wiki where title = ?", (character,)
        )
    }
    print("#" * 80)
    print("LITERAL MATCHES:", character)
    for term in terms:
        print(f"-- {term} --")
        for site, (title, body) in bodies.items():
            text = body or ""
            for match in re.finditer(re.escape(term), text, re.IGNORECASE):
                start = max(0, match.start() - 45)
                end = min(len(text), match.end() + 45)
                snippet = text[start:end].replace("\r", "").replace("\n", "\\n")
                print(f"   [{site}] ...{snippet}...")
    print()

wiki.close()
