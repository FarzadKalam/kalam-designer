import math

from PIL import Image, ImageColor

from .styles import text_offsets


def ink_overlay(color, overlay):
    opacity = overlay["opacity"]
    base = ImageColor.getrgb(color)
    tint = ImageColor.getrgb(overlay["color"])
    channels = (round(before * (1 - opacity) + after * opacity) for before, after in zip(base, tint))
    return "#" + "".join(f"{channel:02x}" for channel in channels)


def image_overlay(image, overlay):
    tint = Image.new("RGB", image.size, overlay["color"])
    blended = Image.blend(image.convert("RGB"), tint, overlay["opacity"])
    if image.mode == "RGBA":
        blended.putalpha(image.getchannel("A"))
    return blended


def mask_bounds(box, mask):
    x, y, width, height = box
    mx, my, mw, mh = mask.get("box", [0, 0, 100, 100])
    left = width * mx / 100
    top = height * my / 100
    return (x + left, y + top, width * mw / 100, height * mh / 100), (-left, -top, width, height)


def effect_passes(effect):
    kind = effect["type"]
    near = effect["color"]
    if kind == "bevel":
        angle = math.radians(effect.get("angle", -135))
        dx = math.cos(angle) * effect["width"]
        dy = math.sin(angle) * effect["width"]
        for scale in (1, 0.5):
            yield -scale * dx, -scale * dy, near
            yield scale * dx, scale * dy, effect["highlight"]
        return
    offsets = list(text_offsets(effect))
    far = effect.get("far_color")
    for index, (dx, dy) in enumerate(offsets):
        ink = near
        if kind == "extrude" and far:
            ink = ink_overlay(near, {"color": far, "opacity": 1 - index / (len(offsets) - 1)})
        yield dx, dy, ink
