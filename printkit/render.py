import io
import os
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from contextlib import closing
from html import escape
from pathlib import Path

from PIL import Image, ImageCms, ImageColor, ImageOps
from pypdf import PdfReader
import pypdfium2 as pdfium

from .blending import blend_layers
from .compositing import effect_passes, image_overlay, ink_overlay, mask_bounds
from .project import ROOT, local_file
from .press import prepare_pdf
from .shapes import shape_svg
from .styles import fill_css, text_transform, transformed_bounds


SRGB = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB"))
SVG = "{http://www.w3.org/2000/svg}"
PT_PER_MM = 72 / 25.4


def renderer():
    if override := os.getenv("PRINTKIT_WEASYPRINT"):
        return [override]
    portable = ROOT / ".printkit-local" / "onedir" / "weasyprint" / "weasyprint.exe"
    if portable.is_file():
        return [str(portable)]
    if executable := shutil.which("weasyprint"):
        return [executable]
    return [sys.executable, "-m", "weasyprint"]


def profile_for(job, proof_path):
    if proof_path is not None:
        path = proof_path.resolve(strict=True)
    elif job.profile == "sRGB" and job.process == "ecosolvent":
        return SRGB, None, "RGB"
    elif job.profile:
        path = local_file(job.folder, job.profile)
    else:
        raise ValueError("Set icc in print.json to the printer's profile. Use --proof PATH for a test profile.")
    profile = ImageCms.getOpenProfile(str(path))
    mode = profile.profile.xcolor_space.strip()
    if mode not in ("RGB", "CMYK") or (job.process == "offset" and mode != "CMYK"):
        raise ValueError(f"Unsupported profile for {job.process}: {mode}. Offset requires CMYK.")
    return profile, path, mode


def srgb_image(path):
    with Image.open(path) as original:
        image = ImageOps.exif_transpose(original)
        profile = image.info.get("icc_profile")
        alpha = image.convert("RGBA").getchannel("A") if "A" in image.getbands() or "transparency" in image.info else None
        if profile:
            source = ImageCms.getOpenProfile(io.BytesIO(profile))
            mode = source.profile.xcolor_space.strip()
            input_mode = "L" if mode == "GRAY" else mode
            if input_mode not in ("L", "RGB", "CMYK"):
                raise ValueError(f"{path.name}: unsupported image profile {mode}.")
            image = ImageCms.profileToProfile(image.convert(input_mode), source, SRGB, outputMode="RGB")
        elif image.mode == "CMYK":
            raise ValueError(f"{path.name}: CMYK source is missing an embedded ICC profile.")
        else:
            image = image.convert("RGB")
        if alpha is not None:
            image.putalpha(alpha)
        return image


def inspect_svg(path):
    root = ET.parse(path).getroot()
    if root.tag != SVG + "svg":
        raise ValueError(f"{path.name}: expected an SVG document.")
    for node in root.iter():
        if node.tag in (SVG + "image", SVG + "text", SVG + "foreignObject"):
            raise ValueError(f"{path.name}: use vector paths for SVG assets and separate layers for text and photos.")
        for name, value in node.attrib.items():
            if name.rsplit("}", 1)[-1] == "href" and not value.startswith("#"):
                raise ValueError(f"{path.name}: SVG assets must be self-contained.")


def preflight(job):
    errors, images, typography, review = [], [], [], []
    for layer in job.layers:
        name = layer["id"]
        x, y, width, height = job.box_mm(layer)
        if layer["type"] == "text":
            size = layer["size"] * job.height / 100
            mask = layer.get("mask")
            visible_box = mask_bounds((x, y, width, height), mask)[0] if mask is not None else (x, y, width, height)
            visible_x, visible_y, visible_w, visible_h = visible_box
            typography.append({
                "layer": name, "font": job.font(layer).name, "align": layer.get("align", "right"),
                "dir": layer.get("dir", "rtl"), "explicit_font": "font" in layer,
                "explicit_align": "align" in layer,
                "size_percent": layer["size"], "font_size_mm": round(size, 2),
                "rotate": layer.get("rotate", 0), "skew_x": layer.get("skew_x", 0),
                "mask": mask.get("shape", "rect") if mask is not None else None,
                "color_overlay": layer.get("overlay"),
            })
            if min(visible_x, visible_y, job.width - visible_x - visible_w,
                   job.height - visible_y - visible_h) < job.safe - 0.001:
                errors.append(f"{name}: text box crosses the safe margin.")
            if height + 0.001 < size * layer.get("line_height", 1.25) * len(layer["text"].split("\n")):
                errors.append(f"{name}: explicit text lines exceed the declared box height.")
            if job.type_review_percent is not None and layer["size"] > job.type_review_percent:
                review.append(f"{name}: type is {layer['size']:g}% of artwork height "
                              f"({size:g} mm nominal). Compare a smaller version at viewing scale.")
            if mask is None and (layer.get("rotate") or layer.get("skew_x")):
                left, top, right, bottom = transformed_bounds((x, y, width, height), layer)
                if min(left, top, job.width - right, job.height - bottom) < job.safe - 0.001:
                    review.append(f"{name}: transformed text box crosses the safe margin. Inspect actual glyphs.")
        if layer["type"] != "image":
            continue
        path = job.asset(layer)
        if path.suffix.lower() == ".svg":
            inspect_svg(path)
            images.append({"layer": name, "source": layer["src"], "type": "vector"})
            continue
        with Image.open(path) as image:
            image = ImageOps.exif_transpose(image)
            px, py = image.size
        fit = layer.get("fit", "cover")
        ppi = (min if fit == "cover" else max)(px * 25.4 / width, py * 25.4 / height)
        images.append({"layer": name, "source": layer["src"], "pixels": [px, py],
                       "effective_ppi": round(ppi, 2)})
        if ppi < job.minimum_ppi:
            errors.append(f"{name}: {ppi:.1f} effective PPI; minimum is {job.minimum_ppi}.")
    if len(typography) > 1 and any(not item["explicit_font"] for item in typography):
        review.append("Text layers without an explicit font use Vazirmatn. Review type choices.")
    if len(typography) > 1 and any(not item["explicit_align"] for item in typography):
        review.append("Text layers without explicit alignment default to right. Review alignment independently of direction.")
    blending = [{"layer": name, "mode": mode, "opacity": opacity}
                for name, (_, opacity, mode) in blend_layers(job.layers).items()]
    return {"trim_mm": [job.width, job.height], "bleed_mm": job.bleed,
            "safe_mm": job.safe, "pdf_scale": job.scale, "images": images,
            "typography": typography, "blend_layers": blending, "design_review": review, "errors": errors}


class Layout:
    def __init__(self, job, staging, profile=None, profile_path=None):
        self.job = job
        self.staging = staging
        self.profile = profile
        self.profile_path = profile_path
        self.blends = blend_layers(job.layers)
        self.transform = None
        if profile is not None:
            self.transform = ImageCms.buildTransform(SRGB, profile, "RGB", "CMYK")
        self.fonts = dict.fromkeys(job.font(layer) for layer in job.layers if layer["type"] == "text")
        self.fonts = {path: f"ArtworkFont{index}" for index, path in enumerate(self.fonts)}

    def ink(self, hex_color):
        if self.transform is None:
            return hex_color
        if hex_color.lower() == "#000000":
            return "device-cmyk(0 0 0 1)"
        pixel = Image.new("RGB", (1, 1), ImageColor.getrgb(hex_color))
        channels = ImageCms.applyTransform(pixel, self.transform).getpixel((0, 0))
        return f"device-cmyk({' '.join(f'{channel / 255:.6f}' for channel in channels)})"

    def mm(self, value):
        return f"{value / self.job.scale:.7f}mm"

    def image(self, layer):
        path = self.job.asset(layer)
        if path.suffix.lower() == ".svg":
            return path
        image = srgb_image(path)
        if "overlay" in layer:
            image = image_overlay(image, layer["overlay"])
        stem = self.staging / layer["id"]
        if self.transform is None:
            image.save(stem.with_suffix(".png"), icc_profile=SRGB.tobytes())
            return stem.with_suffix(".png")
        if image.mode == "RGBA" and image.getchannel("A").getextrema()[0] < 255:
            # WeasyPrint creates the soft mask from this PNG. Press conversion preserves that mask.
            image.save(stem.with_suffix(".png"), icc_profile=SRGB.tobytes())
            return stem.with_suffix(".png")
        cmyk = ImageCms.applyTransform(image.convert("RGB"), self.transform)
        cmyk.save(stem.with_suffix(".jpg"), quality=95, icc_profile=self.profile.tobytes())
        return stem.with_suffix(".jpg")

    def layer_html(self, layer):
        box = self.job.box_mm(layer)
        mask = layer.get("mask")
        opacity = self.blends[layer["id"]][0] if layer["id"] in self.blends else layer.get("opacity", 1)
        if mask is not None:
            parent, child = mask_bounds(box, mask)
            radius = 50 if mask.get("shape", "rect") == "ellipse" else mask.get("radius", 0)
            position = self.position(parent)
            return (f'<div class="layer" style="{position}overflow:hidden;border-radius:{radius}%;opacity:{opacity};">'
                    f'{self.layer_content(layer, child)}</div>')
        if opacity != 1:
            position = self.position(box)
            content = self.layer_content(layer, (0, 0, *box[2:]))
            return f'<div class="layer" style="{position}opacity:{opacity};">{content}</div>'
        return self.layer_content(layer, box)

    def position(self, box):
        x, y, width, height = map(self.mm, box)
        return f"left:{x};top:{y};width:{width};height:{height};"

    def layer_content(self, layer, box):
        style = self.position(box)
        kind = layer["type"]
        if kind == "text":
            font_mm = layer["size"] * self.job.height / 100
            size = self.mm(font_mm)
            direction = layer.get("dir", "rtl")
            align = layer.get("align", "right")
            weight = layer.get("weight", 400)
            spacing = layer.get("line_height", 1.25)
            family = self.fonts[self.job.font(layer)]
            style += f"font-family:{family};"
            css_weight = round(weight / 100) * 100
            style += f"font-size:{size};font-weight:{css_weight};font-variation-settings:'wght' {weight};line-height:{spacing};"
            style += f"text-align:{align};"
            text = escape(layer["text"])
            passes = []
            decoration = ""
            for effect in layer.get("effects", []):
                if effect["type"] in ("underline", "overline"):
                    decoration = f"text-decoration: {effect['type']} {self.ink(effect['color'])};"
                for dx, dy, effect_color in effect_passes(effect):
                    shift = text_transform(layer, self.mm(dx * font_mm / 100), self.mm(dy * font_mm / 100))
                    passes.append(f'<div class="layer text" dir="{direction}" style="{style}{shift}color:{self.ink(effect_color)};">{text}</div>')
            color = ink_overlay(layer["color"], layer["overlay"]) if "overlay" in layer else layer["color"]
            face = f'{style}{decoration}{text_transform(layer)}color:{self.ink(color)};'
            passes.append(f'<div class="layer text" dir="{direction}" style="{face}">{text}</div>')
            return "\n".join(passes)
        if kind == "image":
            path = self.image(layer)
            fit = layer.get("fit", "cover")
            return f'<img class="layer" src="{escape(path.as_uri())}" style="{style}object-fit:{fit};" alt="">'
        if kind == "polygon":
            points = " ".join(f"{x},{y}" for x, y in layer["points"])
            return (f'<svg class="layer" style="{style}" viewBox="0 0 100 100" preserveAspectRatio="none">'
                    f'<polygon points="{points}" fill="{layer["color"]}"/></svg>')
        if kind == "shape":
            return shape_svg(layer, style)
        style += f"background:{fill_css(layer.get('fill', layer.get('color')), self.ink)};"
        if kind == "ellipse":
            style += "border-radius:50%;"
        elif radius := layer.get("radius"):
            style += f"border-radius:{radius}%;"
        return f'<div class="layer" style="{style}"></div>'

    def html(self):
        job = self.job
        profile = ""
        if self.profile_path:
            profile = (f'@color-profile device-cmyk {{components: cyan, magenta, yellow, black;'
                       f'src:url("{self.profile_path.as_uri()}");}}')
        faces = "\n".join(
            f'@font-face {{font-family:{family};src:url("{path.as_uri()}");}}'
            for path, family in self.fonts.items()
        )
        width, height, bleed = map(self.mm, [job.width, job.height, job.bleed])
        layers = "\n".join(self.layer_html(layer) for layer in job.layers)
        return f"""<!doctype html>
<html lang="fa"><head><meta charset="utf-8"><title>{escape(job.folder.name)}</title>
<style>
{profile}
{faces}
@page {{size:{width} {height}; margin:0; bleed:{bleed}; background:{fill_css(job.design["background"], self.ink)};}}
body {{margin:0;}}
.layer {{position:absolute;display:block;}}
.text {{white-space:pre-wrap;}}
</style></head><body>
{layers}
</body></html>"""


def build_pdf(layout, output, press=False):
    source = layout.staging / "layout.html"
    source.write_text(layout.html(), encoding="utf-8")
    command = renderer() + ["--encoding", "utf-8", "--allowed-protocols", "file,data"]
    if press:
        command += ["--pdf-variant", "pdf/x-4", "--output-intent", "device-cmyk"]
    result = subprocess.run(command + [str(source), str(output)], capture_output=True,
                            encoding="utf-8", errors="replace", timeout=180)
    messages = result.stderr.strip()
    if result.returncode or "ERROR:" in messages:
        raise RuntimeError(f"WeasyPrint failed. {messages}")
    # WeasyPrint caps BleedBox at ten points while painting the entire MediaBox.
    extend_bleed = layout.job.bleed / layout.job.scale * PT_PER_MM > 10
    if press or extend_bleed or layout.blends:
        prepare_pdf(output, extend_bleed, layout.transform, layout.blends)
    return messages


def verify_pdf(path, job, press_profile=None):
    with path.open("rb") as stream:
        document = PdfReader(stream)
        if len(document.pages) != 1:
            raise ValueError("Expected exactly one PDF page.")
        page = document.pages[0]
        scale = job.scale / PT_PER_MM
        measurements = {}
        for label, box, extra in (("trim", page.trimbox, 0), ("bleed", page.bleedbox, job.bleed),
                                  ("media", page.mediabox, job.bleed)):
            size = [float(box.width) * scale, float(box.height) * scale]
            if any(abs(actual - expected - 2 * extra) > 0.05
                   for actual, expected in zip(size, (job.width, job.height))):
                raise ValueError(f"PDF {label} box is incorrect: {size}.")
            measurements[f"{label}_mm"] = [round(value, 3) for value in size]
        fonts = page["/Resources"]["/Font"] if "/Font" in page["/Resources"] else {}
        for font in fonts.values():
            info = font.get_object()
            if "/DescendantFonts" in info:
                info = info["/DescendantFonts"][0].get_object()
            descriptor = info.get("/FontDescriptor")
            descriptor = descriptor.get_object() if descriptor else {}
            if not any(key in descriptor for key in ("/FontFile", "/FontFile2", "/FontFile3")):
                raise ValueError("PDF contains a font without an embedded font program.")
        if any(layer["type"] == "text" for layer in job.layers) and not fonts:
            raise ValueError("No embedded text fonts were found.")
        measurements["embedded_font_count"] = len(fonts)
        if press_profile is not None:
            intent = document.root_object["/OutputIntents"][0].get_object()
            profile = intent["/DestOutputProfile"]
            if (intent["/S"] != "/GTS_PDFX" or profile["/N"] != 4
                    or profile.get_data() != press_profile.read_bytes()):
                raise ValueError("PDF/X output intent does not match the CMYK profile.")
            marker = document.root_object["/Metadata"].get_data()
            if b"PDF/X-4" not in marker:
                raise ValueError("PDF/X-4 metadata is missing.")
            measurements["variant"] = "PDF/X-4"
            measurements["icc"] = str(intent["/OutputConditionIdentifier"])
        resources = page["/Resources"]
        if any(layer.get("blend_mode", "normal") != "normal" for layer in job.layers):
            states = resources["/ExtGState"]
            measurements["blend_modes"] = [
                str(states[args[0]]["/BM"]).removeprefix("/")
                for args, operator in page.get_contents().operations
                if operator == b"gs" and str(args[0]).startswith("/PrintKitBlend")
            ]
            if len(measurements["blend_modes"]) != len(blend_layers(job.layers)):
                raise ValueError("A requested layer blend mode is missing from the PDF.")
        xobjects = resources["/XObject"] if "/XObject" in resources else {}
        measurements["raster_color_spaces"] = [
            str(item.get_object().get("/ColorSpace"))
            for item in xobjects.values()
            if item.get_object().get("/Subtype") == "/Image"
        ]
        return measurements


def rasterize(path, pixels_per_point):
    with pdfium.PdfDocument(path) as document:
        with closing(document[0]) as page:
            with closing(page.render(scale=pixels_per_point)) as bitmap:
                return bitmap.to_pil().convert("RGB")


def write_tiff(pdf, output, job, profile, mode, ppi):
    size = tuple(round((edge + 2 * job.bleed) * ppi / 25.4)
                 for edge in (job.width, job.height))
    if min(size) < 1:
        raise ValueError("The requested TIFF resolution produces an empty image.")
    if size[0] * size[1] > 150_000_000:
        raise ValueError(f"TIFF needs {size[0]}×{size[1]} pixels. Use a RIP PDF or tiling for this memory budget.")
    image = rasterize(pdf, job.scale * ppi / 72)
    if image.size != size:
        # PDFium rounds right and bottom up; crop that extra edge without resampling.
        image = image.crop((0, 0, *size))
    image = ImageCms.profileToProfile(image, SRGB, profile, outputMode=mode)
    image.save(output, compression="tiff_lzw", dpi=(ppi, ppi), icc_profile=profile.tobytes())
    with Image.open(output) as check:
        if (check.size != size or check.mode != mode or check.info.get("icc_profile") != profile.tobytes()
                or any(abs(axis - ppi) > 0.01 for axis in check.info["dpi"])):
            raise ValueError("TIFF verification failed.")
    return {"pixels": list(size), "ppi": ppi, "mode": mode,
            "icc": ImageCms.getProfileDescription(profile).strip()}
