import math
from html import escape


PATHS = {
    "arch": "M0 100V52C0 23 22 0 50 0S100 23 100 52V100Z",
    "ticket": "M0 0H100V28Q79 50 100 72V100H0V72Q21 50 0 28Z",
    "ribbon": "M8 0H100L92 100H0Z",
    "speech": "M12 1H88Q99 1 99 12V65Q99 76 88 76H35L18 99V76H12Q1 76 1 65V12Q1 1 12 1Z",
    "blob": "M9 15C22 0 68 -1 91 14S99 52 96 76C89 100 58 100 32 96S-3 68 3 42C4 32 4 22 9 15Z",
    "pill": "M24 0H76C89 0 100 22 100 50S89 100 76 100H24C11 100 0 78 0 50S11 0 24 0Z",
}
ASPECT_RATIOS = {"arch": 0.8, "ticket": 1.4, "ribbon": 2.4, "speech": 1.45, "pill": 2.4}


def burst_path(spikes, depth):
    points = []
    for index in range(2 * spikes):
        angle = index * math.pi / spikes - math.pi / 2
        radius = 48 * (1 if index % 2 == 0 else 1 - depth)
        points.append(f"{50 + radius * math.cos(angle):.4f} {50 + radius * math.sin(angle):.4f}")
    return f"M{'L'.join(points)}Z"


def shape_svg(layer, position):
    name = layer["shape"]
    ink = layer["color"]
    accent = layer.get("accent", "#FFFFFF")
    material = layer.get("material", "flat")
    path = burst_path(layer.get("spikes", 12), layer.get("depth", 0.28)) if name == "burst" else PATHS[name]
    gradient_id = f'printkit-fill-{layer["id"]}'
    aspect = ASPECT_RATIOS.get(name, 1)
    fit = "none" if layer.get("fit", "contain") == "stretch" else "xMidYMid meet"
    gradient = ""
    shifted = ""
    stroke = layer.get("stroke")
    fill = ink
    if material == "glass":
        gradient = (f'<linearGradient id="{gradient_id}" x1="0" y1="0" x2="1" y2="1">'
                    f'<stop stop-color="{accent}" stop-opacity=".46"/>'
                    f'<stop offset=".42" stop-color="{ink}" stop-opacity=".36"/>'
                    f'<stop offset="1" stop-color="{ink}" stop-opacity=".19"/></linearGradient>')
        fill = f"url(#{gradient_id})"
        stroke = stroke or {"color": accent, "width": 0.7, "opacity": 0.72}
    elif material == "clay":
        gradient = (f'<radialGradient id="{gradient_id}" cx=".26" cy=".16" r=".86">'
                    f'<stop stop-color="{accent}"/><stop offset=".44" stop-color="{ink}"/>'
                    f'<stop offset="1" stop-color="{ink}" stop-opacity=".78"/></radialGradient>')
        fill = f"url(#{gradient_id})"
        shifted = f'<path d="{path}" transform="translate(3 4)" fill="{ink}" opacity=".46"/>'
    elif material == "pop":
        stroke = stroke or {"color": "#191A1F", "width": 2}
        shifted = f'<path d="{path}" transform="translate(4 4)" fill="{accent}" stroke="{stroke["color"]}" stroke-width="{stroke["width"]}"/>'
    stroke_attributes = ""
    if stroke:
        stroke_attributes = (
            f' stroke="{stroke["color"]}" stroke-width="{stroke["width"]}"'
            f' stroke-opacity="{stroke.get("opacity", 1)}" stroke-linejoin="round"'
        )
    return (f'<svg class="layer" style="{escape(position)}overflow:hidden;" '
            f'viewBox="{-5 * aspect:g} -5 {114 * aspect:g} 114" preserveAspectRatio="{fit}">'
            f'<defs>{gradient}</defs><g transform="scale({aspect:g} 1)">{shifted}'
            f'<path d="{path}" fill="{fill}"{stroke_attributes}/></g></svg>')
