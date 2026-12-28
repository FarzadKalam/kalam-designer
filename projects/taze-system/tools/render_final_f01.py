"""Render approved delivery assets, verify them, then create a portable ZIP."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import subprocess
import sys
import json
import xml.etree.ElementTree as ET
import zipfile
import hashlib
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
FINAL=ROOT/'final'/'f01'
SKILL=Path('C:/Users/Elmira Dabagh/.codex/skills/logo-design/scripts')

jobs=[]
for name in ('taze-system-symbol','taze-system-symbol-black','taze-system-symbol-white','taze-system-symbol-ink','taze-system-symbol-burgundy'):
    jobs.append((name,1024,1024))
for size in (512,2048):jobs.append(('taze-system-symbol',size,size))
for variant in ('color','black','white'):
    name='taze-system-horizontal-'+variant
    vb=[float(x) for x in ET.parse(FINAL/'svg'/f'{name}.svg').getroot().attrib['viewBox'].split()]
    jobs.append((name,1600,round(1600*vb[3]/vb[2])))
    jobs.append(('taze-system-stacked-'+variant,1200,720))
jobs.append(('taze-system-wordmark',1600,round(1600*128/float(ET.parse(FINAL/'svg'/'taze-system-wordmark.svg').getroot().attrib['viewBox'].split()[2]))))

def run(job):
    name,w,h=job
    dest=FINAL/'png'/f'{name}-{w}.png'
    result=subprocess.run([sys.executable,str(SKILL/'render_png.py'),str(FINAL/'svg'/f'{name}.svg'),'-o',str(dest),'--width',str(w),'--height',str(h)],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=90)
    if result.returncode:raise RuntimeError(f'{name}: {result.stderr} {result.stdout}')
    with Image.open(dest) as im:
        assert im.size==(w,h),(dest,im.size)
        assert im.mode=='RGBA', (dest,im.mode)
        assert im.getpixel((0,0))[3]==0, f'Expected transparent corner: {dest}'
    return dest.name

with ThreadPoolExecutor(max_workers=3) as pool:
    for f in as_completed([pool.submit(run,job) for job in jobs]):print('verified',f.result(),flush=True)

# Exact selected geometry, not an approximation or a reconstructed outline.
ns='{http://www.w3.org/2000/svg}'
source=ET.parse(ROOT/'concepts'/'a1-arrowheads'/'f01-v2.svg').getroot()
approved=[(p.attrib['d'],p.attrib.get('transform','')) for p in source.iter(ns+'path')]
for f in (FINAL/'svg').glob('taze-system-symbol*.svg'):
    actual=[(p.attrib['d'],p.attrib.get('transform','')) for p in ET.parse(f).getroot().iter(ns+'path')]
    assert actual==approved, f'Geometry changed: {f}'
for f in (FINAL/'svg').glob('*.svg'):
    root=ET.parse(f).getroot()
    assert not any(root.iter(ns+'text')), f'Live text: {f}'
    assert not any(root.iter(ns+'image')), f'Raster: {f}'

manifest=json.loads((FINAL/'web'/'site.webmanifest').read_text(encoding='utf-8'))
for icon in manifest['icons']:
    icon_path=FINAL/'web'/icon['src'].lstrip('/')
    assert icon_path.exists(), icon_path
    with Image.open(icon_path) as im:assert f'{im.width}x{im.height}'==icon['sizes']
with Image.open(FINAL/'web'/'favicon.ico') as ico:assert {16,32,48}.issubset({s[0] for s in ico.info['sizes']})

report={'symbol_geometry_exactly_matches_approved':True,'svg_masters_have_no_live_text_or_rasters':True,'transparent_pngs_checked':len(jobs),'web_manifest_assets_checked':True,'favicon_ico_sizes_checked':[16,32,48],'png_files':[f.name for f in sorted((FINAL/'png').glob('*.png'))]}
(FINAL/'docs'/'validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('Geometry, SVG, transparency, web manifest and ICO checks passed.',flush=True)
