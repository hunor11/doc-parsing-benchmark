"""
Clean MonkeyOCR outputs: rename each .md to *_w_html.md (preserving the
raw output), then write a pure-markdown version under the original filename.

Reuses the HTML→Markdown converter from convert_md_to_pdf.py (same logic
used to generate the gt/ ground-truth files).

Usage:
    uv run python scripts/clean_monkeyocr_outputs.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from convert_md_to_pdf import _md_to_pure_markdown  # noqa: E402

MONKEYOCR_DIR = Path(__file__).parent.parent / "outputs" / "monkeyocr"


def clean_all() -> None:
    md_files = sorted(
        f for f in MONKEYOCR_DIR.rglob("*.md")
        if not f.stem.endswith("_w_html")
    )

    if not md_files:
        print(f"No .md files found under {MONKEYOCR_DIR}")
        return

    ok = failed = 0
    for md_path in md_files:
        rel = md_path.relative_to(MONKEYOCR_DIR)
        html_backup = md_path.with_name(md_path.stem + "_w_html.md")

        print(f"Cleaning {rel} ...", end=" ", flush=True)
        try:
            md_path.rename(html_backup)
            pure_md = _md_to_pure_markdown(html_backup)
            md_path.write_text(pure_md, encoding="utf-8")
            print("done")
            ok += 1
        except Exception as exc:
            print(f"FAILED — {exc}")
            failed += 1

    print(f"\nDone: {ok} cleaned, {failed} failed.")


if __name__ == "__main__":
    clean_all()
