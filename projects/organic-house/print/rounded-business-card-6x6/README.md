# کارت ویزیت عطاری خانه ارگانیک

- قطع پس از برش ۶۰×۶۰ میلی‌متر، دورو. صفحهٔ اول روی کارت و صفحهٔ دوم پشت کارت است.
- اضافهٔ برش ۳ میلی‌متر در هر ضلع است. شعاع ۴ میلی‌متر فرض طراحی و با قالب چاپخانه قابل تطبیق است. مسیر دورگرد در `assets/cut-guide.svg` روی همان صفحهٔ ۶۶×۶۶ میلی‌متری تعریف شده است.
- `design.json` لایه‌های روی کارت و بخش `back` لایه‌های پشت کارت را نگه می‌دارد. اندازه‌ها در `print.json` و عکس‌ها، آیکون‌ها و QR اصلی در `assets/` هستند.
- `previews/organic-house-card-cmyk-proof.pdf` نمونهٔ دورو با پروفایل آزمایشی Artifex CMYK SWOP است. پروفایل نهایی طبق مشخصات چاپخانه تعیین می‌شود.

## ساخت خروجی از ریشهٔ پروژه

```powershell
$cardJob = 'projects/organic-house/print/rounded-business-card-6x6'
python "$cardJob/build-card.py"
python "$cardJob/build-card.py" --proof '.printkit-local/proof-cmyk.icc'
```

QR پیوست از هر دو PDF پس از رندر در ۳۰۰ dpi خوانده شد. مقصد حساب `javad_0422` است.
