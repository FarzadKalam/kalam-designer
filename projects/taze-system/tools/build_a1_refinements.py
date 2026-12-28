"""Six controlled refinements of the client's selected three-arm A1 symbol."""
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'concepts'/'a1-refinements'
PRE=ROOT/'previews'/'a1-refinements'
for folder in (OUT,PRE): folder.mkdir(parents=True,exist_ok=True)

STUDIES=[
    dict(code='A1-01',name='متعادل',note='نزدیک به A1 منتخب؛ با خم نرم‌تر در بازگشت هر بازو.',path='M135.25 24.25A104 104 0 0 1 226.91 160.14C218 173 198 164 176 146L148.29 130C166 141 190 144 192 126C194 98 165 65 132.74 60.17Z'),
    dict(code='A1-02',name='سبک و باز',note='بازوهای باریک‌تر و فضای خالی بیشتر؛ سبک‌تر و روان‌تر.',path='M135.25 24.25A104 104 0 0 1 228.46 154.92C218 169 194 159 175 145L157.68 135C177 141 202 142 204 126C206 90 174 56 133.44 50.19Z'),
    dict(code='A1-03',name='فشرده',note='بازوهای پهن‌تر و مرکز جمع‌تر؛ برای حضور بصری قوی‌تر.',path='M135.25 24.25A104 104 0 0 1 226.91 160.14C215 180 184 168 164 146L138.02 131C151 135 178 136 180 121C182 99 160 75 131.91 72.14Z'),
    dict(code='A1-04',name='پایانهٔ نرم',note='پایانه‌ها و نوک‌های گردتر؛ با حس آرام‌تر و انسانی‌تر.',path='M143 25.09A104 104 0 0 1 226.91 160.14C218 175 200 166 179 149L158 134Q148 126 153 123Q157 120 164 125C180 137 191 139 194 126C196 98 174 64 138 63Q131 63 131 56L132 36Q132 25 143 25.09Z'),
    dict(code='A1-05',name='برش هندسی',note='قوس بیرونی نرم، با یک تاخوردگی زاویه‌دار در سمت داخل.',path='M135.25 24.25A104 104 0 0 1 226.91 160.14C219 173 203 170 188 157L157 126H184Q193 126 193 117C189 87 160 65 132.74 60.17Z'),
    dict(code='A1-06',name='هستهٔ پیوسته',note='سه بازو به یک هسته می‌رسند؛ تأکید بیشتر بر یکپارچگی.',path='M135.25 24.25A104 104 0 0 1 226.91 160.14C218 173 198 164 176 146L138 128C160 139 190 144 192 126C194 98 165 65 132.74 60.17Z',core=True),
]

def body(item,rev):
    path=item['path']
    if rev=='v2' and item['code']=='A1-01':
        # Ease the pointed return without changing the selected silhouette.
        path=path.replace('L148.29 130C166 141','L151.76 132Q148.29 130 152 131C166 141')
    if rev=='v2' and item['code']=='A1-05':
        path=path.replace('L157 126H184','L157 126L184 126')
    if rev=='v2' and item['code']=='A1-04':
        path=path.replace('L132 36','L131 36')
    result=''.join(f'<path transform="rotate({a} 128 128)" d="{path}"/>' for a in (0,120,240))
    if item.get('core'):
        result+=('<path d="M124 94Q128 88 132 94L158 139Q162 146 154 146H102Q94 146 98 139Z"/>' if rev=='v2' else '<path d="M123 109Q128 101 133 109L148 135Q153 144 143 144H113Q103 144 108 135Z"/>')
    return result

def svg(item,rev,color='#211923'):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256" role="img" aria-label="Taze System {item["code"]}"><title>Taze System / {item["code"]}</title><g fill="{color}">{body(item,rev)}</g></svg>'

CSS='''*{box-sizing:border-box}body{margin:0;background:#f7f5f6;color:#211923;font-family:Tahoma,Arial,sans-serif}main{width:1600px;padding:38px 48px}.top{display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #ded5dc;padding-bottom:24px}h1{font-size:28px;margin:0 0 13px}.top p{font-size:13px;color:#8c7887;margin:0}.reference{display:flex;align-items:center;gap:14px;font-size:11px;color:#a18c9a}.reference img{width:68px;height:68px}.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;direction:ltr;margin-top:26px}article{background:white;border:1px solid #e6dde3;border-radius:16px;padding:23px 27px;direction:rtl}header{display:flex;justify-content:space-between;direction:ltr;align-items:center}header b{font:600 17px Arial;color:#8e1646}header span{font-size:11px;color:#a48e9d}.hero{height:235px;display:flex;align-items:center;justify-content:center}.hero svg{width:236px;height:236px}.tests{display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #efe7ec;padding:0 0 18px}.sizes{display:flex;align-items:flex-end;gap:22px;direction:ltr}.sizes div{display:flex;flex-direction:column;align-items:center;gap:7px}.sizes small{font:10px Arial;color:#a48f9e}.tile{width:61px;height:61px;border-radius:14px;background:#f82377;display:flex;align-items:center;justify-content:center}.tile svg{width:48px;height:48px}h2{font-size:18px;margin:18px 0 9px}.note{font-size:12px;line-height:1.9;color:#8c7887;margin:0;min-height:46px}.foot{font-size:11px;color:#9b8695;margin-top:22px;display:flex;justify-content:space-between}.foot b{font:11px Arial;color:#8e1646}'''

def build(rev='v1'):
    cards=[]
    for item in STUDIES:
        slug=item['code'].lower()
        (OUT/f'{slug}-{rev}.svg').write_text(svg(item,rev),encoding='utf-8')
        sizes=''.join(f'<div><img src="../../concepts/a1-refinements/{slug}-{rev}.svg" width="{s}" height="{s}"><small>{s}px</small></div>' for s in (48,32,16))
        cards.append(f'<article><header><b>{item["code"]}</b><span>پالایش A1</span></header><div class="hero">{svg(item,rev)}</div><div class="tests"><div class="sizes">{sizes}</div><div class="tile">{svg(item,rev,"#ffffff")}</div></div><h2>{item["name"]}</h2><p class="note">{item["note"]}</p></article>')
    def page(cards):
        return '<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8"><title>تازه سیستم / شش پالایش A1</title><style>'+CSS+'</style><main><div class="top"><div><h1>تازه سیستم / شش پالایش A1</h1><p>یک خانوادهٔ سه‌بازویی؛ شش برداشت از وزن، مرکز، برش و پیوستگی</p></div><div class="reference"><img src="../../concepts/round-3/a1-v2.svg"><span>مرجع انتخاب‌شده<br>A1 / ROUND 03</span></div></div><div class="grid">'+''.join(cards)+'</div><div class="foot"><span>نمای اصلی تک‌رنگ است؛ نسخهٔ سفید روی سرخابی و ابعاد کوچک برای مقایسه آمده‌اند.</span><b>TAZE SYSTEM / A1 STUDIES</b></div></main></html>'
    (PRE/'six-studies.html').write_text(page(cards),encoding='utf-8')
    (PRE/'top-row.html').write_text(page(cards[:3]),encoding='utf-8')
    (PRE/'bottom-row.html').write_text(page(cards[3:]),encoding='utf-8')
    print('Built six A1 refinements:',rev)

if __name__=='__main__':build(sys.argv[1] if len(sys.argv)>1 else 'v1')
