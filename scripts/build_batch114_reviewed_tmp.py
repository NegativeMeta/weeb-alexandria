from __future__ import annotations

import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "tag_library.db"
OUT = ROOT / "seeds" / "appearance"
CAPTURED = "2026-10-06"

URLS = {
    "danbooru": "https://danbooru.donmai.us/wiki_pages/{title}.json",
    "gelbooru": "https://gelbooru.com/index.php?page=wiki&s=view&id={title}",
    "e621": "https://e621.net/wiki_pages/{title}",
}

con = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)


def body(site: str, title: str) -> str:
    row = con.execute("select body from wiki where site=? and title=?", (site, title)).fetchone()
    if row is None:
        raise RuntimeError(f"missing source {site}:{title}")
    return row[0] or ""


def span(text: str, start: str, end: str) -> str:
    i = text.index(start)
    j = text.index(end, i) + len(end)
    excerpt = text[i:j]
    assert excerpt in text, "excerpt is not a literal substring"
    return excerpt


def source(site: str, title: str, excerpt: str, name: str) -> dict:
    assert excerpt in body(site, title)
    return {
        "id": f"{site}:wiki:{title}",
        "source_site": site,
        "source_kind": "wiki",
        "source_key": title,
        "source_url": URLS[site].format(title=title),
        "source_tier": 1,
        "title": name,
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
    print(f"wrote {path.relative_to(ROOT)}")


# --------------------------------------------------------------------------- gran
gran = "gran_(granblue_fantasy)"
gran_excerpt = span(
    body("danbooru", gran),
    "He has [[short_hair|short]]",
    "His outfit depends on what his class is.",
)
gran_refs = (f"danbooru:wiki:{gran}", f"gelbooru:wiki:{gran}")
write_seed(
    "gran_granblue_fantasy.json",
    gran,
    [
        source("danbooru", gran, gran_excerpt, "Gran (Granblue Fantasy)"),
        source("gelbooru", gran, gran_excerpt, "Gran (Granblue Fantasy)"),
    ],
    profile(
        gran,
        "Gran's standard appearance",
        "Danbooru y Gelbooru coinciden literalmente en su descripcion fisica. El atuendo depende de la clase elegida, "
        "por lo que no se publica ninguna prenda. Se descartan falsos positivos por subcadena: ring ('Glorybringer', "
        "'Rising Force'), weapon ('Weapon Master'), oni ('protagonist', 'Honing Seeker') y dancer/samurai, que son "
        "nombres de clase (contexto), no rasgos visuales.",
        [
            feature("hair", "short_hair", "Short hair", *gran_refs),
            feature("hair", "brown_hair", "Brown hair", *gran_refs),
            feature("eyes", "brown_eyes", "Brown eyes", *gran_refs),
        ],
    ),
)

# ----------------------------------------------------------------------- sinclair
sinclair = "sinclair_(project_moon)"
sinclair_text = body("danbooru", sinclair)
sinclair_excerpt = span(sinclair_text, "He has [[short hair|short]]", "in his base identity.")
sinclair_refs = (f"danbooru:wiki:{sinclair}", f"gelbooru:wiki:{sinclair}")
write_seed(
    "sinclair_project_moon.json",
    sinclair,
    [
        source("danbooru", sinclair, sinclair_excerpt, "Sinclair (Project Moon)"),
        source("gelbooru", sinclair, sinclair_excerpt, "Sinclair (Project Moon)"),
    ],
    profile(
        sinclair,
        "Sinclair's standard Limbus Company appearance",
        "Ambas wikis describen el uniforme de los pecadores de Limbus Company y confirman los colores. El texto dice "
        "explicitamente que reemplaza el chaleco negro por tirantes, asi que black_vest/vest quedan fuera del perfil "
        "(candidatos falsos). El halberd y su inscripcion 'Vogel' no tienen candidato con faceta en esta proyeccion, "
        "por lo que se registran en notas y no como feature.",
        [
            feature("hair", "short_hair", "Short hair", *sinclair_refs),
            feature("hair", "blonde_hair", "Blonde hair", *sinclair_refs),
            feature("eyes", "yellow_eyes", "Yellow eyes", *sinclair_refs),
            feature("upper_body", "white_shirt", "White collared shirt", *sinclair_refs),
            feature("neck", "red_necktie", "Red necktie", *sinclair_refs),
            feature("lower_body", "black_pants", "Black pants", *sinclair_refs),
            feature("jacket", "black_coat", "Black coat", *sinclair_refs),
            feature("dress", "uniform", "Limbus Company sinner uniform", *sinclair_refs),
            feature("accessories", "suspenders", "Suspenders in place of the black vest", *sinclair_refs),
            feature("gloves", "black_gloves", "Black gloves", *sinclair_refs),
        ],
    ),
)

# ------------------------------------------------------------------ katsuragi misato
misato = "katsuragi_misato"
misato_excerpt = span(
    body("danbooru", misato),
    "She has [[long hair|long]]",
    "and [[denim shorts|denim]] [[short shorts]].",
)
misato_ref = f"danbooru:wiki:{misato}"
write_seed(
    "katsuragi_misato.json",
    misato,
    [source("danbooru", misato, misato_excerpt, "Katsuragi Misato")],
    profile(
        misato,
        "Katsuragi Misato's standard appearance",
        "Solo Danbooru describe su apariencia; Gelbooru cubre la ficha sin rasgos visuales. Se publica el atuendo "
        "principal (vestido negro, chaqueta roja corta, zapatos negros con calcetines verdes y boina roja opcional). "
        "La ropa casual de la pagina se declara 'official alternate costume' y se deja fuera del perfil base. "
        "Se descartan falsos positivos: tail (de 'ponytail') y ring (de 'wearing').",
        [
            feature("hair", "long_hair", "Long hair", misato_ref),
            feature("hair", "wavy_hair", "Wavy hair", misato_ref),
            feature("hair", "purple_hair", "Purple hair", misato_ref),
            feature("hair_accessory", "parted_bangs", "Parted bangs", misato_ref),
            feature("hair_accessory", "ponytail", "Sometimes tied in a ponytail", misato_ref),
            feature("hair_accessory", "sidelocks", "Sidelocks", misato_ref),
            feature("eyes", "brown_eyes", "Dark brown eyes", misato_ref),
            feature("dress", "black_dress", "Black dress", misato_ref),
            feature("jacket", "red_jacket", "Cropped red jacket", misato_ref),
            feature("legwear", "green_socks", "Green socks", misato_ref),
            feature("footwear", "black_shoes", "Black shoes", misato_ref),
            feature("headwear", "beret", "Sometimes wears a red beret", misato_ref),
        ],
    ),
)

# ------------------------------------------------------------------ miyafuji yoshika
yoshika = "miyafuji_yoshika"
dan_text = body("danbooru", yoshika)
dan_excerpt = span(
    dan_text,
    "Miyafuji Yoshika (\u5bae\u85e4\u82b3\u4f73) is the main character",
    "blue school uniform]].",
)
gel_excerpt = span(
    body("gelbooru", yoshika),
    "A teen girl with short brown hair.",
    "A teen girl with short brown hair.",
)
dan_ref = f"danbooru:wiki:{yoshika}"
gel_ref = f"gelbooru:wiki:{yoshika}"
write_seed(
    "miyafuji_yoshika.json",
    yoshika,
    [
        source("danbooru", yoshika, dan_excerpt, "Miyafuji Yoshika"),
        source("gelbooru", yoshika, gel_excerpt, "Miyafuji Yoshika"),
    ],
    profile(
        yoshika,
        "Miyafuji Yoshika's standard appearance",
        "Danbooru describe el pelo corto castano y el uniforme escolar azul con el traje de bano escolar debajo; "
        "Gelbooru coincide en el pelo corto castano. La cola y las orejas de Mameshiba solo aparecen cuando usa su "
        "magia, por lo que quedan fuera del perfil base. Solo se publican los pares que existen como candidatos en la "
        "proyeccion: el builder no genero candidatos para school_swimsuit ni short_hair (sus observaciones quedaron "
        "sin faceta), asi que se difieren en lugar de inventarse. Se descartan falsos positivos: hat (de 'that'), ring "
        "(de 'during', 'tiring', 'hearing'), oni (de 'protagonist', 'summoning'), elf (de 'selfless') y tabi (de "
        "'stabilizer').",
        [
            feature("hair", "brown_hair", "Short brown hair", dan_ref, gel_ref),
            feature("dress", "school_uniform", "Blue school uniform", dan_ref),
        ],
    ),
)

con.close()
