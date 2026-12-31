"""Responsive art-directed AVIF/WebP image helper for Sunfish Boat Rides Naivasha (PRD §14.1, Gate IMG01)."""
import json
from functools import lru_cache
from pathlib import Path
from django.conf import settings
from django.templatetags.static import static

MANIFEST_PATH = Path(settings.BASE_DIR) / 'static' / 'images' / 'lake' / 'media_manifest.json'

# Presets prevent portrait-in-landscape waste (fixing Vela's 94/100 Website Grader failure)
PRESET_CONFIG = {
    'hero_desktop': {'ratio': (16, 9), 'widths': (960, 1280, 1600)},
    'hero_mobile': {'ratio': (4, 5), 'widths': (360, 480, 640)},
    'card_4_3': {'ratio': (4, 3), 'widths': (320, 480, 640, 800)},
    'editorial_16_10': {'ratio': (16, 10), 'widths': (480, 768, 1024)},
}


@lru_cache(maxsize=1)
def load_media_manifest() -> dict:
    if not MANIFEST_PATH.exists():
        return {}
    return json.loads(MANIFEST_PATH.read_text(encoding='utf-8'))


def get_media_entry(key: str) -> dict | None:
    manifest = load_media_manifest()
    if key in manifest:
        return manifest[key]
    return manifest.get('shoreline') or (next(iter(manifest.values())) if manifest else None)


def build_srcset(entry: dict, preset: str, fmt: str) -> str:
    variants = entry.get('presets', {}).get(preset, {}).get(fmt, [])
    parts = []
    for v in variants:
        parts.append(f"{static('images/lake/' + v['file'])} {v['width']}w")
    return ', '.join(parts)


def get_fallback_variant(entry: dict, preset: str) -> dict | None:
    preset_map = entry.get('presets', {}).get(preset, {})
    for fmt in ('webp', 'jpeg'):
        variants = preset_map.get(fmt, [])
        if variants:
            # Pick a balanced middle variant as default img src
            return variants[min(1, len(variants) - 1)]
    return None
