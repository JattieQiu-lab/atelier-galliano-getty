"""Fetch 18 diverse CC0 public-domain masterpieces directly from The Met Museum Open Access API."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess

# Curated Met Museum CC0 object IDs (with backup IDs per slot) across all 3 aesthetic houses:
CURATED_MET_SLOTS: dict[str, list[tuple[str, list[int]]]] = {
    "galliano-couture": [
        # French Haute Couture / 18th-19th c. Silk Evening Gowns, Baroque Gold, Rococo, Egyptian, Japanese Blossom
        ("01_couture_gown", [155779, 81123, 81122, 82441, 159150]),
        ("02_baroque_gold", [227739, 227849, 206989, 204812, 435882]),
        ("03_rococo_salon", [435739, 435742, 436435, 437984, 436838]),
        ("04_egyptian_gold", [544442, 544444, 544450, 544519, 544039]),
        ("05_cherry_blossom", [36491, 55561, 45434, 37358, 56241]),
        ("06_crimson_floral", [436534, 436524, 436947, 436965, 437397]),
    ],
    "getty-travertine": [
        # Van Gogh Irises, Monet Water Lilies, Roman Marble, Sargent Watercolor, Boscoreale Fresco, Cypress
        ("01_van_gogh_irises", [436528, 436535, 436532]),
        ("02_monet_garden", [437127, 437133, 437122]),
        ("03_roman_marble", [254819, 253348, 251427, 254502, 248132]),
        ("04_sargent_watercolor", [12113, 12118, 12127, 12106, 12110]),
        ("05_pompeii_fresco", [247017, 247008, 247009, 247010]),
        ("06_cypress_landscape", [436535, 436532, 435882, 437430, 436105]),
    ],
    "beverly-regency": [
        # Tropical Palms, Pink Blossoms, Sunlit Gardens, Neoclassical Gilt Interior, Orchids, Courtyard
        ("01_tropical_palm", [11145, 11146, 11122, 12121, 12122]),
        ("02_pink_blossom", [436965, 437394, 436534, 436947, 438817]),
        ("03_sunlit_garden", [437133, 437135, 437119, 12124, 12125]),
        ("04_regency_gilt", [204812, 206989, 198636, 207072, 208120]),
        ("05_botanical_floral", [437397, 436950, 437432, 436964, 436529]),
        ("06_courtyard_villa", [12106, 12107, 12110, 12115, 12128]),
    ],
}


def _curl_get(url: str, timeout: int = 18) -> bytes:
    p = subprocess.run(["curl.exe", "-fsSL", "--max-time", str(timeout), url], capture_output=True)
    if p.returncode != 0:
        raise RuntimeError(p.stderr.decode("utf-8", "ignore")[:120])
    return p.stdout


def fetch_slot(candidates: list[int], used_ids: set[int], dest: Path) -> dict | None:
    for oid in candidates:
        if oid in used_ids:
            continue
        try:
            obj = json.loads(
                _curl_get(f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{oid}", 12).decode("utf-8")
            )
        except Exception:
            continue
        img_url = obj.get("primaryImageSmall") or obj.get("primaryImage")
        if not img_url or not obj.get("isPublicDomain"):
            continue
        try:
            raw = _curl_get(img_url, 22)
            if len(raw) < 12_000:
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(raw)
            used_ids.add(oid)
            return {
                "objectID": oid,
                "title": obj.get("title", ""),
                "artist": obj.get("artistDisplayName", ""),
                "date": obj.get("objectDate", ""),
                "file": dest.name,
            }
        except Exception:
            continue
    return None


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    out_base = root / "assets" / "museum_raw"
    used_ids: set[int] = set()
    catalog: dict[str, list[dict]] = {}

    for house, slots in CURATED_MET_SLOTS.items():
        catalog[house] = []
        house_dir = out_base / house
        house_dir.mkdir(parents=True, exist_ok=True)
        for slug, ids in slots:
            dest = house_dir / f"{slug}.jpg"
            meta = fetch_slot(ids, used_ids, dest)
            if meta:
                print(f"  [{house}] {slug}.jpg <- #{meta['objectID']} {meta['title'][:46]} ({meta['date']})")
                catalog[house].append(meta)
            else:
                print(f"  [{house}] MISS {slug}")

    (out_base / "catalog.json").write_text(json.dumps(catalog, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Done! Fetched {len(used_ids)} unique Met Museum CC0 masterpieces.")


if __name__ == "__main__":
    main()
