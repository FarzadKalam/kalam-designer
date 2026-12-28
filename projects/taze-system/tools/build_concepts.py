"""Build repeatable, editable first-round symbols. All text files use UTF-8."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
for directory in ('concepts', 'previews', 'research'):
    (ROOT / directory).mkdir(exist_ok=True)

ART = {
    'a': ('Shared Core', '<path d="M56 32H168Q224 32 224 88V112H184V88Q184 72 168 72H72V128H112V168H32V56Q32 32 56 32Z"/><path d="M200 224H88Q32 224 32 168V144H72V168Q72 184 88 184H184V128H144V88H224V200Q224 224 200 224Z"/>'),
    'b': ('Persian Platform', '<path d="M32 88H72V152Q72 184 104 184H152Q184 184 184 152V88H224V152Q224 224 152 224H104Q32 224 32 152Z"/><rect x="84" y="32" width="32" height="32" rx="4"/><rect x="140" y="32" width="32" height="32" rx="4"/>'),
    'c': ('TS Continuum', '<path d="M32 32H224V72H112V144H72V72H32Z"/><path d="M224 88V128H160Q144 128 144 144Q144 160 160 160H176Q224 160 224 192Q224 224 176 224H32V184H176Q184 184 184 180Q184 176 176 176H160Q104 176 104 132Q104 88 160 88Z"/>'),
}

def svg(letter, body, colour='#161616'):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256" role="img" aria-labelledby="title"><title id="title">Taze System / concept {letter.upper()}</title><g fill="{colour}">{body}</g></svg>\n'

for letter, (name, body) in ART.items():
    (ROOT / 'concepts' / f'{letter}-symbol-v1.svg').write_text(svg(letter, body), encoding='utf-8')

print('Built three first-round symbols.')

# Second pass: merge the core into a compound silhouette and reopen TS counters.
REFINED = dict(ART)
REFINED['a'] = ('Shared Core', '<path d="M56 32H168Q224 32 224 88V200Q224 224 200 224H88Q32 224 32 168V56Q32 32 56 32ZM72 72V128H112V168H72Q72 184 88 184H184V128H144V88H184Q184 72 168 72Z" fill-rule="evenodd"/>')
REFINED['c'] = ('TS Continuum', '<path d="M32 32H224V72H88V224H48V72H32Z"/><path d="M224 88H112V168H184V192H112V224H224V136H152V120H224Z"/>')
for letter, (name, body) in REFINED.items():
    (ROOT / 'concepts' / f'{letter}-symbol-v2.svg').write_text(svg(letter, body), encoding='utf-8')

names = {'a': 'هستهٔ مشترک', 'b': 'بستر فارسی', 'c': 'پیوستگی TS'}
notes = {
    'a': 'دو مسیر مکمل در یک نشانهٔ واحد؛ تداعی هماهنگی بخش‌های سازمان.',
    'b': 'حرف «ت» و دو نقطهٔ مستقل روی یک بستر مشترک؛ تأکید بر نام فارسی.',
    'c': 'بازطراحی هندسی حروف T و S؛ حفظ ارتباط با نشانهٔ فعلی برند.',
}
cards = []
for letter, (_, body) in REFINED.items():
    artwork = svg(letter, body)
    small = ''.join(f'<span>{artwork.replace("width=\"256\" height=\"256\"", f"width=\"{size}\" height=\"{size}\"")}<small>{size}px</small></span>' for size in (64,32,16))
    rose = svg(letter, body, '#F82377')
    cards.append(f'<article><header><b>{letter.upper()}</b><span>{names[letter]}</span></header><div class="hero">{artwork}</div><div class="sizes">{small}</div><div class="lockup">{rose}<strong>تازه سیستم</strong></div><p>{notes[letter]}</p>{"<em>پیشنهاد برای ادامهٔ طراحی</em>" if letter == "a" else ""}</article>')

html = '''<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8"><title>تازه سیستم — سه مسیر طراحی</title><style>
*{box-sizing:border-box}body{margin:0;background:#f5f3f4;color:#19151a;font-family:Tahoma,Arial,sans-serif}main{width:1600px;padding:52px 56px}h1{font-size:34px;margin:10px 0 16px;font-weight:800}.eyebrow{font:12px Arial;letter-spacing:3px;color:#8e1646}.intro{font-size:17px;color:#665d63;line-height:1.8;margin:0 0 28px}.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;direction:ltr}article{direction:rtl;background:white;border:1px solid #e2dce0;border-radius:20px;padding:28px;min-height:650px}article:first-child{border:2px solid #8e1646;padding:27px}header{display:flex;align-items:center;justify-content:space-between;font-size:19px}header b{font:20px Arial;color:#8e1646}.hero{height:268px;display:flex;align-items:center;justify-content:center}.hero svg{width:256px;height:256px}.sizes{display:flex;direction:ltr;gap:24px;align-items:flex-end;height:94px;padding:0 20px}.sizes span{display:flex;flex-direction:column;align-items:center;gap:9px}.sizes small{font:11px Arial;color:#817880}.lockup{display:flex;align-items:center;justify-content:center;gap:14px;margin:25px 0 14px;border-top:1px solid #f0e9ed;padding-top:22px}.lockup svg{width:56px;height:56px}.lockup strong{font-size:29px;font-weight:700;color:#211b20}p{font-size:15px;line-height:1.9;margin:14px 0;color:#645a62}em{font-size:12px;color:#8e1646;font-style:normal}.footer{margin-top:24px;display:flex;justify-content:space-between;align-items:center;color:#766c72;font-size:12px;line-height:1.9}.swatches{display:flex;direction:ltr;gap:16px;font:12px Arial}.swatches span{display:flex;align-items:center;gap:7px}.swatches i{display:block;width:22px;height:22px;border-radius:50%}.note{font-size:11px;color:#83767f;margin-top:16px}
</style><main><div class="eyebrow" dir="ltr">TAZE SYSTEM / IDENTITY EXPLORATION / 01</div><h1>یک سازمان، یک جریان هماهنگ.</h1><div class="intro">سه مسیر اولیه برای هویت تازه سیستم — فرم‌های تک‌رنگ، آزمون ابعاد کوچک و اشارهٔ رنگی با پالت فعلی سایت</div><div class="cards">'''+''.join(cards)+'''</div><div class="footer"><span>رنگ‌های استخراج‌شده از پالت فعال taze_rose در سایت tazesystem.ir</span><div class="swatches"><span><i style="background:#F82377"></i>#F82377</span><span><i style="background:#8E1646"></i>#8E1646</span><span><i style="background:#FF5B91"></i>#FF5B91</span></div></div><div class="note">این صفحه برای انتخاب ایده است. نوشتهٔ کنار نشانه‌ها نمونهٔ چیدمان با Tahoma است؛ طراحی اختصاصی نوشتار و خروجی‌های نهایی پس از انتخاب مسیر انجام می‌شود.</div></main></html>'''
(ROOT / 'previews' / 'concepts.html').write_text(html, encoding='utf-8')
palette = {'source':'https://tazesystem.ir', 'evidence':'PublicSite themeOverride: taze_rose; module-registry palette definition', 'primary':'#F82377','secondary':'#8E1646','accentPink':'#FF5B91'}
(ROOT / 'research' / 'palette.json').write_text(json.dumps(palette, ensure_ascii=False, indent=2), encoding='utf-8')
print('Built refined symbols and Persian concept overview.')
