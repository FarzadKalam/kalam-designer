def text(name, copy, box, size, color, weight, align, font):
    return {
        "id": name, "type": "text", "text": copy, "box": box, "size": size,
        "color": color, "weight": weight, "dir": "rtl", "align": align, "font": font,
    }


def block(name, box, color):
    return {"id": name, "type": "rect", "box": box, "color": color}


ESTEDAD = "bundled/Estedad.ttf"
NASKH = "bundled/NotoNaskhArabic.ttf"
VAZIR = "bundled/Vazirmatn.ttf"


def poster():
    paper, ink, red = "#F2EADD", "#28211B", "#B24032"
    return {"background": paper, "layers": [
        text("label", "عنوان برنامه", [8, 6, 84, 6], 3.4, red, 660, "center", ESTEDAD),
        text("headline", "تیتر اصلی", [8, 14, 84, 16], 11.5, ink, 650, "center", NASKH),
        block("art-space", [0, 34, 100, 41], ink),
        block("footer-rule", [8, 81, 84, 0.2], red),
        text("date", "زمان برنامه", [8, 84, 38, 7], 3.6, red, 650, "left", ESTEDAD),
        text("venue", "محل برگزاری", [54, 84, 38, 7], 3.6, ink, 500, "right", ESTEDAD),
    ]}


def flyer():
    paper, ink, green = "#E9EDDB", "#142927", "#B5C981"
    return {"background": paper, "layers": [
        block("art-space", [8, 7, 84, 33], green),
        text("headline", "خدمت یا پیشنهاد اصلی", [8, 45, 84, 13], 6.5, ink, 820, "right", ESTEDAD),
        text("detail", "توضیح کوتاه دربارهٔ پیشنهاد", [8, 59, 84, 9], 3.6, ink, 500, "right", VAZIR),
        block("contact-band", [0, 77, 100, 23], ink),
        text("contact", "راه ارتباطی", [8, 82, 84, 9], 4.2, paper, 700, "center", VAZIR),
    ]}


def banner():
    ink, warm, white = "#20232D", "#DC854E", "#FFF3E5"
    return {"background": ink, "layers": [
        block("art-space", [49, 0, 51, 100], warm),
        text("business-name", "نام کسب‌وکار", [5, 22, 39, 23], 15, white, 820, "center", ESTEDAD),
        text("business-category", "نوع کسب‌وکار یا خدمت اصلی", [5, 47, 39, 15], 8.4, warm, 780, "center", ESTEDAD),
        text("detail", "پیام کوتاه یا نشانی", [5, 76, 39, 11], 5, white, 500, "center", VAZIR),
    ]}


def billboard():
    ink, acid, white = "#112928", "#D9E783", "#FCFBEC"
    return {"background": ink, "layers": [
        block("art-space", [0, 0, 47, 75], "#295451"),
        text("headline", "پیام اصلی", [50, 25, 44, 25], 17, white, 860, "right", ESTEDAD),
        block("brand-band", [0, 75, 100, 25], acid),
        text("business-name", "نام کسب‌وکار", [52, 78, 42, 10], 7.5, ink, 830, "right", ESTEDAD),
        text("business-category", "نوع کسب‌وکار", [52, 88, 42, 7], 5, ink, 750, "right", ESTEDAD),
        text("contact", "نشانی یا راه ارتباطی", [6, 85, 38, 9], 5, ink, 550, "left", VAZIR),
    ]}


STARTERS = {"poster": poster, "flyer": flyer, "banner": banner, "billboard": billboard}
