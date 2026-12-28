"""Export the approved glossy artwork; no geometry or lighting changes."""
from pathlib import Path
from PIL import Image, ImageCms, ImageDraw
import hashlib
import json
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / 'final/taze-system-brand-kit'
WEB = Path('D:/Kalamapp/public')
SOURCE = ROOT / 'final/f01-glossy-soft/png/taze-system-glossy-transparent.png'
image = Image.open(SOURCE).convert('RGBA')
ICC = ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
for folder in ['png', 'web', 'svg', 'docs', 'previews']:
    (KIT / folder).mkdir(parents=True, exist_ok=True)

def export(name, size, *, opaque=False, scale=1):
    resized = image.resize((round(size * scale),) * 2, Image.Resampling.LANCZOS)
    canvas = Image.new('RGBA', (size, size), 'white' if opaque else (0, 0, 0, 0))
    offset = (size - resized.width) // 2
    canvas.alpha_composite(resized, (offset, offset))
    if opaque:
        canvas = canvas.convert('RGB')
    canvas.save(KIT / name, icc_profile=ICC)
    return canvas

for size in [64, 128, 256, 512, 1024, 1254]:
    export(f'png/taze-system-glossy-{size}.png', size)
for size in [16, 32, 48]:
    export(f'web/favicon-{size}.png', size)
export('web/apple-touch-icon.png', 180, opaque=True)
export('web/pwa-192x192.png', 192, opaque=True)
export('web/pwa-512x512.png', 512, opaque=True)
# Pink emblem radius measured at 38.68% of source width; 94% scale keeps
# the identity inside Android's 40% safe radius without making it too small.
export('web/maskable-512x512.png', 512, opaque=True, scale=.94)
export('web/app-store-1024.png', 1024, opaque=True)
icon = export('web/favicon.png', 64)
icon.save(KIT / 'web/favicon.ico', sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
for size, name in [(128, 'logo'), (512, 'hero')]:
    raster = image.resize((size, size), Image.Resampling.LANCZOS)
    raster.save(KIT / f'web/taze-system-{name}-f01.webp', quality=92, method=6, icc_profile=ICC)

for source in (ROOT / 'final/f01/svg').glob('*.svg'):
    shutil.copy2(source, KIT / 'svg' / source.name)
shutil.copy2(ROOT / 'final/f01/web/favicon.svg', KIT / 'web/favicon.svg')
for name in ['apple-touch-icon.png', 'pwa-192x192.png', 'pwa-512x512.png', 'maskable-512x512.png', 'favicon.png', 'favicon.ico', 'favicon.svg']:
    shutil.copy2(KIT / 'web' / name, WEB / name)
for name in ['taze-system-logo-f01.webp', 'taze-system-hero-f01.webp']:
    (WEB / 'brand').mkdir(exist_ok=True)
    shutil.copy2(KIT / 'web' / name, WEB / 'brand' / name)
shutil.copy2(WEB / 'manifest.webmanifest', KIT / 'web/manifest.webmanifest')
for target in [WEB / 'tazesystem_logo.png', WEB / 'logo.png', WEB / 'pwa-192.png', Path('D:/Kalamapp/src/tazesystem_logo.png')]:
    source = KIT / ('web/pwa-192x192.png' if target.name == 'pwa-192.png' else 'png/taze-system-glossy-512.png')
    shutil.copy2(source, target)

readme = '''# بستهٔ لوگوی تأییدشدهٔ تازه سیستم

- png: لوگوی براق با گوشه‌های شفاف در اندازه‌های ۶۴ تا ۱۲۵۴ پیکسل؛ نسخهٔ ۱۲۵۴ بیشترین وضوح منبع را دارد.
- web: نسخه‌های سبک WebP برای هدر و هیرو؛ favicon، آیکون Apple، PWA و خروجی مربعی فروشگاه برنامه.
- svg: مادر برداریِ تخت F01، نسخه‌های تک‌رنگ و ترکیب انگلیسی؛ مناسب چاپ، برش و اندازه‌های بسیار کوچک.
- نسخهٔ براق تصویر پیکسلی است؛ فایل‌های SVG نسخهٔ تخت‌اند و بازسازی براق برداری محسوب نمی‌شوند.
- maskable: حاشیهٔ امن برای برش‌های دایره و مربع اندروید دارد؛ خود تصویر سفید و مات است.
- آیکون نصب‌شدهٔ قدیمی ممکن است تا به‌روزرسانی مرورگر/نصب مجدد میانبر باقی بماند؛ این رفتار به سیستم‌عامل وابسته است.
- فایل منبع تصویری و نورپردازی لوگوی تأییدشده تغییر نکرده؛ فقط اندازه و فرمت خروجی‌ها تنظیم شده‌اند.
'''
(KIT / 'docs/راهنمای-فایل‌ها.md').write_text(readme, encoding='utf-8')
report = {'source': str(SOURCE), 'source_sha256': hashlib.sha256(SOURCE.read_bytes()).hexdigest(), 'exports': []}
for path in sorted(KIT.rglob('*')):
    if path.suffix.lower() in ['.png', '.webp', '.ico']:
        with Image.open(path) as item:
            report['exports'].append({'file': str(path.relative_to(KIT)), 'size': item.size, 'mode': item.mode})
(KIT / 'docs/export-validation.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
board = Image.new('RGB', (1080, 540), '#f8f4f6')
draw = ImageDraw.Draw(board)
for size, x, y, label in [(360, 35, 60, 'Approved artwork'), (128, 450, 70, 'Header / app'), (64, 650, 90, '64 px'), (32, 800, 105, '32 px'), (16, 930, 112, '16 px')]:
    thumb = image.resize((size, size), Image.Resampling.LANCZOS)
    board.paste(thumb, (x, y), thumb)
    draw.text((x, y + size + 15), label, fill='#211923')
mask = Image.open(KIT / 'web/maskable-512x512.png').resize((170, 170))
circle = Image.new('L', mask.size)
ImageDraw.Draw(circle).ellipse((0, 0, 169, 169), fill=255)
board.paste(mask, (620, 280), circle)
draw.text((620, 465), 'Android circular mask', fill='#211923')
board.save(KIT / 'previews/asset-overview.png')
archive = KIT.parent / 'taze-system-brand-kit.zip'
with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as bundle:
    for path in KIT.rglob('*'):
        if path.is_file():
            bundle.write(path, path.relative_to(KIT))
print(json.dumps({'archive': str(archive), 'files': len(list(KIT.rglob('*')))}, ensure_ascii=False))
