"""Threshold check on installed presentation templates (Task 5, final sprint).

Converts the Microsoft .potx and LibreOffice .otp templates to .pptx in a temp folder, runs
Slide Proof with rendering, and writes one contact sheet per visible finding (slide PNG with
the finding's box outlined in red) plus findings.csv. Output goes to the folder given as the
first argument (default: a temp folder). Nothing is downloaded.
Usage: python tools/check_installed_decks.py [OUT_DIR] [--clean]
--clean deletes the output folder when done (the summary line is printed first).
"""
from __future__ import annotations

import csv
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from slideproof.analysis import analyse
from slideproof.render.soffice import find_soffice

SOURCES = [
    (Path(r"C:\Program Files\Microsoft Office\root\Templates\1033"), "*.potx"),
    (Path(r"C:\Program Files\LibreOffice\share\template\common\presnt"), "*.otp"),
]


def convert(out: Path) -> tuple[list[Path], list[str]]:
    soffice = find_soffice()
    if soffice is None:
        raise SystemExit("LibreOffice is not installed")
    srcs = [p for d, pat in SOURCES for p in sorted(d.glob(pat))]
    work = out / "src"
    work.mkdir(parents=True, exist_ok=True)
    for p in srcs:
        shutil.copyfile(p, work / p.name)
    proc = subprocess.Popen([str(soffice), "--headless", "--norestore",
                             f"-env:UserInstallation={(out / 'lo').as_uri()}",
                             "--convert-to", "pptx", "--outdir", str(work),
                             *[str(work / p.name) for p in srcs]],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        proc.communicate(timeout=1200)
    except subprocess.TimeoutExpired:
        proc.kill()
        _, err = proc.communicate()
        print("soffice timed out after 1200 s; its stderr:" + chr(10) + (err or ""), file=sys.stderr)
    ok, failed = [], []
    for p in srcs:
        r = work / f"{p.stem}.pptx"
        (ok if r.exists() else failed).append(r if r.exists() else p.name)
    return ok, failed


def main() -> None:
    args = [a for a in sys.argv[1:] if a != "--clean"]
    clean = "--clean" in sys.argv[1:]
    out = Path(args[0]) if args else Path(tempfile.mkdtemp(prefix="tplcheck"))
    out.mkdir(parents=True, exist_ok=True)
    sheets = out / "sheets"
    sheets.mkdir(exist_ok=True)
    decks, failed = convert(out)
    rows = []
    for pptx in decks:
        try:
            a = analyse(pptx, out / "runs" / pptx.stem)
        except Exception as e:  # noqa: BLE001
            failed.append(f"{pptx.stem} (analysis: {e})")
            continue
        sr = a.deck.slide_rect
        for n, f in enumerate(a.findings):
            el = a.deck.element(f.element_ids[0])
            sheet = ""
            if f.severity == "visible":
                sl = a.render.slides[f.slide_index - 1] if a.render.slides else None
                if sl is not None:
                    im = Image.open(sl.png_path).convert("RGB")
                    sx, sy = im.width / sr.w, im.height / sr.h
                    b = el.bbox
                    ImageDraw.Draw(im).rectangle(
                        [b.x * sx, b.y * sy, b.right * sx, b.bottom * sy], outline="red", width=4)
                    sheet = f"{pptx.stem}_{f.check_id}_s{f.slide_index}_{n}.png"
                    im.save(sheets / sheet)
            rows.append([pptx.stem, f.check_id, f.slide_index, f.severity, f.confidence,
                         el.name, (el.text or "").strip()[:40].replace("\n", " "),
                         f.measurements.get("kind", ""), sheet])
    with open(out / "findings.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["deck", "check", "slide", "severity", "confidence", "element", "text",
                    "kind", "sheet"])
        w.writerows(rows)
    (out / "failed.txt").write_text("\n".join(map(str, failed)), encoding="utf-8")
    print(f"decks={len(decks)} findings={len(rows)} failed={failed} out={out}")
    if clean:
        shutil.rmtree(out, ignore_errors=True)
        print(f"deleted {out}")


if __name__ == "__main__":
    main()
