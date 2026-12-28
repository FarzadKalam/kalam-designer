from pathlib import Path
from urllib.request import urlopen, Request
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json

version = json.loads(Path('D:/Kalamapp/package.json').read_text(encoding='utf-8'))['version']
out = Path(__file__).resolve().parents[1] / 'research' / f'brand-release-{version}'
out.mkdir(parents=True, exist_ok=True)
dist = Path('D:/Kalamapp/dist')
assets = ['brand/taze-system-logo-f01.webp', 'brand/taze-system-hero-f01.webp', 'tazesystem_logo.png', 'logo.png', 'pwa-192.png', 'favicon.png', 'favicon.ico', 'favicon.svg', 'apple-touch-icon.png', 'pwa-192x192.png', 'pwa-512x512.png', 'maskable-512x512.png', 'manifest.webmanifest']
jobs = [('https://tazesystem.ir/' + asset, asset, True) for asset in assets]
jobs += [(f'https://{host}/{asset}', asset, False) for host in ['tazesystem.ir', 'kalam.tazesystem.ir'] for asset in ['index.html', 'sw.js', 'version.json']]

def check(job):
    url, local, is_asset = job
    with urlopen(Request(url, headers={'Cache-Control': 'no-cache'}), timeout=45) as response:
        data = response.read()
        result = {'url': url, 'status': response.status, 'cache_control': response.headers.get('Cache-Control'), 'bytes': len(data)}
    assert result['status'] == 200, url
    if is_asset:
        result['sha256'] = hashlib.sha256(data).hexdigest()
        assert data == (dist / local).read_bytes(), url
    else:
        for directive in ['no-cache', 'no-store', 'must-revalidate']:
            assert directive in str(result['cache_control']), (url, result)
        if local == 'sw.js':
            assert f"const CACHE_VERSION = 'v{version}';".encode() in data
            assert b'__TAZESYSTEM_CACHE_VERSION__' not in data
        if local == 'version.json':
            assert json.loads(data)['version'] == version
    return result

with ThreadPoolExecutor(max_workers=6) as pool:
    results = list(pool.map(check, jobs))
(out / 'live-validation.json').write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
print(f'Verified {len(results)} live URLs: 13 exact asset hashes and 6 release/cache-header checks.')
