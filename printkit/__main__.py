import argparse
import json
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from .project import FONT_ROOT, PRESETS, Job, create_job, number, write_json
from .typography import available_fonts


def run(args):
    if args.command == "fonts":
        sys.stdout.reconfigure(encoding="utf-8")
        fonts = list(available_fonts(FONT_ROOT, include_latin=args.all))
        if args.json:
            print(json.dumps(fonts, ensure_ascii=False, indent=2))
        else:
            for font in fonts:
                print(f"{font['name']}  |  {font['use']}  |  {font['font']}")
        return 0
    if args.command == "init":
        print(create_job(args.brand, args.name, args.format))
        return 0

    from PIL import Image, ImageCms
    from .render import build_pdf, Layout, preflight, profile_for, rasterize, verify_pdf, write_tiff

    job = Job(args.job)
    preview_dir = job.folder / "previews"
    preview_dir.mkdir(exist_ok=True)
    report = preflight(job)
    if args.command != "export":
        for note in report["design_review"]:
            print(f"Design review: {note}", file=sys.stderr)
    if args.command == "check":
        write_json(preview_dir / "preflight.json", report)
        print(preview_dir / "preflight.json")
        for error in report["errors"]:
            print(error, file=sys.stderr)
        return int(bool(report["errors"]))

    exporting = args.command == "export"
    proof = exporting and args.proof is not None
    report_name = "proof-check.json" if proof else "export-check.json" if exporting else "preflight.json"
    report_path = preview_dir / report_name
    if exporting and report["errors"]:
        write_json(report_path, report)
        raise ValueError("Resolve the errors in " + str(report_path))

    with TemporaryDirectory(prefix=".render-", dir=job.folder) as folder:
        staging = Path(folder)
        pdf = staging / "artwork.pdf"
        press = exporting and job.process == "offset"
        profile, profile_path, mode = profile_for(job, args.proof) if exporting else (None, None, None)
        layout = Layout(job, staging, profile if press else None, profile_path if press else None)
        messages = build_pdf(layout, pdf, press=press)
        report["pdf"] = verify_pdf(pdf, job, profile_path if press else None)
        if messages:
            report["renderer_messages"] = messages
        if not exporting:
            preview = staging / "artwork.png"
            dimension = max(job.width, job.height) + 2 * job.bleed
            image = rasterize(pdf, (1500 * 25.4 * job.scale) / (72 * dimension))
            image.save(preview)
            image.thumbnail((420, 420), Image.Resampling.LANCZOS)
            thumbnail = staging / "artwork-small.png"
            image.save(thumbnail)
            os.replace(preview, preview_dir / "artwork.png")
            os.replace(thumbnail, preview_dir / "artwork-small.png")
            output = preview_dir / "artwork.pdf"
            os.replace(pdf, output)
        else:
            target = preview_dir if proof else job.folder / "final"
            target.mkdir(exist_ok=True)
            basename = job.folder.name + ("-proof" if proof else "")
            if press:
                output = target / (basename + ".pdf")
                os.replace(pdf, output)
            else:
                tiff = staging / "artwork.tiff"
                ppi = number(job.settings["tiff_ppi"], "tiff_ppi", 1)
                report["tiff"] = write_tiff(pdf, tiff, job, profile, mode, ppi)
                output = target / (basename + ".tiff")
                os.replace(tiff, output)
            report["proof"] = proof
            report["icc"] = ImageCms.getProfileDescription(profile).strip()
        report["artifact"] = output.name
        write_json(report_path, report)
        print(output)
        for warning in report["errors"]:
            print(warning, file=sys.stderr)
    return 0


def main():
    parser = argparse.ArgumentParser(prog="python -m printkit")
    commands = parser.add_subparsers(dest="command", required=True)
    fonts = commands.add_parser("fonts", help="List usable Persian fonts and their design roles.")
    fonts.add_argument("--all", action="store_true", help="Include Latin companions.")
    fonts.add_argument("--json", action="store_true", help="Include source and license information as JSON.")
    initialize = commands.add_parser("init", help="Create a job from a flyer, poster, banner or billboard preset.")
    initialize.add_argument("brand")
    initialize.add_argument("name")
    initialize.add_argument("--format", required=True, choices=PRESETS)
    for name, help_text in (("check", "Check geometry and effective image PPI."),
                            ("preview", "Render an RGB PDF and PNG for on-screen review."),
                            ("export", "Generate the printer's PDF/X-4 or TIFF.")):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("job", type=Path)
        if name == "export":
            command.add_argument("--proof", type=Path, metavar="ICC", help="Write a test-profile sample under previews.")
    try:
        return run(parser.parse_args())
    except (ValueError, TypeError, KeyError, OSError, RuntimeError) as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
