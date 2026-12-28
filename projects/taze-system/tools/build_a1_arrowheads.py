"""Six arrowhead structures on the approved A1-01 three-arm circular scaffold."""
from pathlib import Path
import sys
from build_a1_refinements import CSS

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'concepts'/'a1-arrowheads'
PRE=ROOT/'previews'/'a1-arrowheads'
for folder in (OUT,PRE):folder.mkdir(parents=True,exist_ok=True)

OUTER='M135.25 24.25A104 104 0 0 1 226.91 160.14'
RETURN='C194 98 165 65 132.74 60.17Z'
STUDIES=[
    dict(code='F01',name='سرنیزه‌ای',note='نوک کشیده و باریک؛ با جهت حرکت تندتر و شانهٔ کم‌حجم.',head='C218 173 198 164 178 148L143.36 128C166 134 185 140 192 126'),
    dict(code='F02',name='مثلثیِ پهن',note='سرِ فلش واضح با دو شانه؛ نزدیک‌تر به پیکان متعارف.',head='C220 170 210 166 200 160L192 168L148 130L194 108L192 126'),
    dict(code='F03',name='قلابِ منحنی',note='نوک برگشته و خمیده؛ ادامهٔ طبیعیِ قوس هر بازو.',head='C218 176 191 163 174 143Q162 128 150 126Q178 126 190 116L194 108L192 126'),
    dict(code='F04',name='دوشاخه',note='پایان دوپر با یک شکاف داخلی؛ شکسته‌تر و متمایزتر.',head='C218 173 198 164 184 150L146 142L159 131L150 118L190 120L192 126'),
    dict(code='F05',name='پیکانِ نرم',note='سرِ مثلثی با گوشه‌های نرم؛ خوانا و کم‌تنش‌تر.',head='C219 171 202 167 186 155L154 136Q145 130 154 124L184 108Q193 103 192 114L192 126'),
    dict(code='F06',name='تاخورده',note='شانهٔ شکسته و گردن باریک‌تر؛ با تداعی نوارِ تاخورده.',head='C219 173 204 168 193 159L180 166L148 130L192 112L187 130C198 141 205 142 208 134',return_path='C208 98 174 63 132.74 60.17Z'),
]

def path(item,rev):
    head=item['head']
    if rev=='v2':
        if item['code']=='F01':head=head.replace('L143.36 128','L146.82 130')
        if item['code']=='F04':head=head.replace('L190 120','L190 118')
        if item['code']=='F05':head=head.replace('L154 136','L154 136.52').replace('L184 108','L184 106.68')
        if item['code']=='F06':head=head.replace('L180 166','L180 166.51').replace('L187 130','L187.18 130')
    return OUTER+head+item.get('return_path',RETURN)

def svg(item,rev,color='#211923'):
    parts=''.join(f'<path transform="rotate({a} 128 128)" d="{path(item,rev)}"/>' for a in (0,120,240))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256" role="img" aria-label="Taze System {item["code"]}"><title>Taze System / {item["code"]}: arrowhead study</title><g fill="{color}">{parts}</g></svg>'

def build(rev='v1'):
    cards=[]
    for item in STUDIES:
        slug=item['code'].lower()
        (OUT/f'{slug}-{rev}.svg').write_text(svg(item,rev),encoding='utf-8')
        sizes=''.join(f'<div><img src="../../concepts/a1-arrowheads/{slug}-{rev}.svg" width="{s}" height="{s}"><small>{s}px</small></div>' for s in (48,32,16))
        cards.append(f'<article><header><b>{item["code"]}</b><span>سرِ فلش / A1-01</span></header><div class="hero">{svg(item,rev)}</div><div class="tests"><div class="sizes">{sizes}</div><div class="tile">{svg(item,rev,"#ffffff")}</div></div><h2>{item["name"]}</h2><p class="note">{item["note"]}</p></article>')
    def page(cards):
        return '<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8"><title>تازه سیستم / شش سر فلش</title><style>'+CSS+'</style><main><div class="top"><div><h1>تازه سیستم / شش نوع فلش</h1><p>بر پایهٔ 01 منتخب؛ تغییر در نوک، شانه، شکاف و گردنِ پیکان</p></div><div class="reference"><img src="../../concepts/a1-refinements/a1-01-v2.svg"><span>مرجع منتخب شما<br>A1-01</span></div></div><div class="grid">'+''.join(cards)+'</div><div class="foot"><span>پوستهٔ مدور و آرایش سه‌بازویی ثابت است؛ فرم سرِ فلش‌ها تغییر کرده است.</span><b>TAZE SYSTEM / ARROWHEAD STUDIES</b></div></main></html>'
    for name,subset in [('six-arrowheads',cards),('top-row',cards[:3]),('bottom-row',cards[3:])]:
        (PRE/f'{name}.html').write_text(page(subset),encoding='utf-8')
    print('Built six arrowhead structures:',rev)

if __name__=='__main__':build(sys.argv[1] if len(sys.argv)>1 else 'v1')
