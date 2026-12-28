# بیلبورد کلام شهر، تقاطع نئونی

طرح برای بیلبورد افقی ۸۰۰۰ × ۴۰۰۰ میلی‌متری و دید گذری در محیط شهری ساخته شده است. عبور خط‌های نوری آبی و صورتی از تقاطع، تصویر همراه شعار «شهر از تو می گوید...» است.

## ترکیب و قلم

- [اسکیس الف](sketch-a/previews/artwork-small.png) شعار وسط‌چین و تک‌سطر با قلم استعداد را بالای نمای افقی شهر قرار می‌دهد. در مقیاس کوچک، شعار در یک نگاه خوانده شد و شکل تقاطع هم قابل تشخیص ماند. این ترکیب برای ساخت انتخاب شد.
- [اسکیس ب](sketch-b/previews/artwork-small.png) شعار دوسطر راست‌چین با وزیرمتن را در کنار شکل‌های مورب قرار می‌دهد. ترکیب فشرده‌تر است و سهم کمتری از کادر به تصویر شهر می‌رسد.
- در نوار پایین، «آژانس تبلیغاتی» و «کلام شهر» روی یک سطر و یک خط پایه خوانده می‌شوند. وزن نام برند کمی بیشتر است. نشان رسمی در راست گروه و خدمات در سطر زیرین قرار دارد. قلم نام و نوع کسب‌وکار استعداد است. قلم خدمات، تلفن و وب‌سایت وزیرمتن است. جملات فارسی جهت راست‌به‌چپ دارند و اطلاعات لاتین در بلوک تماس چپ‌چین است.

## لایه‌ها و منابع

- عکس تقاطع در `assets/neon-crossroads.png` با ابزار داخلی ImageGen ساخته شد و در لایه‌ای مستقل قرار دارد.
- نشان رنگی در `assets/kalam-shahr-mark.png` از وب‌سایت رسمی برند است. [منبع نشان](https://kalam-shahr.ir/wp-content/uploads/2024/06/cropped-download.png)
- شعار، عنوان کسب‌وکار، نام برند، خدمات، تلفن، وب‌سایت، نوار و خط‌های جداکننده در لایه‌های مستقل `design.json` هستند.

## بازبینی خروجی

پیش‌نمایش PDF یک صفحهٔ ۸۰۰ × ۴۰۰ میلی‌متری در مقیاس ۱:۱۰ است. گزارش کیت حاشیهٔ امن ۱۵۰ میلی‌متری متن در اندازهٔ نهایی و جاسازی فونت‌ها را تأیید می‌کند. وضوح بومی مؤثر عکس ۵٫۶۳ PPI و نشان ۲۵٫۸ PPI در اندازهٔ نهایی است. حد ۵ PPI برای بررسی این ترکیب تنظیم شده است. برای تولید، وضوح تصویر، حاشیهٔ نصب و پروفایل رنگ باید طبق مشخصات چاپخانه تعیین شود.

## پرامپت تصویر

> Use case: ads-marketing. Generate the complete text-free background photograph for an extremely wide 2:1 outdoor billboard, landscape at the highest native resolution available. An original, sophisticated, photorealistic nocturnal architectural campaign image. Drone camera points almost straight down at a single real urban crossroad with four corners of tightly composed low-rise contemporary city blocks, rooftops seen only from above. The two street axes cut obliquely across the frame, one streak of bright electric cobalt/icy cyan rising from the lower left toward the middle-right, one streak of hot neon magenta/pink rising from the lower right toward the middle-left. Long exposure makes each road into a sleek band of distinct luminous streamlines with a soft corresponding reflection in the dark asphalt. One dramatic junction, slightly right of center and roughly 58% down the final picture. Small architectural and window details along the sides of the luminous roads establish a believable city scale, with strong blue-black shadows. Elegant editorial photography, high contrast, controlled saturation, rich dark ink tones, smooth soft light spill. The brightest detailed activity is concentrated in the middle-low horizontal band, about 35% to 76% down the picture, across most of the width. The TOP THIRD is intentionally very dark almost uniform midnight navy #09101D, with an imperceptible atmospheric fade into the city image and without any bright point. It must support a large white horizontal headline added later. The lower 15% can also fade deep dark. If the generator emits a 3:2 image, compose all crucial detail within the central 75% of height so a centered crop to 2:1 retains the dark top area and both streaks. Frame is entirely edge to edge, no black bars. No actual typography, signs, billboards, logotypes, speech bubbles, circles, punctuation, people, visible vehicles, landmarks, star fields, artificial sky, or lens flare. The scene should be identifiable even highly reduced. Think high-end commissioned architectural night photography, not a futuristic game city.
