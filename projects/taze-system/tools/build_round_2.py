"""Six distinct explorations; preserve round one and each geometry revision."""
from pathlib import Path
import math

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'concepts' / 'round-2'
PREVIEW = ROOT / 'previews' / 'round-2'
OUT.mkdir(parents=True, exist_ok=True)
PREVIEW.mkdir(parents=True, exist_ok=True)

DESIGNS = [
    dict(code='L1', name='TS / روان', kind='مونگرام لاتین · مایل و پویا', note='دو حرف روی یک شیب مشترک؛ با نوار پهن و منحنی نرم.', body='''<path d="M44 40H228L218 76H144L104 216H64L104 76H34Z"/><path d="M218 101L205 132C188 117 168 117 158 127C144 143 211 142 211 175C211 214 157 240 113 210L126 178C151 195 171 195 177 182C184 166 122 169 122 139C122 102 175 78 218 101Z"/>'''),
    dict(code='L2', name='ت / امضای فارسی', kind='حرف‌نشانهٔ فارسی · خوشنویسانه', note='یک حرکت رو به جلو با دو نقطهٔ لوزی؛ برگرفته از «تازه».', body='''<path d="M216 80C225 126 194 174 144 192C103 207 62 205 31 183L24 146C58 172 90 174 128 160C168 146 194 120 198 89Z"/><path d="M102 64L120 46L138 64L120 82Z M150 48L168 30L186 48L168 66Z"/>'''),
    dict(code='L3', name='TS / پیوند کلاسیک', kind='مونگرام لاتین · ظریف و رسمی', note='حروف متقاطع با تضاد ضخامت؛ برای یک هویت رسمی‌تر.', body='''<path d="M32 38H208L213 82H203C196 58 185 54 136 54V193C136 209 143 214 162 216V224H86V216C105 214 112 209 112 193V54C64 54 53 58 45 82H35Z"/><path d="M207 99H198C194 81 181 70 164 70C146 70 134 80 134 94C134 110 149 117 174 128C203 141 221 155 221 180C221 209 199 228 169 228C151 228 139 224 128 218L124 184H133C139 204 150 217 170 217C189 217 201 206 201 190C201 173 185 165 161 154C133 141 115 129 115 105C115 77 136 59 165 59C181 59 195 63 207 69Z"/>'''),
    dict(code='S1', name='مدار واحد', kind='نماد مستقل · همگرایی', note='سه مسیر خمیده پیرامون یک مرکز باز؛ بخش‌های مستقل در یک سیستم.', body=''.join(f'<path transform="rotate({angle} 128 128)" d="M128 24C180 24 222 63 230 112L194 112C187 81 162 60 132 60C111 60 96 74 96 94C96 108 101 119 111 132L80 151C66 133 58 114 58 94C58 52 87 24 128 24Z"/>' for angle in (0,120,240))),
    dict(code='S2', name='تاروپود', kind='نماد مستقل · یکپارچگی', note='دو مسیر با یک اتصال میانی؛ تداعی گردش پیوستهٔ اطلاعات.', body='''<path d="M38 91L91 38Q128 1 165 38L190 63L165 88L140 63Q128 51 116 63L63 116Q51 128 63 140L88 165L63 190L38 165Q1 128 38 91Z"/><path d="M218 165L165 218Q128 255 91 218L66 193L91 168L116 193Q128 205 140 193L193 140Q205 128 193 116L168 91L193 66L218 91Q255 128 218 165Z"/><path d="M89 143L143 89L167 113L113 167Z"/>'''),
    dict(code='S3', name='افق تازه', kind='نماد مستقل · آغاز و گسترش', note='بازشدن یک هسته به سوی افق؛ برداشتی از «تازه» و توسعه‌پذیری.', body='''<path d="M32 136C32 78 75 32 128 32C181 32 224 78 224 136H186C186 98 161 70 128 70C95 70 70 98 70 136Z"/><path d="M32 160H224V192H32Z"/><path d="M72 216H184V240H72Z"/>'''),
]

def document(item, color='#17141b'):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256" role="img" aria-label="Taze System {item["code"]}"><title>Taze System {item["code"]}</title><g fill="{color}">{item["body"]}</g></svg>'

def build(revision='v1'):
    if revision == 'v2':
        # Exact 15-degree italic axis; preserve the first exploration separately.
        DESIGNS[0]['body'] = DESIGNS[0]['body'].replace('M44 40H228L218 76H144L104 216H64L104 76H34Z', 'M44 40H228L218.35 76H144L106.49 216H66.49L104 76H34.35Z')
        DESIGNS[1]['body'] = '<g transform="translate(7 8)">'+DESIGNS[1]['body']+'</g>'
        DESIGNS[2]['body'] = '<g transform="translate(0 -5)">'+DESIGNS[2]['body']+'</g>'
        DESIGNS[3]['body'] = ''.join(f'<path transform="rotate({angle} 128 128)" d="M128 24A104 104 0 0 1 230.42 146.06C225 173 199 184 178 166L144 132C176 146 196 144 196 128A68 68 0 0 0 128 60Z"/>' for angle in (0,120,240))
        link='M38 91L91 38Q128 1 165 38L181 54L156 79L140 63Q128 51 116 63L63 116Q51 128 63 140L79 156L54 181L38 165Q1 128 38 91Z'
        DESIGNS[4]['body']=f'<path d="{link}"/><path transform="rotate(180 128 128)" d="{link}"/><path d="M89 143L143 89L167 113L113 167Z"/>'
        DESIGNS[5]['body']='<g transform="translate(0 -8)">'+DESIGNS[5]['body']+'</g>'
    for item in DESIGNS:
        (OUT / f'{item["code"].lower()}-{revision}.svg').write_text(document(item), encoding='utf-8')
    def card(item):
        sizes=''.join(f'<div><img src="../../concepts/round-2/{item["code"].lower()}-{revision}.svg" width="{size}" height="{size}"><small>{size}px</small></div>' for size in (48,24,16))
        return f'''<article><header><span class="code">{item['code']}</span><span>{item['kind']}</span></header><div class="art">{document(item)}</div><div class="lower"><div class="mini">{document(item, '#F82377')}</div><div class="sizes">{sizes}</div></div><h3>{item['name']}</h3><p>{item['note']}</p></article>'''
    rows=''
    sections=[]
    for items,title,subtitle in [(DESIGNS[:3],'سه مسیر با حروف','LETTERMARKS'),(DESIGNS[3:],'سه مسیر با نماد','SYMBOLS')]:
        section=f'<section><div class="section-title"><h2>{title}</h2><span>{subtitle}</span></div><div class="grid">'+''.join(card(i) for i in items)+'</div></section>'
        rows+=section
        sections.append(section)
    html='''<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8"><title>تازه سیستم — شش طرح تازه</title><style>
*{box-sizing:border-box}body{margin:0;background:#f8f6f7;color:#211a22;font-family:Tahoma,Arial,sans-serif}main{width:1680px;padding:48px 56px 36px}.top{display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #ddd5da;padding-bottom:26px}.top h1{font-size:32px;margin:0 0 12px}.top p{margin:0;font-size:14px;color:#756a73}.brand{font:12px Arial;letter-spacing:3px;color:#8e1646}.section-title{display:flex;align-items:center;justify-content:space-between;padding:24px 0 18px}.section-title h2{font-size:20px;margin:0}.section-title span{font:11px Arial;letter-spacing:2px;color:#8e1646}.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;direction:ltr}article{background:white;border:1px solid #e6dfe3;border-radius:16px;padding:24px 28px;direction:rtl}header{display:flex;justify-content:space-between;align-items:center;font-size:12px;color:#7c7079;direction:ltr}.code{color:#8e1646;font:600 18px Arial}.art{height:235px;display:flex;align-items:center;justify-content:center}.art svg{width:218px;height:218px}.lower{display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #f0e9ed;padding:4px 0 18px}.mini svg{width:60px;height:60px}.sizes{display:flex;align-items:flex-end;gap:20px;direction:ltr}.sizes div{display:flex;align-items:center;flex-direction:column;gap:7px}.sizes small{font:10px Arial;color:#a3949d}h3{font-size:18px;margin:19px 0 9px}article p{font-size:13px;line-height:1.9;color:#796d76;margin:0;min-height:48px}.foot{display:flex;justify-content:space-between;align-items:center;font-size:11px;color:#8a7c87;margin-top:24px}.palette{display:flex;align-items:center;gap:9px;font:12px Arial;direction:ltr}.palette i{width:15px;height:15px;border-radius:50%;background:#f82377}
</style><main><div class="top"><div><h1>تازه سیستم / شش مسیر تازه</h1><p>سه حرف‌نشانه و سه نماد مستقل؛ فرم تک‌رنگ، اشارهٔ رنگی و نمایش در اندازهٔ کوچک</p></div><span class="brand" dir="ltr">TAZE SYSTEM — ROUND 02</span></div>'''+rows+'''<div class="foot"><span>طرح‌های اولیه برای انتخاب مسیر؛ هندسه و نسبت‌ها قابل اصلاح‌اند.</span><div class="palette"><i></i>#F82377 / TAZE ROSE</div></div></main></html>'''
    (PREVIEW / 'six-concepts.html').write_text(html, encoding='utf-8')
    for section, filename in zip(sections, ('lettermarks.html', 'symbols.html')):
        (PREVIEW / filename).write_text(html.replace(rows, section), encoding='utf-8')
    print(f'Built six concepts ({revision}).')

if __name__ == '__main__':
    import sys
    build(sys.argv[1] if len(sys.argv)>1 else 'v1')
