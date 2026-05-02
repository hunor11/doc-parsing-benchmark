"""
Convert every Markdown file in templates/*/*.md to:
  1. A pure-markdown ground truth (no HTML) in md_output/
  2. A PDF rendering in pdf_output/

The pure markdown is *faithful to the PDF*: HTML layout divs are
linearised, HTML tables (including rowspan/colspan) are expanded into
flat pipe tables, <br> becomes a space, and math ($/$$ syntax) is
preserved verbatim.

Usage:
    uv run python convert_md_to_pdf.py
"""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from pathlib import Path

from bs4 import BeautifulSoup, NavigableString, Tag
from playwright.sync_api import sync_playwright


TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"
PDF_OUTPUT_DIR = Path(__file__).resolve().parent.parent / "pdfs"
MD_OUTPUT_DIR = Path(__file__).resolve().parent.parent / "gt"

# ---------------------------------------------------------------------------
# CSS for the PDF rendering
# ---------------------------------------------------------------------------
EXTRA_CSS = """
<style>
  body {
    font-family: 'Helvetica Neue', Arial, sans-serif;
    font-size: 11pt;
    line-height: 1.6;
    color: #1a1a1a;
    max-width: 720px;
    margin: 40px auto;
    padding: 0 24px;
  }
  h1 { font-size: 1.8em; font-weight: 700; margin-bottom: 0.4em; color: #111; }
  h2 { font-size: 1.4em; font-weight: 600; margin-top: 1.4em; color: #222; }
  h3 { font-size: 1.15em; font-weight: 600; margin-top: 1.2em; color: #333; }
  p  { margin: 0.8em 0; }
  hr { border: none; border-top: 1px solid #ddd; margin: 1.5em 0; }
  table { border-collapse: collapse; width: 100%; margin: 1em 0; font-size: 10pt; }
  th, td { border: 1px solid #ccc; padding: 6px 10px; text-align: left; }
  th { background: #f5f5f5; font-weight: 600; }
  tr:nth-child(even) { background: #fafafa; }
  code { font-family: 'Menlo','Consolas',monospace; font-size: 0.9em; background: #f4f4f4; padding: 2px 4px; border-radius: 3px; }
  pre { background: #f4f4f4; padding: 12px; border-radius: 4px; overflow-x: auto; font-size: 0.9em; }
  ul, ol { margin: 0.6em 0; padding-left: 1.6em; }
  li { margin: 0.25em 0; }
</style>
"""


# ═══════════════════════════════════════════════════════════════════════════
#  Part 1 — Pure Markdown Generation
# ═══════════════════════════════════════════════════════════════════════════

def _expand_html_table(table_tag: Tag) -> str:
    """Convert an HTML <table> (possibly with rowspan/colspan) to a pipe table.

    Strategy: build a 2-D grid, expanding every rowspan/colspan into
    duplicated cell values, then emit a standard markdown pipe table.
    """
    # ------------------------------------------------------------------
    # 1.  Collect rows from <thead> and <tbody>
    # ------------------------------------------------------------------
    rows: list[list[Tag]] = []
    for section in table_tag.find_all(["thead", "tbody"]):
        for tr in section.find_all("tr", recursive=False):
            rows.append(tr.find_all(["th", "td"], recursive=False))
    # Fallback if there's no thead/tbody wrapper
    if not rows:
        for tr in table_tag.find_all("tr", recursive=False):
            rows.append(tr.find_all(["th", "td"], recursive=False))

    if not rows:
        return ""

    # ------------------------------------------------------------------
    # 2.  Build the expanded grid
    # ------------------------------------------------------------------
    # First pass: determine total number of columns
    max_cols = 0
    for cell_list in rows:
        cols_in_row = sum(int(c.get("colspan", 1)) for c in cell_list)
        max_cols = max(max_cols, cols_in_row)

    grid: list[list[str | None]] = [
        [None] * max_cols for _ in range(len(rows))
    ]

    for r_idx, cell_list in enumerate(rows):
        c_idx = 0
        for cell in cell_list:
            # Skip cells already filled by a previous rowspan
            while c_idx < max_cols and grid[r_idx][c_idx] is not None:
                c_idx += 1
            if c_idx >= max_cols:
                break

            colspan = int(cell.get("colspan", 1))
            rowspan = int(cell.get("rowspan", 1))
            text = _cell_text(cell)

            for dr in range(rowspan):
                for dc in range(colspan):
                    rr = r_idx + dr
                    cc = c_idx + dc
                    if rr < len(grid) and cc < max_cols:
                        grid[rr][cc] = text
            c_idx += colspan

    # Fill any remaining None cells
    for r in grid:
        for i in range(len(r)):
            if r[i] is None:
                r[i] = ""

    # ------------------------------------------------------------------
    # 3.  Determine header rows
    # ------------------------------------------------------------------
    # Count how many rows come from <thead>
    thead = table_tag.find("thead")
    if thead:
        header_row_count = len(thead.find_all("tr"))
    else:
        header_row_count = 1  # assume first row is header

    # If multiple header rows from <thead>, merge them into a single
    # header row by joining vertically
    if header_row_count > 1 and header_row_count <= len(grid):
        merged_header: list[str] = []
        for c in range(max_cols):
            parts: list[str] = []
            for r in range(header_row_count):
                val = grid[r][c].strip()
                if val and val not in parts:
                    parts.append(val)
            merged_header.append(" — ".join(parts) if len(parts) > 1 else (parts[0] if parts else ""))
        header = merged_header
        data_rows = grid[header_row_count:]
    else:
        header = [c.strip() for c in grid[0]]
        data_rows = grid[1:]

    # ------------------------------------------------------------------
    # 4.  Emit pipe table
    # ------------------------------------------------------------------
    col_widths = [max(len(header[c]), *(len(row[c]) for row in data_rows if row[c])) if data_rows else len(header[c])
                  for c in range(max_cols)]
    col_widths = [max(w, 3) for w in col_widths]  # minimum 3 for separator

    def _pad(vals: list[str]) -> str:
        parts = [f" {vals[c].ljust(col_widths[c])} " for c in range(max_cols)]
        return "|" + "|".join(parts) + "|"

    lines: list[str] = []
    lines.append(_pad(header))
    lines.append("|" + "|".join(f" {'-' * col_widths[c]} " for c in range(max_cols)) + "|")
    for row in data_rows:
        lines.append(_pad(row))

    return "\n".join(lines)


def _cell_text(cell: Tag) -> str:
    """Extract cell text, replacing <br> with space, preserving inline LaTeX."""
    # Replace <br> tags with a space
    for br in cell.find_all("br"):
        br.replace_with(" ")
    text = cell.get_text(separator="", strip=True)
    return text.strip()


# ---------- Math-preservation helpers ----------
# We need to protect $...$ and $$...$$ from being mangled by BS4.
_MATH_PLACEHOLDER = "\x00MATH_{idx}\x00"
_INLINE_MATH_RE = re.compile(r"(?<!\$)\$(?!\$)(.+?)(?<!\$)\$(?!\$)", re.DOTALL)
_BLOCK_MATH_RE = re.compile(r"\$\$(.+?)\$\$", re.DOTALL)


def _protect_math(md_text: str) -> tuple[str, list[str]]:
    """Replace all LaTeX math spans with placeholders to protect them from HTML parsing."""
    store: list[str] = []

    def _replace(m: re.Match) -> str:
        idx = len(store)
        store.append(m.group(0))
        return _MATH_PLACEHOLDER.format(idx=idx)

    text = _BLOCK_MATH_RE.sub(_replace, md_text)
    text = _INLINE_MATH_RE.sub(_replace, text)
    return text, store


def _restore_math(text: str, store: list[str]) -> str:
    """Put the original LaTeX math back in place of placeholders."""
    for idx, orig in enumerate(store):
        text = text.replace(_MATH_PLACEHOLDER.format(idx=idx), orig)
    return text


def _md_to_pure_markdown(md_path: Path) -> str:
    """Convert a markdown+HTML file to pure markdown, faithful to PDF rendering.

    Steps:
      1. Protect all $/$$ math from being touched.
      2. Parse just the HTML elements (tables, divs) with BeautifulSoup.
      3. Expand HTML tables into pipe tables.
      4. Strip layout <div>s (linearise content).
      5. Restore math.
    """
    raw = md_path.read_text(encoding="utf-8")

    # Protect math
    text, math_store = _protect_math(raw)

    # Check if there's any HTML to process
    if "<table" not in text and "<div" not in text and "<br" not in text:
        # No HTML at all — just restore math and return as-is
        return _restore_math(text, math_store)

    # --- Process HTML tables ---
    # We process iteratively: find each <table>...</table> block and replace it
    result = text

    # Process <table> blocks
    table_re = re.compile(r"<table>.*?</table>", re.DOTALL | re.IGNORECASE)
    def _replace_table(m: re.Match) -> str:
        soup = BeautifulSoup(m.group(0), "html.parser")
        table_tag = soup.find("table")
        if table_tag:
            return "\n" + _expand_html_table(table_tag) + "\n"
        return m.group(0)

    result = table_re.sub(_replace_table, result)

    # Process <br> in markdown table cells (pipes)
    result = result.replace("<br>", " ")

    # Strip layout <div> tags (but keep their content)
    # Remove opening <div ...> tags
    result = re.sub(r'<div[^>]*>', '', result)
    # Remove closing </div> tags
    result = result.replace("</div>", "")

    # Clean up excessive blank lines (max 2 consecutive)
    result = re.sub(r'\n{4,}', '\n\n\n', result)

    # Restore math
    result = _restore_math(result, math_store)

    # Strip leading/trailing whitespace, ensure trailing newline
    result = result.strip() + "\n"

    return result


# ═══════════════════════════════════════════════════════════════════════════
#  Part 2 — PDF Generation (pandoc + Playwright)
# ═══════════════════════════════════════════════════════════════════════════

def find_markdown_files(base_dir: Path) -> list[Path]:
    """Find all .md files matching templates/*/*."""
    return sorted(base_dir.glob("*/*.md"))


def md_to_html(md_path: Path) -> str | None:
    """Use pandoc to convert a Markdown file to standalone HTML with KaTeX."""
    pandoc_cmd = [
        "pandoc", str(md_path),
        "--from=markdown", "--to=html5",
        "--katex", "--standalone", "--quiet",
    ]
    try:
        result = subprocess.run(pandoc_cmd, capture_output=True, text=True, check=True)
        return result.stdout.replace("</head>", f"{EXTRA_CSS}\n</head>")
    except subprocess.CalledProcessError as exc:
        print(f"  ✗ pandoc failed: {exc.stderr.strip()}")
        return None
    except FileNotFoundError:
        print("  ✗ pandoc not found — install it:  brew install pandoc")
        return None


def generate_pdfs(md_files: list[Path]) -> tuple[int, int]:
    """Convert all markdown files to PDF using a single browser instance."""
    successes = failures = 0
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page()
        for md_path in md_files:
            category = md_path.parent.name
            out_subdir = PDF_OUTPUT_DIR / category
            out_subdir.mkdir(parents=True, exist_ok=True)
            pdf_path = out_subdir / md_path.with_suffix(".pdf").name
            rel_md = md_path.relative_to(TEMPLATES_DIR.parent)
            print(f"  [PDF] {rel_md} ...")

            html = md_to_html(md_path)
            if html is None:
                failures += 1
                continue

            with tempfile.NamedTemporaryFile(
                suffix=".html", mode="w", delete=False, encoding="utf-8"
            ) as tmp:
                tmp.write(html)
                tmp_path = tmp.name

            try:
                page.goto(f"file://{tmp_path}", wait_until="networkidle")
                page.wait_for_timeout(1000)
                page.pdf(
                    path=str(pdf_path), format="A4",
                    margin={"top": "20mm", "bottom": "20mm",
                            "left": "18mm", "right": "18mm"},
                    print_background=True,
                )
                print(f"        ✓ {pdf_path.relative_to(PDF_OUTPUT_DIR.parent)}")
                successes += 1
            except Exception as exc:
                print(f"        ✗ {exc}")
                failures += 1
            finally:
                Path(tmp_path).unlink(missing_ok=True)
        browser.close()
    return successes, failures


def generate_pure_markdowns(md_files: list[Path]) -> tuple[int, int]:
    """Generate pure-markdown ground-truth files (no HTML)."""
    successes = failures = 0
    for md_path in md_files:
        category = md_path.parent.name
        out_subdir = MD_OUTPUT_DIR / category
        out_subdir.mkdir(parents=True, exist_ok=True)
        out_path = out_subdir / md_path.name
        rel_md = md_path.relative_to(TEMPLATES_DIR.parent)
        print(f"  [MD]  {rel_md} ...")

        try:
            pure_md = _md_to_pure_markdown(md_path)
            out_path.write_text(pure_md, encoding="utf-8")
            print(f"        ✓ {out_path.relative_to(MD_OUTPUT_DIR.parent)}")
            successes += 1
        except Exception as exc:
            print(f"        ✗ {exc}")
            failures += 1
    return successes, failures


# ═══════════════════════════════════════════════════════════════════════════
#  Main
# ═══════════════════════════════════════════════════════════════════════════

def main() -> None:
    md_files = find_markdown_files(TEMPLATES_DIR)
    if not md_files:
        print(f"No markdown files found in {TEMPLATES_DIR}/*/")
        sys.exit(1)

    print(f"Found {len(md_files)} markdown file(s).\n")
    PDF_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    MD_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # --- Generate pure-markdown ground truths ---
    print("── Generating pure-markdown ground truths ──")
    md_ok, md_fail = generate_pure_markdowns(md_files)

    # --- Generate PDFs ---
    print("\n── Generating PDFs ──")
    pdf_ok, pdf_fail = generate_pdfs(md_files)

    print(f"\nSummary:")
    print(f"  Markdown: {md_ok} ok, {md_fail} failed  →  {MD_OUTPUT_DIR.relative_to(TEMPLATES_DIR.parent)}/")
    print(f"  PDF:      {pdf_ok} ok, {pdf_fail} failed  →  {PDF_OUTPUT_DIR.relative_to(TEMPLATES_DIR.parent)}/")

    if md_fail or pdf_fail:
        sys.exit(1)


if __name__ == "__main__":
    main()
