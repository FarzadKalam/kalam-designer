"""Render front/back 60x60mm rounded business card previews and print PDFs."""

import argparse
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFilter
from pypdf import PdfReader, PdfWriter


JOB_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(JOB_DIR.parents[3]))

from printkit.project import Job, write_json
from printkit.render import Layout, build_pdf, preflight, profile_for, rasterize, verify_pdf


class FaceJob(Job):
    def __init__(self, side: str):
        self.side = side
        super().__init__(JOB_DIR)

    def read(self, name: str):
        data = super().read(name)
        if name == "design.json" and self.side == "back":
            return data["back"]
        return data


def render_face(side: str, scratch: Path, proof_path: Path | None, press: bool):
    job = FaceJob(side)
    report = preflight(job)
    if report["errors"]:
        raise ValueError(f"{side}: " + "; ".join(report["errors"]))
    side_dir = scratch / side
    side_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = side_dir / "face.pdf"
    profile, profile_path = None, None
    if press:
        profile, profile_path, _ = profile_for(job, proof_path)
    messages = build_pdf(Layout(job, side_dir, profile, profile_path), pdf_path, press=press)
    if messages:
        report["renderer_messages"] = messages
    report["pdf"] = verify_pdf(pdf_path, job, profile_path)
    return pdf_path, report


def merge_duplex(front_pdf: Path, back_pdf: Path, output: Path):
    writer = PdfWriter(clone_from=front_pdf)
    writer.add_page(PdfReader(back_pdf).pages[0])
    writer.write(output)


def clip_rounded_trim(pdf_path: Path, side: str, width_px: int = 750) -> Image.Image:
    job = FaceJob(side)
    scale = width_px * 25.4 / (72 * job.width)
    page = rasterize(pdf_path, scale)
    bleed_px = round(width_px * job.bleed / job.width)
    card = page.crop((bleed_px, bleed_px, bleed_px + width_px, bleed_px + width_px))
    radius_px = round(width_px * job.settings["corner_radius_mm"] / job.width)
    mask = Image.new("L", (width_px * 2, width_px * 2), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, width_px * 2 - 1, width_px * 2 - 1), radius=2 * radius_px, fill=255
    )
    card.putalpha(mask.resize(card.size, Image.Resampling.LANCZOS))
    return card


def compose_board(front_img: Image.Image, back_img: Image.Image, destination: Path):
    size = front_img.width
    gap, pad = 70, 72
    board = Image.new("RGB", (2 * size + gap + 2 * pad, size + 2 * pad), "#EFE9DF")
    for idx, img in enumerate((front_img, back_img)):
        x, y = pad + idx * (size + gap), pad
        shadow = Image.new("L", board.size, 0)
        shadow.paste(img.getchannel("A"), (x, y + 12))
        shadow = shadow.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.24))
        board.paste("#2F231B", (0, 0, *board.size), shadow)
        board.paste(img, (x, y), img)
    board.save(destination, optimize=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--proof", type=Path, metavar="ICC_PATH")
    parser.add_argument("--final", action="store_true", help="Write final PDF/X-4 into final/ using print.json icc.")
    args = parser.parse_args()

    previews = JOB_DIR / "previews"
    previews.mkdir(exist_ok=True)
    press = args.proof is not None or args.final

    with TemporaryDirectory(prefix="khane-card-") as tmp:
        scratch = Path(tmp)
        front_pdf, front_rep = render_face("front", scratch, args.proof, press)
        back_pdf, back_rep = render_face("back", scratch, args.proof, press)

        if args.final:
            final_dir = JOB_DIR / "final"
            final_dir.mkdir(exist_ok=True)
            pdf_out = final_dir / "khane-organic-card-6x6.pdf"
            check_out = previews / "export-check.json"
        elif args.proof:
            pdf_out = previews / "khane-organic-card-cmyk-proof.pdf"
            check_out = previews / "proof-check.json"
        else:
            pdf_out = previews / "khane-organic-card.pdf"
            check_out = previews / "card-check.json"

        merge_duplex(front_pdf, back_pdf, pdf_out)
        write_json(check_out, {"front": front_rep, "back": back_rep})

        if not press:
            front_img = clip_rounded_trim(front_pdf, "front")
            back_img = clip_rounded_trim(back_pdf, "back")
            compose_board(front_img, back_img, previews / "khane-organic-card.png")
            for name, im in (("front", front_img), ("back", back_img)):
                im.save(previews / f"{name}.png", optimize=True)
                thumb = im.copy()
                thumb.thumbnail((260, 260), Image.Resampling.LANCZOS)
                thumb.save(previews / f"{name}-small.png", optimize=True)


if __name__ == "__main__":
    main()
