"""Export and validate platform-ready glossy F01 rasters without altering paths."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import xml.etree.ElementTree as ET
import subprocess
import sys
import json
import zipfile
from PIL import Image,ImageCms

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'final'/'f01-glossy'
RENDER=Path('C:/Users/Elmira Dabagh/.codex/skills/logo-design/scripts/render_png.py')
SRGB=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
jobs=[]
for size in (256,512,1024,2048):jobs.append(('taze-system-app-icon-rounded',size,size,False))
for size in (48,64,128,180,192,256,512,1024):jobs.append(('taze-system-app-icon-square',size,size,True))
for size in (1024,2048):jobs.append(('taze-system-f01-raised',size,round(size*272/256),False))
for size in (1600,2400):jobs.append(('taze-system-horizontal-raised',size,round(size*288/1057),False))

def render(job):
    name,w,h,opaque=job
    target=BASE/'png'/f'{name}-{w}.png'
    result=subprocess.run([sys.executable,str(RENDER),str(BASE/'svg'/f'{name}.svg'),'-o',str(target),'--width',str(w),'--height',str(h)],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=90)
    if result.returncode:raise RuntimeError(result.stdout+result.stderr)
    with Image.open(target) as im:
        assert im.size==(w,h)
        if opaque:
            if 'A' in im.getbands():assert im.getchannel('A').getextrema()==(255,255),target
            output=im.convert('RGB')
        else:
            assert im.mode=='RGBA' and im.getpixel((0,0))[3]==0,target
            output=im.copy()
    output.save(target,icc_profile=SRGB,optimize=True)
    return target.name

with ThreadPoolExecutor(max_workers=3) as pool:
    for f in as_completed([pool.submit(render,job) for job in jobs]):print('verified',f.result(),flush=True)

ns='{http://www.w3.org/2000/svg}'
approved=ET.parse(ROOT/'final'/'f01'/'svg'/'taze-system-symbol.svg').getroot()
original=[(p.attrib['d'],p.attrib.get('transform','')) for p in approved.iter(ns+'path')]
for path in (BASE/'svg').glob('*.svg'):
    root=ET.parse(path).getroot()
    shape=next(g for g in root.iter(ns+'g') if g.attrib.get('id')=='f01-shape')
    actual=[(p.attrib['d'],p.attrib.get('transform','')) for p in shape.iter(ns+'path')]
    assert actual==original,path
    assert not any(root.iter(ns+'text')),path
    assert not any(root.iter(ns+'image')),path

(BASE/'docs'/'validation.json').write_text(json.dumps({'approved_F01_front_face_geometry_preserved':True,'raster_exports_verified':len(jobs),'square_icons_opaque_RGB_sRGB':True,'rounded_and_logo_exports_transparent_RGBA_sRGB':True,'no_live_fonts_or_embedded_rasters_in_svg':True,'rendering':'Native SVG gradients, lighting, bevel and shadows; Chrome raster export'},indent=2),encoding='utf-8')
archive=ROOT/'final'/'taze-system-f01-glossy.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for f in sorted(BASE.rglob('*')):
        if f.is_file() and not f.name.endswith('-v1.png') and '-corner-light' not in f.name:
            z.write(f,Path('taze-system-f01-glossy')/f.relative_to(BASE))
with zipfile.ZipFile(archive) as z:assert z.testzip() is None
print('Complete:',archive,flush=True)
