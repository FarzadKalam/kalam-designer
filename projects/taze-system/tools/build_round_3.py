"""Nine new vector directions, following the two symbol families selected by the client."""
from pathlib import Path
import math
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'concepts' / 'round-3'
PRE = ROOT / 'previews' / 'round-3'
for folder in (OUT, PRE):
    folder.mkdir(parents=True, exist_ok=True)

def repeat(path, angles):
    return ''.join(f'<path transform="rotate({angle} 128 128)" d="{path}"/>' for angle in angles)

DESIGNS = [
    dict(code='A1', name='گردش', note='سه بازوی پهن؛ با فضای خالیِ چرخان و لبهٔ بیرونی مدور.', body=repeat('M128 24A104 104 0 0 1 225.73 163.57C211 184 181 180 156 152L136 128C158 142 183 143 190 126C194 95 165 64 128 64Z', (0,120,240))),
    dict(code='A2', name='هم‌مدار', note='سه قوسِ درهم‌تنیده، با یک مرکز مثلثیِ نرم.', body=repeat('M128 24A104 104 0 0 1 218.07 180L186.89 162C164 168 147 153 143 139C138 119 152 107 162 98C145 80 134 64 128 64Z', (0,120,240))),
    dict(code='A3', name='دو جریان', note='دو حرکت سیال و متقابل؛ با یک روزنهٔ مرکزی مورب.', body=repeat('M28 116C34 55 91 19 148 29C186 35 215 60 226 94C198 70 175 66 151 74C119 85 113 115 88 128C69 139 47 136 28 116Z', (0,180))),
    dict(code='B1', name='اتصالِ باز', note='دو حلقهٔ مکمل با اتصال مورب؛ بازتر و سبک‌تر از نمونهٔ قبلی.', body=repeat('M41 92L92 41Q128 5 164 41L183 60L158 85L140 67Q128 55 116 67L67 116Q55 128 67 140L85 158L60 183L41 164Q5 128 41 92Z', (0,180))+'<path d="M91 143L143 91L165 113L113 165Z"/>'),
    dict(code='B2', name='هم‌پیوند', note='دو پیوند کشیده با خم‌های نرم و یک برشِ عبوری در مرکز.', body='''<path d="M119 55C100 36 69 36 50 55L28 77C9 96 9 127 28 146L58 176L83 151L53 121C48 116 48 107 53 102L75 80C80 75 89 75 94 80L124 110L149 85Z"/><path d="M137 201C156 220 187 220 206 201L228 179C247 160 247 129 228 110L198 80L173 105L203 135C208 140 208 149 203 154L181 176C176 181 167 181 162 176L132 146L107 171Z"/><path d="M74 139L139 74L163 98L98 163Z M93 158L158 93L182 117L117 182Z"/>'''),
    dict(code='B3', name='بافت', note='یک نوار مشترک با دو چرخش؛ فضای منفیِ مرکزی به شکل لوزی.', body='''<path fill-rule="evenodd" d="M100 27Q128 11 156 27L216 62Q244 78 244 110V146Q244 178 216 194L156 229Q128 245 100 229L40 194Q12 178 12 146V110Q12 78 40 62ZM128 65L57 106V150L128 191L199 150V106Z"/><path d="M50 77L179 152L199 140V116L79 47Z M57 140L176 209L205 192L78 118Z"/>'''),
    dict(code='C1', name='TS / Ribbon', note='یک مونگرام نرم؛ سرِ T و قوس S روی یک مسیر مشترک.', body='''<path d="M32 40H224V76H136V133H100V76H32Z"/><path d="M219 99L201 128C188 119 175 115 160 115C145 115 137 121 137 130C137 140 149 144 167 149C199 158 220 168 220 192C220 221 195 237 160 237C135 237 113 229 96 213L116 185C128 197 143 203 160 203C176 203 185 199 185 191C185 183 173 179 154 173C123 164 102 154 102 129C102 100 126 82 160 82C184 82 204 88 219 99Z"/>'''),
    dict(code='C2', name='TS / Interlace', note='دو حرف انگلیسی با اتصال ظریف؛ بازتر، آرام‌تر و رسمی‌تر.', body='''<path d="M32 40H204V72H132V216H100V72H32Z"/><path d="M214 102L194 123C181 108 169 102 153 102C135 102 125 110 125 122C125 134 137 140 157 147C191 159 214 173 214 197C214 225 190 241 159 241C134 241 113 232 96 215L116 193C129 207 143 215 159 215C177 215 188 208 188 198C188 187 175 180 154 173C122 162 99 150 99 124C99 95 122 76 153 76C178 76 199 86 214 102Z"/>'''),
    dict(code='C3', name='TAZE / Custom', note='نوشتار انگلیسیِ ترسیم‌شده؛ با برش‌های هماهنگ و A باز.', vb='0 0 608 256', body='''<path d="M16 64H136V96H92V192H60V96H16Z"/><path fill-rule="evenodd" d="M196 64H228L284 192H248L236 160H188L176 192H140ZM200 128H224L212 96Z"/><path d="M308 64H432V92L351 160H432V192H304V164L385 96H308Z"/><path d="M464 64H592V96H496V112H568V144H496V160H592V192H464Z"/>'''),
]

CSS = '''*{box-sizing:border-box}body{margin:0;background:#f7f5f6;color:#211923;font-family:Tahoma,Arial,sans-serif}main{width:1560px;padding:40px 48px}.top{display:flex;align-items:center;justify-content:space-between;padding-bottom:22px;border-bottom:1px solid #ded5dc}.top h1{margin:0 0 10px;font-size:27px}.top p{margin:0;color:#82717d;font-size:12px}.tag{font:11px Arial;letter-spacing:2px;color:#8e1646}.section{display:flex;align-items:center;justify-content:space-between;padding:25px 0 16px}.section h2{font-size:18px;margin:0}.section span{font:11px Arial;letter-spacing:2px;color:#8e1646}.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;direction:ltr}article{direction:rtl;background:#fff;border:1px solid #e7dfe4;border-radius:14px;padding:23px 25px}.meta{display:flex;justify-content:space-between;align-items:center;font:17px Arial;direction:ltr}.meta span:last-child{font:11px Tahoma;color:#a2919e}.hero{height:220px;display:flex;justify-content:center;align-items:center}.hero svg{width:218px;height:218px}.hero.wide svg{width:370px;height:160px}.tests{display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #eee7eb;padding:8px 0 20px}.small{display:flex;align-items:flex-end;gap:20px;direction:ltr}.small div{display:flex;align-items:center;flex-direction:column;gap:6px}.small small{font:10px Arial;color:#a797a3}.brand{display:flex;gap:9px;direction:ltr}.tile{width:58px;height:58px;border-radius:13px;background:#201825;display:flex;align-items:center;justify-content:center}.tile svg{width:43px;height:43px}.tile.rose{background:#f82377}.tile.wide svg{width:51px;height:30px}h3{font-size:17px;margin:18px 0 9px}article p{font-size:12px;line-height:1.95;color:#897984;margin:0;min-height:48px}.foot{margin-top:22px;color:#9b8995;font-size:11px;display:flex;justify-content:space-between}.foot b{font:11px Arial;color:#8e1646}'''

def svg(item, color='#211923', revision='v1'):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{item.get("vb", "0 0 256 256")}" width="256" height="256" role="img" aria-label="Taze System {item["code"]}"><title>Taze System / {item["code"]}</title><g fill="{color}">{item["body"]}</g></svg>'

def build(revision='v1'):
    if revision == 'v2':
        DESIGNS[0]['body']=repeat('M135.25 24.25A104 104 0 0 1 226.91 160.14C218 173 198 164 176 146L148.29 130C166 141 190 144 192 126C194 98 165 65 132.74 60.17Z',(0,120,240))
        # Use one compound fill for all three sectors; separate adjacent fills can show seams.
        from fontTools.pens.svgPathPen import SVGPathPen
        from fontTools.pens.transformPen import TransformPen
        from fontTools.svgLib.path import parse_path
        pen=SVGPathPen(None)
        base='M128 24A104 104 0 0 1 218.06664199358164 180L186.88972745734182 162C164 168 147 153 143 139C138 119 152 107 162 98C145 80 134 64 128 60Z'
        for angle in (0,120,240):
            a=math.radians(angle);c=math.cos(a);s=math.sin(a)
            parse_path(base,TransformPen(pen,(c,s,-s,c,128-128*c+128*s,128-128*s-128*c)))
        import re
        cleaned=re.sub(r'-?\d+\.\d+',lambda m:f'{float(m.group()):.2f}',pen.getCommands())
        DESIGNS[1]['body']=f'<path d="{cleaned}"/>'
        DESIGNS[4]['body']=DESIGNS[4]['body'].replace('M74 139L139 74L163 98L98 163Z M93 158L158 93L182 117L117 182Z','M96 136L136 96L160 120L120 160Z')
        DESIGNS[5]['body']='''<path fill-rule="evenodd" d="M100 27Q128 11 156 27L216 62Q244 78 244 110V146Q244 178 216 194L156 229Q128 245 100 229L40 194Q12 178 12 146V110Q12 78 40 62ZM104 70L192 120.81V146.21L104 95.40ZM64 109.79L152 160.60V186L64 135.19Z"/>'''
        DESIGNS[5]['note']='دو مسیر موازی در یک قاب شش‌وجهی؛ برداشتی فشرده از بافت سازمان.'
        DESIGNS[6]['body']='<g transform="translate(0 -10)">'+DESIGNS[6]['body'].replace('L201 128','L202.26 128')+'</g>'
        DESIGNS[7].update(name='ts / Loop',note='حروف کوچک و ترسیم‌شده؛ با اتصال نرم و وزن یکنواخت‌تر.',body='''<g transform="translate(0 -5)"><path d="M64 40H96V88H124V120H96V176Q96 194 114 194H124V224H112Q64 224 64 176V120H32V88H64Z"/><path d="M222 100L206.99 126C198 118 188 114 180 114C170 114 164 118 164 124C164 132 174 136 188 140C212 148 228 158 228 180C228 208 208 224 180 224C160 224 140 216 126 202L144 180C154 190 166 196 180 196C192 196 198 192 198 184C198 176 188 172 174 168C152 160 134 150 134 128C134 102 154 88 180 88C196 88 210 92 222 100Z"/></g>''')
        DESIGNS[8]['body']=DESIGNS[8]['body'].replace('M464 64H592V96H496V112H568V144H496V160H592V192H464Z','M464 64H592V96H496V112H568L552 144H496V160H592V192H464Z')
        DESIGNS[8]['note']='نوشتار انگلیسی با ترسیم اختصاصی؛ برش مشترک در A و E و وزن پهن.'
    for item in DESIGNS:
        (OUT/f'{item["code"].lower()}-{revision}.svg').write_text(svg(item),encoding='utf-8')
    def card(item):
        wide=' wide' if 'vb' in item else ''
        sizes=''.join(f'<div><img src="../../concepts/round-3/{item["code"].lower()}-{revision}.svg" width="{s if not wide else s*2}" height="{s}"><small>{s}px</small></div>' for s in (40,24,16))
        return f'<article><div class="meta"><b>{item["code"]}</b><span>تازه سیستم</span></div><div class="hero{wide}">{svg(item)}</div><div class="tests"><div class="small">{sizes}</div><div class="brand"><div class="tile{wide}">{svg(item,"#ffffff")}</div><div class="tile rose{wide}">{svg(item,"#ffffff")}</div></div></div><h3 dir="auto">{item["name"]}</h3><p>{item["note"]}</p></article>'
    sections=[]
    for items, title, en in [(DESIGNS[:3], 'سه برداشت از نماد چرخشی', 'A / FLOW & ORBIT'), (DESIGNS[3:6], 'سه برداشت از نماد اتصال', 'B / LINK & WEAVE'), (DESIGNS[6:], 'سه طرح با حروف انگلیسی', 'C / ENGLISH LETTERFORMS')]:
        sections.append(f'<section><div class="section"><h2>{title}</h2><span>{en}</span></div><div class="grid">'+''.join(card(item) for item in items)+'</div></section>')
    def page(sections):
        return '<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8"><title>تازه سیستم / ۹ مسیر طراحی</title><style>'+CSS+'</style><main><div class="top"><div><h1>تازه سیستم / ۹ مسیر طراحی</h1><p>بر اساس دو نماد منتخب شما — بررسی فرم، فضای خالی و کاربرد در ابعاد کوچک</p></div><span class="tag" dir="ltr">TAZE SYSTEM / ROUND 03</span></div>'+''.join(sections)+'<div class="foot"><span>برداشت‌های اولیه برای انتخاب و پالایش؛ همهٔ نشانه‌ها وکتور و قابل ویرایش‌اند.</span><b>TAZE ROSE / #F82377</b></div></main></html>'
    (PRE/'nine-concepts.html').write_text(page(sections),encoding='utf-8')
    for section,filename in zip(sections,('a-flow.html','b-link.html','c-letters.html')):
        (PRE/filename).write_text(page([section]),encoding='utf-8')
    print(f'Built nine designs ({revision}).')

if __name__=='__main__':
    build(sys.argv[1] if len(sys.argv)>1 else 'v1')
