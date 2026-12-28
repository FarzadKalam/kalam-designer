import math


BLEND_MODES = {
    "normal": "Normal",
    "multiply": "Multiply",
    "screen": "Screen",
    "overlay": "Overlay",
    "soft-light": "SoftLight",
    "hard-light": "HardLight",
    "darken": "Darken",
    "lighten": "Lighten",
    "difference": "Difference",
    "exclusion": "Exclusion",
    "color-dodge": "ColorDodge",
    "color-burn": "ColorBurn",
}


def fill_css(fill, ink):
    if isinstance(fill, str):
        return ink(fill)
    stops = []
    for position, color, *opacity in fill["stops"]:
        if opacity:
            red, green, blue = (int(color[index:index + 2], 16) for index in (1, 3, 5))
            color = f"rgba({red}, {green}, {blue}, {opacity[0]})"
        stops.append(f"{color} {position}%")
    stops = ", ".join(stops)
    if fill["type"] == "linear":
        return f"linear-gradient({fill.get('angle', 90)}deg, {stops})"
    x, y = fill.get("center", [50, 50])
    return f"radial-gradient(ellipse at {x}% {y}%, {stops})"


def text_offsets(effect):
    """Yield the back-to-front vector text passes for a geometric effect."""
    kind = effect["type"]
    if kind == "shadow":
        yield tuple(effect["offset"])
    elif kind in ("extrude", "echo"):
        x, y = effect["offset"]
        steps = effect.get("steps", 8 if kind == "extrude" else 3)
        divisor = steps if kind == "extrude" else 1
        for step in range(steps, 0, -1):
            yield x * step / divisor, y * step / divisor
    elif kind == "outline":
        width = effect["width"]
        for step in range(16):
            angle = step * math.tau / 16
            yield width * math.cos(angle), width * math.sin(angle)


def text_transform(layer, translate_x=0, translate_y=0):
    rotate = layer.get("rotate", 0)
    skew = layer.get("skew_x", 0)
    if not (rotate or skew or translate_x or translate_y):
        return ""
    return f"transform:translate({translate_x},{translate_y}) rotate({rotate}deg) skewX({skew}deg);"


def transformed_bounds(box, layer):
    x, y, width, height = box
    angle = math.radians(layer.get("rotate", 0))
    skew = math.tan(math.radians(layer.get("skew_x", 0)))
    cosine, sine = math.cos(angle), math.sin(angle)
    center_x, center_y = x + width / 2, y + height / 2
    points = []
    for dx in (-width / 2, width / 2):
        for dy in (-height / 2, height / 2):
            moved_x = dx + dy * skew
            points.append((center_x + moved_x * cosine - dy * sine,
                           center_y + moved_x * sine + dy * cosine))
    xs, ys = zip(*points)
    return min(xs), min(ys), max(xs), max(ys)
