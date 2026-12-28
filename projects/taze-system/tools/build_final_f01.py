"""Package the approved F01, preserving the original symbol's exact path geometry."""
from pathlib import Path
import copy
import hashlib
import json
import math
import shutil
import xml.etree.ElementTree as ET
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

ROOT=Path(__file__).resolve().parents[1]
FINAL=ROOT/'final'/'f01'
for name in ('svg','png','web','preview','docs','licenses'):(FINAL/name).mkdir(parents=True,exist_ok=True)
SOURCE=ROOT/'concepts'/'a1-arrowheads'/'f01-v2.svg'
source=SOURCE.read_text(encoding='utf-8')
source_root=ET.fromstring(source)
NS='{http://www.w3.org/2000/svg}'
paths=[(p.attrib['d'],p.attrib.get('transform','')) for p in source_root.iter(NS+'path')]
body=''.join(f'<path transform="{transform}" d="{d}"/>' for d,transform in paths)

def document(body,vb,title):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" role="img" aria-label="{title}"><title>{title}</title>{body}</svg>\n'

def write(name,body,vb='0 0 256 256',title='Taze System logo'):
    raw=document(body,vb,title)
    (FINAL/'svg'/name).write_text(raw,encoding='utf-8')
    return raw

symbol=write('taze-system-symbol.svg',f'<g fill="#F82377">{body}</g>')
write('taze-system-symbol-black.svg',f'<g fill="#000000">{body}</g>')
write('taze-system-symbol-white.svg',f'<g fill="#ffffff">{body}</g>')
write('taze-system-symbol-ink.svg',f'<g fill="#211923">{body}</g>')
write('taze-system-symbol-burgundy.svg',f'<g fill="#8E1646">{body}</g>')

# Outlined supporting English lockups; no font is embedded in the SVG files.
font=instantiateVariableFont(TTFont(ROOT/'research'/'fonts'/'manrope'/'Manrope.ttf'),{'wght':650},inplace=False)
glyphs=font.getGlyphSet();cmap=font.getBestCmap()
kerning={'TA':-75,'AZ':-20,'ZE':-20,'SY':-15,'YS':-40,'ST':-15,'TE':-35}
def word_paths():
    x=0;pieces=[];bounds=[];previous=''
    for ch in 'TAZE SYSTEM':
        if ch==' ':x+=font['head'].unitsPerEm*.34;previous=ch;continue
        x+=kerning.get(previous+ch,0)
        glyph=glyphs[cmap[ord(ch)]]
        pen=SVGPathPen(glyphs);glyph.draw(TransformPen(pen,(1,0,0,1,x,0)));pieces.append(pen.getCommands())
        bp=BoundsPen(glyphs);glyph.draw(bp)
        if bp.bounds:bounds.append((bp.bounds[0]+x,bp.bounds[1],bp.bounds[2]+x,bp.bounds[3]))
        x+=glyph.width+12;previous=ch
    return ''.join(pieces),(min(b[0] for b in bounds),min(b[1] for b in bounds),max(b[2] for b in bounds),max(b[3] for b in bounds))

word,(xmin,ymin,xmax,ymax)=word_paths()
scale=82/(ymax-ymin)
width=(xmax-xmin)*scale
horizontal_w=math.ceil(296+width+32)
type_horizontal=f'<path transform="translate({296-xmin*scale:.2f} {128+(ymax+ymin)*scale/2:.2f}) scale({scale:.6f} {-scale:.6f})" d="{word}"/>'
stack_scale=560/(xmax-xmin)
type_stacked=f'<path transform="translate({40-xmin*stack_scale:.2f} 342) scale({stack_scale:.6f} {-stack_scale:.6f})" d="{word}"/>'
for variant,symbol_color,type_color in [('color','#F82377','#211923'),('black','#000000','#000000'),('white','#ffffff','#ffffff')]:
    write(f'taze-system-horizontal-{variant}.svg',f'<g fill="{symbol_color}">{body}</g><g fill="{type_color}">{type_horizontal}</g>',f'0 0 {horizontal_w} 256')
    write(f'taze-system-stacked-{variant}.svg',f'<g transform="translate(192 0)" fill="{symbol_color}">{body}</g><g fill="{type_color}">{type_stacked}</g>','0 0 640 384')
write('taze-system-wordmark.svg',f'<path fill="#211923" transform="translate({12-xmin*scale:.2f} {105+ymin*scale:.2f}) scale({scale:.6f} {-scale:.6f})" d="{word}"/>',f'0 0 {math.ceil(width+24)} 128')
shutil.copyfile(ROOT/'research'/'fonts'/'manrope'/'OFL.txt',FINAL/'licenses'/'Manrope-OFL.txt')

palette={'source':'https://tazesystem.ir','palette':'taze_rose','primary':{'hex':'#F82377','rgb':[248,35,119]},'secondary':{'hex':'#8E1646','rgb':[142,22,70]},'accent':{'hex':'#FF5B91','rgb':[255,91,145]},'ink':{'hex':'#211923','rgb':[33,25,35]},'white':'#FFFFFF','black':'#000000'}
(FINAL/'docs'/'palette.json').write_text(json.dumps(palette,ensure_ascii=False,indent=2),encoding='utf-8')
record={'approved_source':str(SOURCE.relative_to(ROOT)),'sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'geometry_unchanged':True,'path_count':len(paths),'decision':'Original F01 selected by client; later TS and subtle refinements were not adopted.'}
(FINAL/'docs'/'source-record.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')

guide='''# راهنمای لوگوی نهایی تازه سیستم — F01

این بسته از همان F01 منتخب ساخته شده است. مختصات و چرخش هر سه بازو دقیقاً با فایل مرجع یکسان است؛ فقط رنگ، چیدمان و اندازهٔ خروجی‌ها تغییر کرده‌اند.

## فایل مناسب برای هر کاربرد

- `svg/taze-system-symbol.svg`: نشان اصلی سرخابی؛ فایل مادر مناسب وب، طراحی و چاپ.
- `svg/taze-system-symbol-black.svg`: نشان مشکی برای چاپ تک‌رنگ.
- `svg/taze-system-symbol-white.svg`: نشان سفید برای زمینهٔ تیره و سرخابی.
- `svg/taze-system-symbol-ink.svg`: نشان نزدیک به مشکی، مطابق پیش‌نمایش انتخاب‌شده.
- `svg/taze-system-symbol-burgundy.svg`: نسخهٔ زرشکی هماهنگ با پالت سایت.
- `png/`: تصاویر شفاف در اندازه‌های درج‌شده در نام فایل؛ اندازهٔ درج‌شده عرض تصویر است.
- `web/`: فاوآیکون، آیکون اپلیکیشن، آیکون اپل، فایل manifest و نمونهٔ تگ‌های HTML.
- `preview/`: تصویر ارائه و پیش‌نمایش کاربردها.

چیدمان‌های افقی، عمودی و نوشتهٔ انگلیسی، همراه‌های کاربردی نشان هستند. نشان F01 در آن‌ها تغییر نکرده است. نوشتار TAZE SYSTEM بر پایهٔ Manrope وزن ۶۵۰ با فاصله‌گذاری تنظیم‌شده است؛ حروف در فایل SVG به مسیر تبدیل شده‌اند و به نصب فونت وابسته نیستند. فونت Manrope دارای مجوز SIL OFL است و متن مجوز در `licenses/` آمده است.

## رنگ

رنگ اصلی: HEX `#F82377`، RGB `248, 35, 119`.

رنگ ثانویه: HEX `#8E1646`، RGB `142, 22, 70`.

تأکیدی: HEX `#FF5B91`، RGB `255, 91, 145`.

رنگ تیره: HEX `#211923`، RGB `33, 25, 35`.

رنگ‌ها از پالت فعال `taze_rose` سایت گرفته شده‌اند. برای چاپ، تبدیل رنگ با پروفایل چاپخانه و نمونه‌گیری انجام شود؛ کد پنتون یا CMYK قطعی در این بسته تعریف نشده است.

## اندازه و فضای آزاد

حداقل عرض پیشنهادی نشان در کاربرد عادی وب ۲۴ پیکسل و در چاپ ۸ میلی‌متر است. نسخهٔ ۱۶ پیکسل فقط برای فاوآیکون در نظر گرفته شده و جزئیات نوک‌ها در آن کمتر دیده می‌شوند.

به اندازهٔ ۳۲ واحد از بوم ۲۵۶ واحدی، در اطراف نشان فضای خالی بگذارید؛ تقریباً ۱۵٪ عرض واقعی شکل. حداقل عرض پیشنهادی چیدمان افقی ۲۴۰ پیکسل است. برای آیکون‌ها از قاب‌بندی آمادهٔ پوشهٔ web استفاده کنید.

## زمینه و استفاده

نشان سرخابی و تیره روی سفید یا زمینهٔ بسیار روشن استفاده شود. روی سرخابی و زمینه‌های تیره از نشان سفید استفاده کنید. روی عکس، نشان را روی یک زمینهٔ ساده قرار دهید.

نسبت‌ها، زاویهٔ بازوها و فضای خالی مرکز حفظ شوند. به نشان سایه، دورخط، گرادیان و جلوهٔ حجمی اضافه نشود. نماد درون یک دایرهٔ تزئینی فشرده نشود. فایل سفید روی زمینهٔ سفید دیده نمی‌شود، ولی شفاف و سالم است.

## پیشینهٔ تصمیم

در بررسی اولیهٔ شباهت، اشتراک خانوادگی با Appium و OBS شناسایی شد و نتیجه در `research/f01-similarity/` پروژه نگهداری شده است. پس از این بررسی، کارفرما همان F01 را برای نهایی‌سازی انتخاب کرد. این بسته نتیجهٔ آن انتخاب است؛ جست‌وجوی معکوس بارگذاری‌شده و استعلام ثبت علامت انجام نشده است.
'''
(FINAL/'docs'/'brand-guide-fa.md').write_text(guide,encoding='utf-8')
(FINAL/'README-fa.md').write_text('''# بستهٔ نهایی لوگوی تازه سیستم — F01

برای شروع از `svg/taze-system-symbol.svg` استفاده کنید.

پیش‌نمایش نهایی: `preview/final-overview.png`.

فایل‌های شفاف برای استفادهٔ سریع در `png/`، آیکون‌های سایت در `web/` و راهنمای استفاده در `docs/brand-guide-fa.md` قرار دارند.

هندسهٔ نشان همان F01 منتخب است. چیدمان انگلیسی، نسخهٔ همراه نشان است و حروف آن وکتور شده‌اند.
''',encoding='utf-8')

def img(name):return (FINAL/'svg'/name).read_text(encoding='utf-8')
overview='''<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8"><title>تازه سیستم / F01 نهایی</title><style>*{box-sizing:border-box}body{margin:0;background:#f7f5f6;color:#211923;font-family:Tahoma,Arial,sans-serif}main{width:1600px;padding:48px 56px}header{display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #e2d8de;padding-bottom:22px}h1{font-size:28px;margin:0}header span{font:12px Arial;letter-spacing:3px;color:#8e1646}.hero{display:flex;justify-content:center;align-items:center;height:345px}.hero svg{width:320px;height:320px}.strip{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;direction:ltr}.tile{height:205px;border-radius:18px;display:flex;align-items:center;justify-content:center;background:white;border:1px solid #e6dde3}.tile svg{width:152px;height:152px}.rose{background:#f82377;border:0}.ink{background:#211923;border:0}.lockup{margin-top:22px;background:white;border:1px solid #e6dde3;border-radius:18px;display:flex;align-items:center;justify-content:center;height:170px}.lockup svg{width:820px;height:160px}.footer{display:flex;justify-content:space-between;margin-top:24px;font-size:12px;color:#8b7685;line-height:2}.swatches{display:flex;gap:15px;font:12px Arial;direction:ltr;align-items:center}.swatches span{display:flex;gap:7px;align-items:center}.swatches i{height:18px;width:18px;border-radius:50%}</style><main><header><h1>تازه سیستم / نشان نهایی F01</h1><span dir="ltr">TAZE SYSTEM / FINAL</span></header><div class="hero">'''+symbol+'''</div><div class="strip"><div class="tile">'''+img('taze-system-symbol-black.svg')+'''</div><div class="tile rose">'''+img('taze-system-symbol-white.svg')+'''</div><div class="tile ink">'''+img('taze-system-symbol-white.svg')+'''</div></div><div class="lockup">'''+img('taze-system-horizontal-color.svg')+'''</div><div class="footer"><span>نشان اصلی، نسخهٔ تک‌رنگ و چیدمان همراه انگلیسی<br>هندسهٔ هر سه بازو مطابق F01 منتخب حفظ شده است.</span><div class="swatches"><span><i style="background:#f82377"></i>#F82377</span><span><i style="background:#8e1646"></i>#8E1646</span><span><i style="background:#211923"></i>#211923</span></div></div></main></html>'''
(FINAL/'preview'/'final-overview.html').write_text(overview,encoding='utf-8')
spec={'brand':'TAZE SYSTEM','tagline':'Integrated Business Software','brief':'An integrated business platform for CRM, sales, accounting, projects and people.','adjectives':['coordinated','confident','clear'],'industry':'saas','mockups':['website','favicon-tab','app-icon','social','business-card','sticker'],'nav':['Platform','Solutions','Pricing'],'brand_color':'#F82377','tile_color':'#F82377','greyscale':False,'final':True,'concepts':[{'name':'F01 / Approved master','symbol':'../svg/taze-system-symbol.svg','lockup':'../svg/taze-system-horizontal-color.svg','stacked':'../svg/taze-system-stacked-color.svg','symbol_on_tile':'../svg/taze-system-symbol-white.svg','symbol_on_dark':'../svg/taze-system-symbol-white.svg','lockup_on_dark':'../svg/taze-system-horizontal-white.svg','stacked_on_tile':'../svg/taze-system-stacked-white.svg','idea':'Three curved arrows express the coordinated movement of one integrated system.','rationale':['The approved F01 geometry is preserved.','Flat, scalable paths work in monochrome and in the existing Taze Rose palette.']}],'recommendation':'Final artwork as selected by the client.'}
(FINAL/'preview'/'presentation-spec.json').write_text(json.dumps(spec,indent=2),encoding='utf-8')
print('Built approved F01 masters, outlined companion lockups, guide and presentation sources.')
