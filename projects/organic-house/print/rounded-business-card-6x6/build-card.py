"""Build the two sides of this business card with the project print renderer."""

import argparse
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFilter
from pypdf import PdfReader, PdfWriter


FOLDER = Path(__file__).resolve().parent
sys.path.insert(0, str(FOLDER.parents[3]))

from printkit.project import Job, write_json
from printkit.render import Layout, build_pdf, preflight, profile_for, rasterize, verify_pdf


class CardSide(Job):
    def __init__(self, side):
        self.side = side
        super().__init__(FOLDER)

    def read(self, name):
        data = super().read(name)
        if name == "design.json" and self.side == "back":
            return data["back"]
        return data


def render_side(side, workspace, proof_path):
    job = CardSide(side)
    report = preflight(job)
    if report["errors"]:
        raise ValueError(f"{side}: " + "; ".join(report["errors"]))
    folder = workspace / side
    folder.mkdir()
    target = folder / "artwork.pdf"
    profile, profile_path = None, None
    if proof_path is not None:
        profile, profile_path, _ = profile_for(job, proof_path)
    messages = build_pdf(Layout(job, folder, profile, profile_path), target, press=profile is not None)
    if messages:
        report["renderer_messages"] = messages
    report["pdf"] = verify_pdf(target, job, profile_path)
    return target, report


def write_duplex(paths, output):
    writer = PdfWriter(clone_from=paths[0])
    writer.add_page(PdfReader(paths[1]).pages[0])
    writer.write(output)


def rounded_face(pdf, side):
    width = 720
    job = CardSide(side)
    page = rasterize(pdf, width * 25.4 / (72 * job.width))
    inset = round(width * job.bleed / job.width)
    card = page.crop((inset, inset, inset + width, inset + width))
    radius = round(width * job.settings["corner_radius_mm"] / job.width)
    mask = Image.new("L", (width * 2, width * 2))
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, width * 2 - 1, width * 2 - 1), 2 * radius, fill=255)
    card.putalpha(mask.resize(card.size, Image.Resampling.LANCZOS))
    return card


def preview_board(faces, destination):
    width = faces[0].width
    gap, outer = 64, 68
    board = Image.new("RGB", (2 * width + gap + 2 * outer, width + 2 * outer), "#E8E0D5")
    for index, face in enumerate(faces):
        x, y = outer + index * (width + gap), outer
        shadow = Image.new("L", board.size)
        shadow.paste(face.getchannel("A"), (x, y + 11))
        shadow = shadow.filter(ImageFilter.GaussianBlur(13)).point(lambda value: value * 0.23)
        board.paste("#392C23", (0, 0, *board.size), shadow)
        board.paste(face, (x, y), face)
    board.save(destination, optimize=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--proof", type=Path, metavar="CMYK_ICC")
    arguments = parser.parse_args()
    output = FOLDER / "previews"
    output.mkdir(exist_ok=True)
    sides = ("front", "back")

    with TemporaryDirectory(prefix="card-") as scratch:
        rendered = [render_side(side, Path(scratch), arguments.proof) for side in sides]
        paths, reports = zip(*rendered)
        suffix = "-cmyk-proof" if arguments.proof else ""
        pdf = output / f"organic-house-card{suffix}.pdf"
        write_duplex(paths, pdf)
        report = dict(zip(sides, reports))
        write_json(output / f"card{suffix}-check.json", report)
        if arguments.proof is None:
            faces = [rounded_face(path, side) for path, side in zip(paths, sides)]
            for side, face in zip(sides, faces):
                face.save(output / f"{side}.png", optimize=True)
                small = face.copy()
                small.thumbnail((240, 240), Image.Resampling.LANCZOS)
                small.save(output / f"{side}-small.png", optimize=True)
            preview_board(faces, output / "organic-house-card.png")


if __name__ == "__main__":
    main()
