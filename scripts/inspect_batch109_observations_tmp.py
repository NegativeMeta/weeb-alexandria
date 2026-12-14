import sqlite3

characters = [
    "akagi_miria",
    "reizei_mako",
    "mihono_bourbon_(umamusume)",
    "peroro_(blue_archive)",
    "shinomiya_kaguya",
]

con = sqlite3.connect("file:data/character_appearance.sqlite?mode=ro", uri=True)
for character in characters:
    print(f"\n## {character} observations")
    rows = con.execute(
        "SELECT variant_tag,source_site,source_kind,observed_tag,facet_guess,"
        "support_count,sample_size,support_ratio FROM appearance_tag_observations "
        "WHERE character_tag=? ORDER BY variant_tag,source_site,source_kind,observed_tag",
        (character,),
    )
    for row in rows:
        print(" | ".join(str(value) for value in row))
con.close()
