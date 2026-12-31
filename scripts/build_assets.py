"""Build and minify Sunfish CSS and JS bundles with zero external Node build dependencies."""
from pathlib import Path
import gzip
import re

ROOT = Path(__file__).resolve().parent.parent

CSS_SOURCES = [
    ROOT / 'static/css/tokens.css',
    ROOT / 'static/css/electric.css',
    ROOT / 'static/css/motion.css',
]
JS_SOURCES = [
    ROOT / 'static/js/sunfish.js',
]
MOTION_SRC = ROOT / 'static/js/sunfish-motion.js'

CSS_OUT = ROOT / 'static/css/sunfish-bundle.min.css'
JS_OUT = ROOT / 'static/js/sunfish-bundle.min.js'
MOTION_OUT = ROOT / 'static/js/sunfish-motion.min.js'


def minify_css(raw: str) -> str:
    text = re.sub(r'/\*(?!\!)[\s\S]*?\*/', '', raw)
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'\s*([{}:;,>~])\s*', r'\1', text)
    text = re.sub(r';}', '}', text)
    return text.strip()


def minify_js(raw: str) -> str:
    text = re.sub(r'/\*[\s\S]*?\*/', '', raw)
    lines = [line.strip() for line in text.splitlines() if line.strip() and not line.strip().startswith('//')]
    return '\n'.join(lines) + '\n'


def report(path: Path):
    raw = path.read_bytes()
    gz = gzip.compress(raw, compresslevel=9)
    print(f'{path.name}: {len(raw)/1024:.1f} KB raw | {len(gz)/1024:.1f} KB gzipped')


def main():
    css = '\n'.join(p.read_text(encoding='utf-8') for p in CSS_SOURCES if p.exists())
    CSS_OUT.write_text(minify_css(css), encoding='utf-8')
    report(CSS_OUT)

    js = '\n'.join(p.read_text(encoding='utf-8') for p in JS_SOURCES if p.exists())
    JS_OUT.write_text(minify_js(js), encoding='utf-8')
    report(JS_OUT)

    if MOTION_SRC.exists():
        MOTION_OUT.write_text(minify_js(MOTION_SRC.read_text(encoding='utf-8')), encoding='utf-8')
        report(MOTION_OUT)


if __name__ == '__main__':
    main()
