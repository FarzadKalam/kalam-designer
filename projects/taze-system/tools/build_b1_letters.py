"""Three controlled Persian letter readings of the approved B1 silhouette."""
from pathlib import Path
import math
import sys

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'concepts'/'b1-letters'
PRE=ROOT/'previews'/'b1-letters'
for folder in (OUT,PRE): folder.mkdir(parents=True,exist_ok=True)

TE='M41 92L92 41Q128 5 164 41L183 60L158 85L140 67Q128 55 116 67L67 116Q55 128 67 140L85 158L60 183L41 164Q5 128 41 92Z'
STEM='M71 163L143 91L165 113L93 185Z'
START='M215 164L164 215Q128 251 92 215L73 196L98 171L116 189Q128 201 140 189'
END='Q201 128 189 116L171 98L196 73L215 92Q251 128 215 164Z'

def point(s,n):
    return f'{140+(s+n)/math.sqrt(2):.2f} {189+(-s+n)/math.sqrt(2):.2f}'

def teeth(height=10, width=10, rounded=True):
    # The inner edge of the original link, expressed in its own 45-degree frame.
    # Three broad tips, with two valleys between them, preserve the outside silhouette.
    commands=[]
    corner=3 if height>=10 else 2
    for centre in (14,34.65,55.3):
        l=centre-width/2;r=centre+width/2
        if rounded:
            commands += [f'L{point(l-corner,0)}',f'Q{point(l,0)} {point(l,-corner)}',f'L{point(l,-height+corner)}',f'Q{point(l,-height)} {point(l+corner,-height)}',f'L{point(r-corner,-height)}',f'Q{point(r,-height)} {point(r,-height+corner)}',f'L{point(r,-corner)}',f'Q{point(r,0)} {point(r+corner,0)}']
        else:
            commands += [f'L{point(l,0)}',f'L{point(l,-height)}',f'L{point(r,-height)}',f'L{point(r,0)}']
    commands += ['L189 140']
    return ''.join(commands)

def artwork(code,depth,width,dots=False):
    sin=START+teeth(depth,width)+END
    dotpaths='<path d="M88 105L95 98L102 105L95 112Z M105 88L112 81L119 88L112 95Z"/>' if dots else ''
    return dict(code=code,te=f'<path d="{TE}"/><path d="{STEM}"/>'+dotpaths,sin=f'<path d="{sin}"/>')

def svg(item,split=False):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256" role="img" aria-label="Taze System {item["code"]}"><title>Taze System {item["code"]}: B1 Persian letter study</title><g fill="{"#F82377" if split else "#211923"}">{item["te"]}</g><g fill="{"#8E1646" if split else "#211923"}">{item["sin"]}</g></svg>'

def build(revision='v1'):
    depth=(7,12,10) if revision=='v1' else (8,12,10)
    items=[artwork('B1-1',depth[0],10),artwork('B1-2',depth[1],12),artwork('B1-3',depth[2],11,True)]
    names=['دندانهٔ ظریف','خوانش واضح‌تر س','ت نقطه‌دار']
    notes=['کمترین تغییر در فرم اصلی؛ دندانه‌های کوتاه در لبهٔ داخلی سمت مقابل.', 'دندانه‌های بلندتر و کمی پهن‌تر؛ خوانش س برجسته‌تر می‌شود.', 'دو نقطه برای خوانش ت، همراه با دندانه‌های متوسطِ س.']
    cards=[]
    for item,name,note in zip(items,names,notes):
        slug=item['code'].lower()
        (OUT/f'{slug}-{revision}.svg').write_text(svg(item),encoding='utf-8')
        mini=''.join(f'<div><img src="../../concepts/b1-letters/{slug}-{revision}.svg" width="{size}" height="{size}"><small>{size}px</small></div>' for size in (64,32,24))
        cards.append(f'<article><header><b>{item["code"]}</b><span>پالایش B1</span></header><div class="hero">{svg(item)}</div><div class="sizes">{mini}</div><div class="reading"><div>{svg(item,True)}</div><p><strong style="color:#F82377">صورتی: سمت ت + خط میانی</strong><br><strong style="color:#8E1646">زرشکی: سمت س و دندانه‌ها</strong></p></div><h2>{name}</h2><p class="note">{note}</p></article>')
    html='''<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8"><title>تازه سیستم / پالایش B1</title><style>*{box-sizing:border-box}body{margin:0;background:#f7f5f6;font-family:Tahoma,Arial,sans-serif;color:#211923}main{width:1600px;padding:46px 48px}.top{display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #ded5dc;padding-bottom:24px}h1{font-size:28px;margin:0 0 13px}.top p{font-size:14px;color:#897582;margin:0}.tag{font:11px Arial;letter-spacing:2px;color:#8e1646}.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;direction:ltr;margin-top:30px}article{direction:rtl;background:white;border:1px solid #e6dde3;border-radius:16px;padding:25px 28px}header{display:flex;justify-content:space-between;direction:ltr}header b{font:600 18px Arial;color:#8e1646}header span{font-size:12px;color:#a4919f}.hero{display:flex;justify-content:center;align-items:center;height:290px}.hero svg{width:284px;height:284px}.sizes{height:100px;display:flex;align-items:flex-end;justify-content:center;gap:32px;direction:ltr;border-bottom:1px solid #eee7eb;padding-bottom:18px}.sizes div{display:flex;align-items:center;flex-direction:column;gap:7px}.sizes small{font:10px Arial;color:#a592a0}.reading{display:flex;align-items:center;justify-content:center;gap:12px;padding:20px 0 12px}.reading svg{width:100px;height:100px}.reading p{font-size:10px;line-height:2.2;text-align:right}.reading strong{font-weight:400}h2{font-size:19px;margin:12px 0}.note{font-size:13px;line-height:1.9;color:#8e7a88;min-height:50px}.foot{margin-top:24px;font-size:12px;color:#937f8e;line-height:1.9}</style><main><div class="top"><div><h1>تازه سیستم / سه تلاش روی B1</h1><p>حفظ فرم اتصال؛ پیوند خط میانی با سمت «ت» و افزودن دندانه به سمت «س»</p></div><div class="tag" dir="ltr">B1 / LETTER REFINEMENT</div></div><div class="cards">'''+''.join(cards)+'''</div><div class="foot">نمای دورنگ صرفاً برای توضیح اجزای نشانه است. خوانش حروف در این مرحله تداعی‌گر است؛ نسخه‌های بالا، فرم اصلی تک‌رنگ را نشان می‌دهند.</div></main></html>'''
    (PRE/'three-studies.html').write_text(html,encoding='utf-8')
    print('Built three B1 refinements:',revision)

if __name__=='__main__':build(sys.argv[1] if len(sys.argv)>1 else 'v1')
