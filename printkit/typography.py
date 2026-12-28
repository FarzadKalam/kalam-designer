import json


BUNDLED_FONTS = {
    "Vazirmatn.ttf": ("وزیرمتن", "متن و اطلاعات"),
    "Estedad.ttf": ("استعداد", "تیتر و متن"),
    "NotoNaskhArabic.ttf": ("نسخ نوتو", "تیتر فرهنگی و متن خطی"),
}


def available_fonts(font_root, include_latin=False):
    for filename, (name, use) in BUNDLED_FONTS.items():
        if (font_root / filename).is_file():
            yield {"name": name, "font": f"bundled/{filename}", "use": use,
                   "license": "SIL OFL 1.1", "source": "bundled"}

    manifest = font_root / "local" / "manifest.json"
    if not manifest.is_file():
        return
    data = json.loads(manifest.read_text(encoding="utf-8-sig"))
    for entry in data["fonts"]:
        if not (entry["supports_persian_letters"] or include_latin):
            continue
        font = entry["font_reference"]
        path = (font_root / font).resolve()
        if path.is_relative_to((font_root / "local").resolve()) and path.is_file():
            yield {
                "name": entry["name"], "font": font,
                "use": entry["suggested_use"], "license": entry["license"]["status"],
                "source": "kalam" if entry["source_from_kalam_kit"] else "local",
            }
