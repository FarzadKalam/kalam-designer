import json
import math
import re
from pathlib import Path

from .shapes import PATHS
from .starters import STARTERS
from .styles import BLEND_MODES
from .typography import BUNDLED_FONTS


ROOT = Path(__file__).resolve().parents[1]
FONT_ROOT = Path(__file__).resolve().parent / "assets" / "fonts"
COLOR = re.compile(r"#[0-9a-fA-F]{6}")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
PRESETS = {
    "poster": (297, 420, 3, 7, 300, "offset"),
    "flyer": (148, 210, 3, 5, 300, "offset"),
    "banner": (2000, 1000, 0, 40, 100, "ecosolvent"),
    "billboard": (6000, 3000, 0, 150, 30, "ecosolvent"),
}


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def number(value, label, minimum=None):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError(f"{label} must be a finite number.")
    if minimum is not None and value < minimum:
        raise ValueError(f"{label} must be at least {minimum}.")
    return value


def color(value):
    if not isinstance(value, str) or not COLOR.fullmatch(value):
        raise ValueError(f"Expected #RRGGBB, got {value!r}.")
    return value


def bounded(value, label, minimum, maximum):
    value = number(value, label, minimum)
    if value > maximum:
        raise ValueError(f"{label} must be no greater than {maximum}.")
    return value


def rectangle(values):
    if not isinstance(values, list) or len(values) != 4:
        raise ValueError("A box needs four values [x, y, width, height].")
    x, y, width, height = (number(value, "box coordinate") for value in values)
    if min(width, height) <= 0:
        raise ValueError("Box dimensions must be positive.")
    return x, y, width, height


def point(values, label):
    if not isinstance(values, list) or len(values) != 2:
        raise ValueError(f"{label} needs two coordinates.")
    return tuple(number(value, label) for value in values)


def paint(value):
    if isinstance(value, str):
        color(value)
        return
    if not isinstance(value, dict) or value.get("type") not in ("linear", "radial"):
        raise ValueError("Use a hex color or a linear/radial gradient.")
    stops = value["stops"]
    if not isinstance(stops, list) or len(stops) < 2:
        raise ValueError("A gradient needs at least two stops.")
    previous = -1
    for stop in stops:
        if not isinstance(stop, list) or len(stop) not in (2, 3):
            raise ValueError("A gradient stop needs [position, color] or [position, color, opacity].")
        position, ink = stop[:2]
        position = number(position, "gradient stop", 0)
        if position <= previous or position > 100:
            raise ValueError("Gradient stops must increase from 0 to 100.")
        previous = position
        color(ink)
        if len(stop) == 3:
            bounded(stop[2], "gradient stop opacity", 0, 1)
    if value["type"] == "linear":
        number(value.get("angle", 90), "gradient angle")
    else:
        x, y = point(value.get("center", [50, 50]), "radial center")
        if min(x, y) < 0 or max(x, y) > 100:
            raise ValueError("Radial gradient center must be inside the layer.")


def local_file(folder, name):
    if not isinstance(name, str):
        raise ValueError("File paths must be strings relative to the job.")
    path = (folder / name).resolve()
    if not path.is_relative_to(folder) or not path.is_file():
        raise ValueError(f"File is missing or outside the job: {name}")
    return path


def starter(format_name):
    return STARTERS[format_name]()


def create_job(brand, name, format_name):
    if not SLUG.fullmatch(brand) or not SLUG.fullmatch(name):
        raise ValueError("Brand and job names need lowercase ASCII slugs, such as my-brand.")
    folder = ROOT / "projects" / brand / "print" / name
    folder.mkdir(parents=True, exist_ok=False)
    for directory in ("assets", "research", "previews", "final"):
        (folder / directory).mkdir()
    width, height, bleed, safe, ppi, process = PRESETS[format_name]
    settings = {
        "format": format_name, "process": process, "trim_mm": [width, height],
        "bleed_mm": bleed, "safe_mm": safe, "minimum_image_ppi": ppi,
        "tiff_ppi": ppi if process == "ecosolvent" else None,
        "pdf_scale": 10 if format_name == "billboard" else 1,
        "icc": None,
    }
    write_json(folder / "print.json", settings)
    write_json(folder / "design.json", starter(format_name))
    return folder


class Job:
    def __init__(self, folder):
        self.folder = folder.resolve()
        self.design = self.read("design.json")
        self.settings = self.read("print.json")
        self.width, self.height = (
            number(value, "trim_mm", 1) for value in self.settings["trim_mm"]
        )
        self.bleed = number(self.settings["bleed_mm"], "bleed_mm", 0)
        self.safe = number(self.settings["safe_mm"], "safe_mm", 0)
        self.minimum_ppi = number(self.settings["minimum_image_ppi"], "minimum_image_ppi", 1)
        self.scale = number(self.settings.get("pdf_scale", 1), "pdf_scale", 1)
        threshold = self.settings.get("type_review_percent", 18 if self.settings.get("format") == "billboard" else None)
        self.type_review_percent = None if threshold is None else bounded(threshold, "type_review_percent", 1, 100)
        if 2 * self.safe >= min(self.width, self.height):
            raise ValueError("The safe margins leave no room for artwork.")
        if (max(self.width, self.height) + 2 * self.bleed) / self.scale > 5080:
            raise ValueError("The PDF sheet exceeds 5080 mm. Increase pdf_scale.")
        self.process = self.settings["process"]
        if self.process not in ("offset", "ecosolvent"):
            raise ValueError("Use offset or ecosolvent for process.")
        self.profile = self.settings.get("icc")
        paint(self.design["background"])
        self.layers = self.design["layers"]
        if not isinstance(self.layers, list):
            raise ValueError("layers must be a list.")
        seen = set()
        for layer in self.layers:
            name = layer["id"]
            if not isinstance(name, str) or not SLUG.fullmatch(name) or name in seen:
                raise ValueError(f"Layer IDs must be unique lowercase ASCII slugs: {name}")
            seen.add(name)
            rectangle(layer["box"])
            bounded(layer.get("opacity", 1), f"{name} opacity", 0, 1)
            if layer.get("blend_mode", "normal") not in BLEND_MODES:
                raise ValueError(f"{name}: unknown blend mode.")
            kind = layer["type"]
            if kind in ("text", "image"):
                self.validate_compositing(layer)
            elif "mask" in layer or "overlay" in layer:
                raise ValueError(f"{name}: mask and overlay apply to text and image layers.")
            if kind == "text":
                self.validate_text(layer)
            elif kind == "shape":
                self.validate_shape(layer)
            elif kind in ("rect", "ellipse"):
                paint(layer.get("fill", layer.get("color")))
                radius = number(layer.get("radius", 0), f"{name} corner radius", 0)
                if radius > 50:
                    raise ValueError(f"{name}: corner radius cannot exceed 50%.")
            elif kind == "polygon":
                color(layer["color"])
                vertices = [point(vertex, name) for vertex in layer["points"]]
                if len(vertices) < 3 or any(not 0 <= coordinate <= 100 for vertex in vertices for coordinate in vertex):
                    raise ValueError(f"{name}: a polygon needs 3+ points within 0–100.")
            elif kind == "image":
                path = self.asset(layer)
                if layer.get("fit", "cover") not in ("cover", "contain"):
                    raise ValueError(f"{name}: use cover or contain for fit.")
                if "overlay" in layer and path.suffix.lower() == ".svg":
                    raise ValueError(f"{name}: color overlays apply to raster images. Edit the SVG fill for a vector asset.")
            else:
                raise ValueError(f"{name}: unknown layer type {kind!r}.")

    def read(self, name):
        with (self.folder / name).open(encoding="utf-8-sig") as stream:
            value = json.load(stream)
        if not isinstance(value, dict):
            raise ValueError(f"{name} needs a JSON object.")
        return value

    def asset(self, layer):
        path = local_file(self.folder, layer["src"])
        if not path.is_relative_to((self.folder / "assets").resolve()):
            raise ValueError(f"{layer['id']}: keep artwork inside assets/.")
        return path

    def box_mm(self, layer):
        x, y, width, height = rectangle(layer["box"])
        return (x * self.width / 100, y * self.height / 100,
                width * self.width / 100, height * self.height / 100)

    @staticmethod
    def validate_compositing(layer):
        name = layer["id"]
        if "overlay" in layer:
            overlay = layer["overlay"]
            color(overlay["color"])
            bounded(overlay["opacity"], f"{name} overlay opacity", 0, 1)
        if "mask" in layer:
            mask = layer["mask"]
            if mask.get("shape", "rect") not in ("rect", "ellipse"):
                raise ValueError(f"{name}: mask shape must be rect or ellipse.")
            x, y, width, height = rectangle(mask.get("box", [0, 0, 100, 100]))
            if min(x, y) < 0 or max(x + width, y + height) > 100:
                raise ValueError(f"{name}: mask coordinates must stay within the layer.")
            bounded(mask.get("radius", 0), f"{name} mask corner radius", 0, 50)

    def font(self, layer):
        name = layer.get("font")
        if name is None:
            return FONT_ROOT / "Vazirmatn.ttf"
        if isinstance(name, str) and name.startswith("local/"):
            path = local_file(FONT_ROOT / "local", name.removeprefix("local/"))
        elif isinstance(name, str) and name.startswith("bundled/"):
            filename = name.removeprefix("bundled/")
            if filename not in BUNDLED_FONTS:
                raise ValueError(f"{layer['id']}: unknown bundled font {filename!r}.")
            path = local_file(FONT_ROOT, filename)
        else:
            path = self.asset({"id": layer["id"], "src": name})
        if path.suffix.lower() not in (".ttf", ".otf", ".woff", ".woff2"):
            raise ValueError(f"{layer['id']}: use a TTF, OTF, WOFF or WOFF2 font for rendering.")
        return path

    def validate_text(self, layer):
        name = layer["id"]
        if not isinstance(layer["text"], str) or not layer["text"].strip():
            raise ValueError(f"{name}: enter text.")
        for key, valid, default in (
            ("align", ("left", "center", "right"), "right"),
            ("dir", ("rtl", "ltr"), "rtl"),
        ):
            if layer.get(key, default) not in valid:
                raise ValueError(f"{name}: invalid {key}.")
        color(layer["color"])
        bounded(layer.get("rotate", 0), f"{name} rotation", -180, 180)
        bounded(layer.get("skew_x", 0), f"{name} horizontal skew", -60, 60)
        weight = number(layer.get("weight", 400), f"{name} weight", 100)
        if weight > 900:
            raise ValueError(f"{name}: font weight must be 100–900.")
        number(layer["size"], f"{name} size", 0.1)
        number(layer.get("line_height", 1.25), f"{name} line height", 0.5)
        self.font(layer)
        for effect in layer.get("effects", []):
            color(effect["color"])
            kind = effect["type"]
            if kind in ("shadow", "extrude", "echo"):
                point(effect["offset"], f"{name} effect offset")
                if kind == "extrude" and "far_color" in effect:
                    color(effect["far_color"])
                steps = effect.get("steps", 8 if kind == "extrude" else 3)
                if kind in ("extrude", "echo") and (type(steps) is not int or not 2 <= steps <= 24):
                    raise ValueError(f"{name}: {kind} steps must be an integer from 2 to 24.")
            elif kind == "outline":
                width = number(effect["width"], f"{name} outline width", 0.1)
                if width > 8:
                    raise ValueError(f"{name}: outline width cannot exceed 8% of the font size.")
            elif kind == "bevel":
                color(effect["highlight"])
                bounded(effect["width"], f"{name} bevel width", 0.1, 8)
                number(effect.get("angle", -135), f"{name} bevel light angle")
            elif kind not in ("underline", "overline"):
                raise ValueError(f"{name}: unsupported text effect {kind!r}.")

    @staticmethod
    def validate_shape(layer):
        name, shape = layer["id"], layer["shape"]
        if shape not in PATHS and shape != "burst":
            raise ValueError(f"{name}: unknown shape {shape!r}.")
        if layer.get("material", "flat") not in ("flat", "glass", "clay", "pop"):
            raise ValueError(f"{name}: unknown shape material.")
        if layer.get("fit", "contain") not in ("contain", "stretch"):
            raise ValueError(f"{name}: use contain or stretch for shape fit.")
        color(layer["color"])
        color(layer.get("accent", "#FFFFFF"))
        bounded(layer.get("opacity", 1), f"{name} opacity", 0, 1)
        if "stroke" in layer:
            stroke = layer["stroke"]
            color(stroke["color"])
            bounded(stroke["width"], f"{name} stroke width", 0.1, 6)
            bounded(stroke.get("opacity", 1), f"{name} stroke opacity", 0, 1)
        if shape == "burst":
            spikes = layer.get("spikes", 12)
            if type(spikes) is not int or not 5 <= spikes <= 32:
                raise ValueError(f"{name}: use 5–32 integer spikes.")
            bounded(layer.get("depth", 0.28), f"{name} burst depth", 0.05, 0.85)
