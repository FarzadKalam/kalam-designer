# ساخت پرداخت نرم‌تر F01

روش: ابزار داخلی image_gen، حالت ویرایش تصویر با دو مرجع. این خروجی یک رندر تصویری برای بررسی پرداخت براق است؛ فایل مادر وکتور F01 تغییر نکرده است.

مرجع فرم: PNG نشان تخت F01 از بستهٔ نهایی.

مرجع سبک: لوگوی قبلی تازه سیستم در research/existing-logo.png.

## دستور ساخت رندر

Edit / premium app-icon material render. Image 1 is the EXACT approved F01 symbol to preserve. Image 2 is ONLY the older brand icon's restrained glossy rose/red material and white tile style reference; do NOT use its T/S lettering. Produce ONE polished square app icon, front-on orthographic, high resolution. Reproduce the three distinct curved arrow blades of image 1, in EXACTLY the same silhouettes, rotations, spacing, sharp tapered inward-facing tips, central negative space and proportions; do not change the mark into another swirl or round off the arrow tips. Place it centered on a premium gently rounded white-to-cool-white ceramic square app tile. Logo occupies roughly 70% of icon width. Mild 2.5D depth, glossy lacquer rose-pink #F82377 with coral-pink highlights and deep raspberry shading inspired by image 2, finely beveled edges, restrained soft contact shadow. CRITICAL shading art direction: the inward arrow tips should read like the ends of folded ribbons, with soft tapered occlusion shading flowing BACK from each tip along the curvature of its OWN arrow body, integrated naturally in the material; no broad dark painted stripes, no tubes, no outlined grooves. Keep front faces broad, smooth and refined. Light subtly gathers around the central negative space and softly reflects onto the three inner edges, but there is NO drawn sparkle symbol, NO star, NO cross, NO standalone central ornament, and no corner sparkle. Use a very delicate physically plausible soft central bloom only. One coherent studio lighting setup, subtle specular highlights without a large hard white windshield-like gloss band. Tasteful app-store-quality craft similar to the older icon, modest relief, no chunky plastic extrusion, no doubled or serrated tips. No text or extra logos, no mockup phone, no surrounding scene. Fill the image with the single tile, keep a narrow clean margin. This is a style correction, not a redesign of the symbol.

## دستور استخراج زمینه

Background extraction ONLY. This is the finished approved-for-preview artwork and every visual feature must remain unchanged: keep the entire rounded WHITE tile, its cool-white rim, pink three-arrow emblem, precise silhouettes and spacing, highlights, material, soft shadows and tiny lighting details EXACTLY as in the input. Remove ONLY the near-black background pixels OUTSIDE the rounded white tile and make that exterior genuinely transparent alpha. Do not remove white from inside the tile or from the negative space of the pink mark. Preserve all soft translucent edge pixels and the complete tile; do not crop it, do not resize or reposition any content, no new marks or text, no stars, no color shifts, no redesign. Output a single square RGBA PNG with transparent corners outside the tile.

عبارت approved-for-preview در دستور دوم صرفاً برای قفل کردن ظاهر ورودی در مرحلهٔ حذف زمینه به کار رفته است؛ تأیید این پرداخت جدید از طرف کارفرما هنوز دریافت نشده است.
