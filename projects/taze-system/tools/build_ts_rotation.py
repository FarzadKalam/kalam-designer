"""Three TS-based directions replacing the repeated three-arm construction."""
from pathlib import Path
import sys
from build_a1_refinements import CSS

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'concepts'/'ts-rotation'
PRE=ROOT/'previews'/'ts-rotation'
for folder in (OUT,PRE):folder.mkdir(parents=True,exist_ok=True)

WING='M28 116C34 55 91 19 148 29C186 35 215 60 226 94C198 70 175 66 151 74C119 85 113 115 88 128C69 139 47 136 28 116Z'
DESIGNS=[
    dict(code='TS01',name='مونگرامِ در گردش',note='قوس بالایی، سرِ T است؛ S با یک حرکت پیوسته به پایین می‌پیچد.',body='''<path d="M32 83C53 46 89 24 128 24C169 24 207 47 228 83H132V157H96V83Z"/><path d="M221 106L202 136C181 122 165 118 151 124C135 131 147 141 172 153C207 169 218 190 201 212C181 239 121 242 77 219L91 188C126 206 158 209 169 197C181 184 154 177 132 165C103 149 92 128 107 108C129 80 180 79 221 106Z"/>'''),
    dict(code='TS02',name='T در جریان',note='T در بخش بالایی شکل می‌گیرد؛ دو حرکت نابرابر، فضای مرکزی را می‌سازند.',body=f'''<path d="{WING}"/><path d="M108 70H140V128Q140 151 116 172L100 148Q108 140 108 126Z"/><path transform="rotate(180 128 128)" d="{WING}"/>'''),
    dict(code='TS03',name='T پنهان، S باز',note='برشِ T در بازوی بالا؛ فضای خالی بین دو بازو، S را تداعی می‌کند.',body=f'''<path fill-rule="evenodd" d="{WING} M88 48H148V64H124V90H108V64H88Z"/><path transform="rotate(180 128 128)" d="{WING}"/>'''),
]

def body(item,rev):
    result=item['body']
    if rev=='v2' and item['code']=='TS01':result=result.replace('L202 136','L203.68 136')
    return result

def svg(item,rev,color='#211923'):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256" role="img" aria-label="Taze System {item["code"]}"><title>Taze System {item["code"]}: distinctive TS rotation study</title><g fill="{color}">{body(item,rev)}</g></svg>'

def build(rev='v1'):
    cards=[]
    for item in DESIGNS:
        slug=item['code'].lower()
        (OUT/f'{slug}-{rev}.svg').write_text(svg(item,rev),encoding='utf-8')
        sizes=''.join(f'<div><img src="../../concepts/ts-rotation/{slug}-{rev}.svg" width="{s}" height="{s}"><small>{s}px</small></div>' for s in (48,32,16))
        cards.append(f'<article><header><b>{item["code"]}</b><span>چرخش + حروف TS</span></header><div class="hero">{svg(item,rev)}</div><div class="tests"><div class="sizes">{sizes}</div><div class="tile">{svg(item,rev,"#ffffff")}</div></div><h2>{item["name"]}</h2><p class="note">{item["note"]}</p></article>')
    css=CSS+'.hero{height:300px}.hero svg{width:284px;height:284px}article{min-height:570px}.note{font-size:13px;line-height:2;min-height:65px}'
    html='<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8"><title>تازه سیستم / چرخش با TS</title><style>'+css+'</style><main><div class="top"><div><h1>تازه سیستم / چرخش با امضای TS</h1><p>سه مسیر برای حفظ حرکت و جایگزین کردن تکرار سه‌بازویی با ساختار حرفی</p></div><div class="reference"><img src="../../concepts/a1-arrowheads/f01-v2.svg"><span>مرجع حرکت<br>F01</span></div></div><div class="grid">'+''.join(cards)+'</div><div class="foot"><span>طرح‌های اولیه برای مقایسهٔ ساختار؛ خوانایی حروف و تمایز نهایی پس از انتخاب پالایش می‌شود.</span><b>TAZE SYSTEM / TS ROTATION</b></div></main></html>'
    (PRE/'three-directions.html').write_text(html,encoding='utf-8')
    print('Built three TS rotation directions:',rev)

if __name__=='__main__':build(sys.argv[1] if len(sys.argv)>1 else 'v1')
