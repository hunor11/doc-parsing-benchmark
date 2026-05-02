"""
Run MonkeyOCR against all PDFs in pdfs/ and write markdown outputs to
outputs/monkeyocr/, mirroring the source directory structure.

Prerequisites:
    - MonkeyOCR repo cloned and model downloaded (see docs)
    - config_mps.yaml present in the MonkeyOCR repo root

    export MONKEYOCR_DIR=~/MonkeyOCR   # or edit the constant below

Usage:
    uv run python scripts/run_monkeyocr.py
"""

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

PDFS_DIR = Path(__file__).parent.parent / "pdfs"
OUT_DIR = Path(__file__).parent.parent / "outputs" / "monkeyocr"
MONKEYOCR_DIR = Path(os.environ.get("MONKEYOCR_DIR", Path.home() / "MonkeyOCR"))
CONFIG = MONKEYOCR_DIR / "config_mps.yaml"


def convert_all() -> None:
    pdf_paths = sorted(PDFS_DIR.rglob("*.pdf"))
    if not pdf_paths:
        print(f"No PDFs found under {PDFS_DIR}")
        return

    if not MONKEYOCR_DIR.exists():
        raise RuntimeError(
            f"MonkeyOCR directory not found: {MONKEYOCR_DIR}\n"
            "Set MONKEYOCR_DIR to the cloned repo path."
        )

    for pdf_path in pdf_paths:
        rel = pdf_path.relative_to(PDFS_DIR)
        out_path = OUT_DIR / rel.with_suffix(".md")
        out_path.parent.mkdir(parents=True, exist_ok=True)

        print(f"Converting {rel} ...", end=" ", flush=True)
        try:
            with tempfile.TemporaryDirectory() as tmp_dir:
                python = MONKEYOCR_DIR / ".venv" / "bin" / "python"
                subprocess.run(
                    [
                        str(python), "parse.py", str(pdf_path),
                        "-o", tmp_dir,
                        "-c", str(CONFIG),
                    ],
                    cwd=MONKEYOCR_DIR,
                    check=True,
                    capture_output=True,
                )
                # MonkeyOCR writes <stem>/<stem>.md (subdirectory per file)
                stem = pdf_path.stem
                tmp_md = Path(tmp_dir) / stem / f"{stem}.md"
                shutil.move(str(tmp_md), out_path)
            print("done")
        except subprocess.CalledProcessError as exc:
            print(f"FAILED\n{exc.stderr.decode()}")
        except FileNotFoundError:
            print("FAILED — output .md not found (check MonkeyOCR output filename)")


if __name__ == "__main__":
    convert_all()
