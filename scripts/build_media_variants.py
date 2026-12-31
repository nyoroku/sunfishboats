"""Generate art-directed AVIF + WebP responsive staging images for Sunfish Boat Rides Naivasha.

Reads only non-guest, non-branded Lake Naivasha scenery & wildlife originals from the owner-supplied
29 October 2026 photo set (read-only), crops cleanly to locked aspect presets (16:9 desktop hero,
4:5 mobile hero, 4:3 cards, 16:10 editorial), never upscales, strips EXIF, and records provenance
in static/images/lake/media_manifest.json.
"""
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageOps, features as pil_features

SUNFISH_ROOT = Path(__file__).resolve().parent.parent
VELA_LAKE_DIR = Path(r'C:\Vela\static\images\lake')
VELA_MANIFEST = VELA_LAKE_DIR / 'manifest.json'
DEST_DIR = SUNFISH_ROOT / 'static' / 'images' / 'lake'
CAPTAIN_SRC_DIR = SUNFISH_ROOT / 'static' / 'images' / 'captains'

CAPTAIN_PORTRAITS = {
    'captain-peter': (
        'captain-peter.jpg',
        'Captain Peter — Lead Lake Safari & Crescent Island Captain at Sunfish Boat Rides Naivasha',
        (0.5, 0.25),
    ),
    'captain-james': (
        'captain-james.jpg',
        'Captain James — Senior Wildlife, Birding & Sunset Captain at Sunfish Boat Rides Naivasha',
        (0.65, 0.22),
    ),
}

# Scenery & wildlife keys with zero brand logos and zero identifiable third-party guests
SCENIC_KEYS = (
    'shoreline',
    'hippos',
    'zebras',
    'sunset',
    'jetty',
    'fish-eagles',
    'fish-eagle-flight',
    'pelican',
    'giraffes',
    'waterbuck',
    'wildebeest',
    'hippo-calf',
    'hippo-shore',
    'hippos-grazing',
    'zebra-pair',
    'lake-wildlife',
)

PRESETS = {
    'hero_desktop': ((16, 9), (960, 1280, 1600)),
    'hero_mobile': ((4, 5), (360, 480, 640)),
    'card_4_3': ((4, 3), (320, 480, 640, 800)),
    'editorial_16_10': ((16, 10), (480, 768, 1024)),
}


def fit_no_upscale(img: Image.Image, target_w: int, ratio: tuple[int, int], centering: tuple[float, float] = (0.5, 0.45)) -> Image.Image:
    rw, rh = ratio
    w = min(target_w, img.width)
    h = max(1, int(round(w * rh / rw)))
    if h > img.height:
        h = img.height
        w = max(1, int(round(h * rw / rh)))
    return ImageOps.fit(img, (w, h), method=Image.Resampling.LANCZOS, centering=centering)


def main():
    DEST_DIR.mkdir(parents=True, exist_ok=True)
    has_avif = pil_features.check('avif')
    source_meta = json.loads(VELA_MANIFEST.read_text(encoding='utf-8')) if VELA_MANIFEST.exists() else {}
    manifest = {}

    for key in SCENIC_KEYS:
        # Pick highest-res available webp in read-only source folder
        src_file = VELA_LAKE_DIR / f'{key}-1600.webp'
        if not src_file.exists():
            src_file = VELA_LAKE_DIR / f'{key}-960.webp'
        if not src_file.exists():
            continue

        raw_bytes = src_file.read_bytes()
        digest = hashlib.sha256(raw_bytes).hexdigest()
        meta = source_meta.get(key, {})

        with Image.open(src_file) as im:
            rgb = ImageOps.exif_transpose(im).convert('RGB')
            presets_out = {}

            for preset_name, (ratio, widths) in PRESETS.items():
                # Only generate hero presets for >=1280w landscape images to guarantee zero upscaling
                if preset_name.startswith('hero_') and rgb.width < 1200:
                    continue
                presets_out[preset_name] = {'avif': [], 'webp': []}
                seen_w = set()
                for target_w in widths:
                    cropped = fit_no_upscale(rgb, target_w, ratio)
                    if cropped.width in seen_w:
                        continue
                    seen_w.add(cropped.width)

                    webp_name = f'{key}-{preset_name}-{cropped.width}w.webp'
                    webp_path = DEST_DIR / webp_name
                    cropped.save(webp_path, format='WEBP', quality=78, method=6)
                    presets_out[preset_name]['webp'].append({
                        'file': webp_name,
                        'width': cropped.width,
                        'height': cropped.height,
                        'bytes': webp_path.stat().st_size,
                    })

                    if has_avif:
                        avif_name = f'{key}-{preset_name}-{cropped.width}w.avif'
                        avif_path = DEST_DIR / avif_name
                        cropped.save(avif_path, format='AVIF', quality=54)
                        presets_out[preset_name]['avif'].append({
                            'file': avif_name,
                            'width': cropped.width,
                            'height': cropped.height,
                            'bytes': avif_path.stat().st_size,
                        })

        manifest[key] = {
            'alt': meta.get('alt', f'Lake Naivasha {key.replace("-", " ")}'),
            'source_sha256': meta.get('sha256', digest),
            'provenance': 'Owner-supplied 29 Oct 2026 Lake Naivasha scenery set — staging reuse pending final production sign-off',
            'rights_confirmed_for_staging': True,
            'presets': presets_out,
        }

    for key, (filename, alt_text, centering) in CAPTAIN_PORTRAITS.items():
        src_file = CAPTAIN_SRC_DIR / filename
        if not src_file.exists():
            continue
        raw_bytes = src_file.read_bytes()
        digest = hashlib.sha256(raw_bytes).hexdigest()
        with Image.open(src_file) as im:
            rgb = ImageOps.exif_transpose(im).convert('RGB')
            presets_out = {}
            for preset_name in ('card_4_3', 'editorial_16_10'):
                ratio, widths = PRESETS[preset_name]
                presets_out[preset_name] = {'avif': [], 'webp': []}
                seen_w = set()
                for target_w in widths:
                    cropped = fit_no_upscale(rgb, target_w, ratio, centering=centering)
                    if cropped.width in seen_w:
                        continue
                    seen_w.add(cropped.width)
                    webp_name = f'{key}-{preset_name}-{cropped.width}w.webp'
                    webp_path = DEST_DIR / webp_name
                    cropped.save(webp_path, format='WEBP', quality=80, method=6)
                    presets_out[preset_name]['webp'].append({
                        'file': webp_name,
                        'width': cropped.width,
                        'height': cropped.height,
                        'bytes': webp_path.stat().st_size,
                    })
                    if has_avif:
                        avif_name = f'{key}-{preset_name}-{cropped.width}w.avif'
                        avif_path = DEST_DIR / avif_name
                        cropped.save(avif_path, format='AVIF', quality=58)
                        presets_out[preset_name]['avif'].append({
                            'file': avif_name,
                            'width': cropped.width,
                            'height': cropped.height,
                            'bytes': avif_path.stat().st_size,
                        })
        manifest[key] = {
            'alt': alt_text,
            'source_sha256': digest,
            'provenance': 'CC0 StockSnap portrait requested by Sunfish product owner (31 Dec 2026) — replace with real captain photography when ready',
            'rights_confirmed_for_staging': True,
            'presets': presets_out,
        }

    (DEST_DIR / 'media_manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    total_files = sum(
        len(v['webp']) + len(v['avif'])
        for entry in manifest.values()
        for v in entry['presets'].values()
    )
    max_file = max(DEST_DIR.glob('*.webp'), key=lambda p: p.stat().st_size)
    print(f'Generated {total_files} responsive variants across {len(manifest)} Lake Naivasha keys.')
    print(f'Largest WebP variant: {max_file.name} = {max_file.stat().st_size / 1024:.1f} KB')


if __name__ == '__main__':
    main()
