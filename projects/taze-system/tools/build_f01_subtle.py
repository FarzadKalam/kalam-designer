"""Keep the selected F01 silhouette; test three small structural signatures."""
from pathlib import Path
import subprocess
import json
import sys
from build_a1_refinements import CSS

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'concepts'/'f01-subtle'
PRE=ROOT/'previews'/'f01-subtle'
for folder in (OUT,PRE):folder.mkdir(parents=True,exist_ok=True)
BASE='M135.25 24.25A104 104 0 0 1 226.91 160.14C218 173 198 164 178 148L146.82 130C166 134 185 140 192 126C194 98 165 65 132.74 60.17Z'

def build(rev='v1'):
    standard=[dict(path=BASE,angle=a) for a in (0,120,240)]
    cut='M128 43H169V53H150V69H140V53H128Z'
    if rev=='v2':cut='M128 44H167V54H150V68H140V54H128Z'
    specifications=[
        dict(code='R01',name='برشِ بازو',note='یک برشِ باز در ابتدای بازوی بالا؛ اشاره به T بدون افزودن حرف مستقل.',parts=[dict(path=BASE,angle=0,cut=cut),*standard[1:]]),
        dict(code='R02',name='شکافِ روان',note='یک نوک کشیده‌تر و بازگشتِ متفاوت؛ شکاف مرکزی از تقارن خارج می‌شود.',parts=[dict(path=BASE.replace('L146.82 130C166 134 185 140 192 126','L136.43 124C158 136 178 145 188 132').replace('C194 98','C208 107'),angle=0),*standard[1:]]),
        dict(code='R03',name='پیوندِ مرکزی',note='پیوند دو بازو در مرکز؛ سه قوس بیرونی و جهت حرکت F01 حفظ شده‌اند.',parts=[*standard,dict(path='M171 142C154 135 136 133 111 144L121 155C138 146 152 148 163 154Z',angle=0)]),
    ]
    cards=[]
    for item in specifications:
        slug=item['code'].lower()
        output=OUT/f'{slug}-{rev}.svg'
        spec=OUT/f'{slug}-{rev}.json'
        spec.write_text(json.dumps(dict(code=item['code'],parts=item['parts'],output=str(output)),indent=2),encoding='utf-8')
        subprocess.run(['powershell','-NoProfile','-File',str(Path(__file__).with_name('combine_geometry.ps1')),'-SpecPath',str(spec)],check=True)
        art=output.read_text(encoding='utf-8')
        sizes=''.join(f'<div><img src="../../concepts/f01-subtle/{slug}-{rev}.svg" width="{s}" height="{s}"><small>{s}px</small></div>' for s in (48,32,16))
        reverse=art.replace('#211923','#ffffff')
        cards.append(f'<article><header><b>{item["code"]}</b><span>تغییر محدود در F01</span></header><div class="hero">{art}</div><div class="tests"><div class="sizes">{sizes}</div><div class="tile">{reverse}</div></div><h2>{item["name"]}</h2><p class="note">{item["note"]}</p></article>')
    css=CSS+'.hero{height:280px}.hero svg{width:264px;height:264px}.note{font-size:13px;line-height:2;min-height:62px}'
    html='<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8"><title>تازه سیستم / اصلاح محدود F01</title><style>'+css+'</style><main><div class="top"><div><h1>همان F01 / سه اصلاح محدود</h1><p>حفظ ظاهر منتخب؛ تغییر در برش، شکاف و اتصال داخلی</p></div><div class="reference"><img src="../../concepts/a1-arrowheads/f01-v2.svg"><span>اصلِ منتخب شما<br>F01</span></div></div><div class="grid">'+''.join(cards)+'</div><div class="foot"><span>هدف این دور حفظ فرم است؛ اشارهٔ حروف فرعی است. تمایز با نشان‌های موجود هنوز نیاز به بررسی دارد.</span><b>TAZE SYSTEM / F01 REFINEMENT</b></div></main></html>'
    (PRE/'three-refinements.html').write_text(html,encoding='utf-8')

if __name__=='__main__':build(sys.argv[1] if len(sys.argv)>1 else 'v1')
