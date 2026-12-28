from PIL import Image, ImageCms
from pypdf import PdfWriter
from pypdf.generic import ArrayObject, ContentStream, FloatObject, NameObject

from .blending import apply_blends


class PressColors:
    def __init__(self, writer, transform):
        self.writer = writer
        self.transform = transform
        self.seen = set()

    def channels(self, rgb):
        pixel = Image.new("RGB", (1, 1), tuple(round(255 * min(1, max(0, float(v)))) for v in rgb))
        cmyk = ImageCms.applyTransform(pixel, self.transform).getpixel((0, 0))
        return ArrayObject(FloatObject(round(value / 255, 6)) for value in cmyk)

    def operations(self, stream):
        if stream is None:
            return None
        content = ContentStream(stream, self.writer)
        operations = []
        changed = False
        for values, command in content.operations:
            if command in (b"rg", b"RG"):
                values = self.channels(values)
                command = b"k" if command == b"rg" else b"K"
                changed = True
            operations.append((values, command))
        if changed:
            content.operations = operations
            return content
        return None

    def shading_function(self, function):
        if function.get("/FunctionType") == 3:
            for inner in function["/Functions"]:
                self.shading_function(inner.get_object())
        elif function.get("/FunctionType") == 2:
            for key in ("/C0", "/C1"):
                if len(function[key]) == 3:
                    function[NameObject(key)] = self.channels(function[key])
        else:
            raise ValueError("This SVG contains a gradient that cannot be converted to process CMYK.")

    def image(self, image):
        if image.get("/ColorSpace") != "/DeviceRGB":
            return
        if image.get("/Filter") != "/FlateDecode" or image.get("/BitsPerComponent") != 8:
            raise ValueError("Unsupported RGB bitmap in offset PDF.")
        size = int(image["/Width"]), int(image["/Height"])
        rgb = Image.frombytes("RGB", size, image.get_data())
        cmyk = ImageCms.applyTransform(rgb, self.transform)
        image.pop("/DecodeParms", None)
        image.pop("/Decode", None)
        image.set_data(cmyk.tobytes())
        image[NameObject("/ColorSpace")] = NameObject("/DeviceCMYK")

    def resources(self, resources):
        if not resources or id(resources) in self.seen:
            return
        self.seen.add(id(resources))
        shadings = resources["/Shading"] if "/Shading" in resources else {}
        for shading in shadings.values():
            shading = shading.get_object()
            color_space = shading["/ColorSpace"]
            named_process = color_space in ("/DeviceRGB", "/DeviceCMYK")
            icc_process = (isinstance(color_space, ArrayObject) and color_space[0] == "/ICCBased"
                           and color_space[1].get_object()["/N"] in (3, 4))
            if named_process or icc_process:
                self.shading_function(shading["/Function"])
                shading[NameObject("/ColorSpace")] = NameObject("/DeviceCMYK")
        for group in ("/XObject", "/Pattern"):
            for item in resources[group].values() if group in resources else ():
                item = item.get_object()
                if id(item) in self.seen:
                    continue
                self.seen.add(id(item))
                if item.get("/Subtype") == "/Image":
                    self.image(item)
                else:
                    if content := self.operations(item):
                        item.set_data(content.get_data())
                    if "/Resources" in item:
                        self.resources(item["/Resources"])


def prepare_pdf(output, extend_bleed, transform, blends=None):
    writer = PdfWriter(clone_from=output)
    colors = PressColors(writer, transform) if transform is not None else None
    for page in writer.pages:
        if extend_bleed:
            page.bleedbox = page.mediabox
        if blends:
            apply_blends(page, blends, press=transform is not None)
        if colors:
            if content := colors.operations(page.get_contents()):
                page.replace_contents(content)
            colors.resources(page["/Resources"])
    corrected = output.with_name("corrected.pdf")
    writer.write(corrected)
    corrected.replace(output)
