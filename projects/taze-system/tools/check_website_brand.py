from pathlib import Path
import json
import argparse
from playwright.sync_api import sync_playwright

args = argparse.ArgumentParser()
args.add_argument('--url', default='http://127.0.0.1:5179/tazesystem')
args.add_argument('--output', default='website-brand')
options = args.parse_args()
out = Path(__file__).resolve().parents[1] / 'previews' / options.output
out.mkdir(parents=True, exist_ok=True)
report = []
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe', headless=True)
    for width, height, label in [(1440, 1000, 'desktop'), (390, 844, 'mobile')]:
        page = browser.new_page(viewport={'width': width, 'height': height}, reduced_motion='reduce')
        page.goto(options.url, wait_until='domcontentloaded', timeout=120000)
        page.locator('.brand-symbol__core img').wait_for(timeout=120000)
        page.wait_for_function("[...document.querySelectorAll('img[src*=\"f01\"]')].every(i => i.complete && i.naturalWidth > 0)", timeout=60000)
        page.screenshot(path=str(out / f'{label}.png'))
        report.append(page.evaluate('''() => ({width: innerWidth, documentWidth: document.documentElement.scrollWidth, logos: [...document.querySelectorAll('img[src*="f01"]')].map(i => ({src: i.getAttribute('src'), loaded: i.complete && i.naturalWidth > 0, width: i.clientWidth})), favicon: document.querySelector('link[rel="icon"]').getAttribute('href')})'''))
        page.close()
    browser.close()
(out / 'browser-check.json').write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
print(json.dumps(report, ensure_ascii=False))
