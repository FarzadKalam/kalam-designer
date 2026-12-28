"""Exact F01 paths, rendered with native SVG extrusion, bevel, gloss and soft light."""
from pathlib import Path
import xml.etree.ElementTree as ET
import sys

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'final'/'f01-glossy'
for folder in ('svg','png','preview','docs'):(OUT/folder).mkdir(parents=True,exist_ok=True)
NS='{http://www.w3.org/2000/svg}'
master=ROOT/'final'/'f01'/'svg'/'taze-system-symbol.svg'
root=ET.parse(master).getroot()
paths=''.join(f'<path transform="{p.attrib.get("transform","")}" d="{p.attrib["d"]}"/>' for p in root.iter(NS+'path'))

def defs(rev='v1'):
    return f'''<defs>
<g id="f01-shape">{paths}</g>
<clipPath id="f01-clip">{paths}</clipPath>
<linearGradient id="rose-face" x1="50" y1="20" x2="190" y2="235" gradientUnits="userSpaceOnUse"><stop stop-color="#FF6074"/><stop offset=".27" stop-color="#FF3C88"/><stop offset=".58" stop-color="#F82377"/><stop offset=".83" stop-color="#DC155F"/><stop offset="1" stop-color="#AD164F"/></linearGradient>
<linearGradient id="rose-side" x1="40" y1="20" x2="210" y2="240" gradientUnits="userSpaceOnUse"><stop stop-color="#C92A60"/><stop offset=".5" stop-color="#B41650"/><stop offset="1" stop-color="#73133C"/></linearGradient>
<linearGradient id="sheen" x1="70" y1="20" x2="135" y2="145" gradientUnits="userSpaceOnUse"><stop stop-color="#FFFFFF" stop-opacity=".66"/><stop offset=".55" stop-color="#FFFFFF" stop-opacity=".16"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>
<linearGradient id="tile-face" x1="220" y1="40" x2="800" y2="1000" gradientUnits="userSpaceOnUse"><stop stop-color="#FFFFFF"/><stop offset=".58" stop-color="#FEFDFF"/><stop offset="1" stop-color="#EDF0F7"/></linearGradient>
<linearGradient id="tile-edge" x1="0" y1="0" x2="0" y2="1024" gradientUnits="userSpaceOnUse"><stop stop-color="#FFFFFF"/><stop offset=".5" stop-color="#F0EEF4"/><stop offset="1" stop-color="#C7CEDC"/></linearGradient>
<radialGradient id="glint"><stop stop-color="#FFFFFF" stop-opacity=".95"/><stop offset=".15" stop-color="#FFF7FB" stop-opacity=".72"/><stop offset=".45" stop-color="#FFB8D6" stop-opacity=".25"/><stop offset="1" stop-color="#FFB8D6" stop-opacity="0"/></radialGradient>
<filter id="mark-shadow" x="-35%" y="-35%" width="170%" height="185%"><feGaussianBlur stdDeviation="5"/></filter>
<filter id="bevel" x="-15%" y="-15%" width="130%" height="140%" color-interpolation-filters="sRGB"><feGaussianBlur in="SourceAlpha" stdDeviation="1.55" result="height"/><feSpecularLighting in="height" surfaceScale="4" specularConstant=".7" specularExponent="25" lighting-color="#FFFFFF" result="specular"><fePointLight x="-100" y="-170" z="340"/></feSpecularLighting><feComposite in="specular" in2="SourceAlpha" operator="in" result="specular-clipped"/><feBlend in="SourceGraphic" in2="specular-clipped" mode="screen" result="lit"/><feOffset in="SourceAlpha" dx="0" dy=".8" result="shift"/><feComposite in="SourceAlpha" in2="shift" operator="out" result="rim"/><feFlood flood-color="#FFFFFF" flood-opacity=".4"/><feComposite in2="rim" operator="in" result="edge-light"/><feMerge><feMergeNode in="lit"/><feMergeNode in="edge-light"/></feMerge></filter>
<filter id="tile-shadow" x="-20%" y="-20%" width="140%" height="145%"><feDropShadow dx="0" dy="19" stdDeviation="12" flood-color="#7E6989" flood-opacity=".18"/></filter>
<linearGradient id="fold-shade" x1="159" y1="143" x2="202" y2="83" gradientUnits="userSpaceOnUse"><stop stop-color="#6E093E" stop-opacity=".56"/><stop offset=".38" stop-color="#8B0A48" stop-opacity=".42"/><stop offset="1" stop-color="#AC174F" stop-opacity="0"/></linearGradient>
<filter id="fold-softness" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation=".65"/></filter>
</defs>'''

def mark(rev='v1', sparkle=True):
    layer='''<use href="#f01-shape" fill="#8E1646" opacity=".19" transform="translate(0 10)" filter="url(#mark-shadow)"/>
<use href="#f01-shape" fill="url(#rose-side)" transform="translate(0 5.5)"/>
<use href="#f01-shape" fill="url(#rose-side)" transform="translate(0 3)"/>'''
    surface='<rect x="0" y="0" width="256" height="256" fill="url(#rose-face)"/>'
    if rev=='v3':
        for angle in (0,120,240):
            surface+=f'''<g transform="rotate({angle} 128 128)"><path d="M147 130C167 140 188 146 196 130C207 108 192 82 165 69C196 75 219 105 213 132C207 158 179 155 147 130Z" fill="url(#fold-shade)" filter="url(#fold-softness)"/><path d="M151 132C169 140 188 144 196 130" fill="none" stroke="#FF94BC" stroke-width=".65" opacity=".45"/></g>'''
    surface+='<path d="M-10 85C73 13 153 14 258 48L258 76C169 36 85 45-10 127Z" fill="url(#sheen)"/>'
    layer+='<g filter="url(#bevel)"><g clip-path="url(#f01-clip)">'+surface+'</g></g>'
    if sparkle and rev=='v3':
        layer+='''<circle cx="128" cy="128" r="34" fill="url(#glint)"/><path d="M128 114Q127 127 113 128Q127 129 128 142Q129 129 143 128Q129 127 128 114Z" fill="#FFFFFF" opacity=".9"/><path d="M104 128H152" fill="none" stroke="#FFFFFF" stroke-width=".55" opacity=".55"/>'''
    elif sparkle:
        layer+='''<circle cx="185" cy="67" r="20" fill="url(#glint)"/><path d="M185 58Q184 66 176 67Q184 68 185 76Q186 68 194 67Q186 66 185 58Z" fill="#FFFFFF" opacity=".85"/>'''
    return layer

def svg(content,vb,title,rev):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" role="img" aria-label="{title}"><title>{title}</title>{defs(rev)}{content}</svg>'

def build(rev='v1'):
    symbol=svg(mark(rev),'0 0 256 272','Taze System F01 / glossy raised symbol',rev)
    (OUT/'svg'/'taze-system-f01-raised.svg').write_text(symbol,encoding='utf-8')
    tile='''<rect x="32" y="24" width="960" height="960" rx="222" fill="url(#tile-edge)" filter="url(#tile-shadow)"/><rect x="35" y="25" width="954" height="951" rx="219" fill="url(#tile-face)"/><path d="M259 28H765C883 28 984 128 984 246" fill="none" stroke="#FFFFFF" stroke-width="3" opacity=".9"/>'''
    icon=svg(tile+'<g transform="translate(81.92 64) scale(3.36)">'+mark(rev)+'</g>','0 0 1024 1024','Taze System F01 / glossy app icon',rev)
    (OUT/'svg'/'taze-system-app-icon-rounded.svg').write_text(icon,encoding='utf-8')
    platform=svg('<rect width="1024" height="1024" fill="url(#tile-face)"/><g transform="translate(81.92 64) scale(3.36)">'+mark(rev)+'</g>','0 0 1024 1024','Taze System F01 / full-bleed app icon',rev)
    (OUT/'svg'/'taze-system-app-icon-square.svg').write_text(platform,encoding='utf-8')
    # Preserve the already delivered outlined wordmark, with a restrained graphite bevel.
    wordroot=ET.parse(ROOT/'final'/'f01'/'svg'/'taze-system-wordmark.svg').getroot()
    wordpath=next(wordroot.iter(NS+'path'))
    d=wordpath.attrib['d'];transform=wordpath.attrib['transform']
    worddefs=f'''<defs><g id="word-shape"><path transform="{transform}" d="{d}"/></g><clipPath id="word-clip"><path transform="{transform}" d="{d}"/></clipPath><linearGradient id="graphite" x1="0" y1="20" x2="0" y2="110" gradientUnits="userSpaceOnUse"><stop stop-color="#605368"/><stop offset=".42" stop-color="#33243F"/><stop offset="1" stop-color="#1A1024"/></linearGradient><filter id="type-shadow" x="-10%" y="-30%" width="120%" height="180%"><feGaussianBlur stdDeviation="2.2"/></filter></defs>'''
    wordlayer='''<use href="#word-shape" fill="#35213F" opacity=".2" transform="translate(0 5)" filter="url(#type-shadow)"/><use href="#word-shape" fill="#160B20" transform="translate(0 2.2)"/><g filter="url(#bevel)"><rect width="753" height="128" fill="url(#graphite)" clip-path="url(#word-clip)"/></g>'''
    lockup=svg(worddefs+'<g transform="translate(0 0)">'+mark(rev)+'</g><g transform="translate(285 66)">'+wordlayer+'</g>','0 0 1057 288','Taze System F01 / glossy logo with raised lettering',rev)
    (OUT/'svg'/'taze-system-horizontal-raised.svg').write_text(lockup,encoding='utf-8')
    preview='''<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8"><title>تازه سیستم / آیکون برجسته</title><style>*{box-sizing:border-box}body{margin:0;background:#f4f1f5;color:#2b1d31;font-family:Tahoma,Arial,sans-serif}main{width:1600px;padding:42px 52px}header{display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #dfd5df;padding-bottom:22px}h1{font-size:28px;margin:0}header span{font:11px Arial;letter-spacing:3px;color:#8e1646}.hero{display:flex;align-items:center;justify-content:center;height:600px}.hero img{width:580px;height:580px}.strip{display:flex;gap:28px;align-items:center;justify-content:center;margin-top:6px}.strip img{object-fit:contain}.card{background:white;border:1px solid #e6dce4;border-radius:18px;padding:20px;display:flex;align-items:center;justify-content:center}.lockup{height:160px;margin-top:24px}.lockup img{width:920px;height:150px}.footer{font-size:12px;color:#967e91;line-height:2;margin-top:22px}</style><main><header><h1>تازه سیستم / پرداخت براق و برجسته</h1><span dir="ltr">F01 / GLOSS & DEPTH</span></header><div class="hero"><img src="../svg/taze-system-app-icon-rounded.svg"></div><div class="strip"><div class="card"><img src="../svg/taze-system-app-icon-rounded.svg" width="96" height="96"></div><div class="card"><img src="../svg/taze-system-app-icon-rounded.svg" width="64" height="64"></div><div class="card"><img src="../svg/taze-system-app-icon-rounded.svg" width="48" height="48"></div><div class="card"><img src="../svg/taze-system-f01-raised.svg" width="125" height="125"></div></div><div class="card lockup"><img src="../svg/taze-system-horizontal-raised.svg"></div><div class="footer">فرم اصلی F01 حفظ شده؛ حجم، هایلایت، سایه و درخشش فقط پرداخت سطح‌اند. نسخهٔ مربع کامل برای آیکون‌های پلتفرمی نیز آماده می‌شود.</div></main></html>'''
    (OUT/'preview'/'glossy-overview.html').write_text(preview,encoding='utf-8')
    print('Built glossy F01, app tiles and raised English lockup:',rev)

if __name__=='__main__':build(sys.argv[1] if len(sys.argv)>1 else 'v3')
