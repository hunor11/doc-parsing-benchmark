"""
Score all tool outputs against ground truth and write evaluation/results.csv.

Usage:
    uv run python evaluation/score.py
"""

from __future__ import annotations

import csv
import re
from collections import defaultdict
from pathlib import Path

from rapidfuzz.distance import Levenshtein

# ═══════════════════════════════════════════════════════════════════════════════
# 1. Constants
# ═══════════════════════════════════════════════════════════════════════════════

ROOT = Path(__file__).resolve().parent.parent
GT_DIR = ROOT / "gt"
OUT_DIR = ROOT / "outputs"
EVAL_DIR = ROOT / "evaluation"

TOOLS = ["docling", "monkeyocr", "smoldocling"]
CATEGORIES = [
    "nested_lists", "tables", "inline_formulas",
    "block_formulas", "mixed_layouts", "combined",
]
LEVELS = [1, 2, 3]
ALL_METRIC_COLS = ["HDS", "INED", "GSA", "CNED", "FDR", "FTLS",
                   "BDR", "BRS", "JBS", "ESA", "PECS"]

# ═══════════════════════════════════════════════════════════════════════════════
# 2. Primitives: NED, LaTeX tokenizer, TED
# ═══════════════════════════════════════════════════════════════════════════════

def ned(a: str, b: str) -> float:
    if not a and not b:
        return 1.0
    denom = max(len(a), len(b))
    return 1.0 - Levenshtein.distance(a, b) / denom


_TOK_RE = re.compile(
    r'\\[a-zA-Z]+'    # LaTeX commands: \frac, \alpha
    r'|[{}()\[\]]'    # brackets
    r'|[\^_+\-=]'     # operators
    r'|\d+'           # numerals
    r'|[a-zA-Z]'      # single-letter identifiers
)


def latex_tokenize(s: str) -> list[str]:
    return _TOK_RE.findall(s)


def ted(a: str, b: str) -> float:
    ta, tb = latex_tokenize(a), latex_tokenize(b)
    if not ta and not tb:
        return 1.0
    denom = max(len(ta), len(tb))
    return 1.0 - Levenshtein.distance(ta, tb) / denom


# ═══════════════════════════════════════════════════════════════════════════════
# 3. Parsers
# ═══════════════════════════════════════════════════════════════════════════════

_LIST_LINE_RE = re.compile(r'^( *)([-*+]|\d+[.)]|[a-z][.)]) (.+)')

def parse_list(md: str) -> list[tuple[int, str]]:
    """Return list of (depth, text) tuples. Depth is 0-indexed."""
    raw: list[tuple[int, str]] = []
    for line in md.splitlines():
        m = _LIST_LINE_RE.match(line)
        if m:
            indent_str, _, text = m.groups()
            raw.append((len(indent_str), text.strip()))

    if not raw:
        return []

    nonzero_indents = {i for i, _ in raw if i > 0}
    unit = min(nonzero_indents) if nonzero_indents else 2
    return [(indent // unit, text) for indent, text in raw]


def _split_pipe_row(line: str) -> list[str]:
    cells = [c.strip() for c in line.split("|")]
    if cells and cells[0] == "":
        cells = cells[1:]
    if cells and cells[-1] == "":
        cells = cells[:-1]
    return cells


_SEP_RE = re.compile(r'^[\s|:\-]+$')

def _parse_table_from_lines(table_lines: list[str]) -> tuple[list[str], list[list[str]]] | None:
    if not table_lines:
        return None
    rows = [_split_pipe_row(l) for l in table_lines if l.strip()]
    # Filter out separator rows
    data_rows = [r for r in rows if not _SEP_RE.match("|".join(r))]
    if not data_rows:
        return None
    header = data_rows[0]
    n_cols = len(header)
    body = []
    for row in data_rows[1:]:
        padded = row + [""] * (n_cols - len(row))
        body.append(padded[:n_cols])
    return header, body


def parse_table(md: str) -> tuple[list[str], list[list[str]]] | None:
    """Return (header, data_rows) for the first pipe table, or None."""
    tables = parse_all_tables(md)
    return tables[0] if tables else None


def parse_all_tables(md: str) -> list[tuple[list[str], list[list[str]]]]:
    """Return all pipe tables found in md."""
    results = []
    current: list[str] = []
    for line in md.splitlines():
        if line.strip().startswith("|"):
            current.append(line)
        else:
            if current:
                t = _parse_table_from_lines(current)
                if t:
                    results.append(t)
                current = []
    if current:
        t = _parse_table_from_lines(current)
        if t:
            results.append(t)
    return results


_INLINE_MATH_RE = re.compile(r'(?<!\$)\$(?!\$)(.+?)(?<!\$)\$(?!\$)', re.DOTALL)
_BLOCK_MATH_RE = re.compile(r'\$\$(.+?)\$\$', re.DOTALL)


def parse_inline_formulas(md: str) -> list[str]:
    cleaned = _BLOCK_MATH_RE.sub("", md)
    return _INLINE_MATH_RE.findall(cleaned)


def parse_block_formulas(md: str) -> list[str]:
    return [m.strip() for m in _BLOCK_MATH_RE.findall(md)]


def _classify_line(line: str) -> str | None:
    s = line.strip()
    if not s:
        return None
    if re.match(r'^\${2}', s):
        return "block_formula"
    if re.match(r'^#{4,}\s', line):
        return "H4"
    if re.match(r'^###\s', line):
        return "H3"
    if re.match(r'^##\s', line):
        return "H2"
    if re.match(r'^#\s', line):
        return "H1"
    if re.match(r'^-{3,}$', s):
        return "hr"
    if s.startswith(">"):
        return "blockquote"
    if s.startswith("|"):
        return "table"
    if _LIST_LINE_RE.match(line):
        return "list"
    return "para"


def _scan_md(md: str) -> list[tuple[str, str]]:
    """Return list of (label, raw_text_block) in document order."""
    lines = md.splitlines()
    elements: list[tuple[str, str]] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if not s:
            i += 1
            continue

        kind = _classify_line(line)
        if kind is None:
            i += 1
            continue

        if kind == "block_formula":
            block_lines = [line]
            i += 1
            while i < len(lines) and "$$" not in lines[i]:
                block_lines.append(lines[i])
                i += 1
            if i < len(lines):
                block_lines.append(lines[i])
                i += 1
            elements.append(("block_formula", "\n".join(block_lines)))
            continue

        if kind in ("H1", "H2", "H3", "H4", "hr"):
            elements.append((kind, s))
            i += 1
            continue

        if kind == "blockquote":
            block_lines = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                block_lines.append(lines[i])
                i += 1
            elements.append(("blockquote", "\n".join(block_lines)))
            continue

        if kind == "table":
            block_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                block_lines.append(lines[i])
                i += 1
            elements.append(("table", "\n".join(block_lines)))
            continue

        if kind == "list":
            block_lines = []
            while i < len(lines):
                l = lines[i]
                if _LIST_LINE_RE.match(l) or (l.startswith("  ") and block_lines):
                    block_lines.append(l)
                    i += 1
                else:
                    break
            elements.append(("list", "\n".join(block_lines)))
            continue

        # para: consume until next non-para
        block_lines = [line]
        i += 1
        while i < len(lines):
            next_kind = _classify_line(lines[i])
            if next_kind is None or next_kind == "para":
                if lines[i].strip():
                    block_lines.append(lines[i])
                i += 1
                if next_kind != "para" and not lines[i - 1].strip():
                    break
            else:
                break
        elements.append(("para", "\n".join(block_lines)))

    return elements


def parse_element_sequence(md: str) -> list[str]:
    return [label for label, _ in _scan_md(md)]


def extract_elements_by_type(md: str) -> dict[str, list[str]]:
    result: dict[str, list[str]] = defaultdict(list)
    for label, block in _scan_md(md):
        result[label].append(block)
    return dict(result)


# ═══════════════════════════════════════════════════════════════════════════════
# 4. Metric functions
# ═══════════════════════════════════════════════════════════════════════════════

def hds(gt_items: list[tuple[int, str]], pred_items: list[tuple[int, str]]) -> float:
    if not gt_items:
        return 1.0
    d_star = max(d for d, _ in gt_items) + 1
    d_hat = (max(d for d, _ in pred_items) + 1) if pred_items else 0
    return min(d_star, d_hat) / d_star


def ined(gt_items: list[tuple[int, str]], pred_items: list[tuple[int, str]]) -> float:
    if not gt_items:
        return 1.0
    gt_by_depth: dict[int, list[str]] = defaultdict(list)
    pred_by_depth: dict[int, list[str]] = defaultdict(list)
    for d, t in gt_items:
        gt_by_depth[d].append(t)
    for d, t in pred_items:
        pred_by_depth[d].append(t)

    total_score = 0.0
    total_items = 0
    for depth, gt_texts in gt_by_depth.items():
        pred_texts = pred_by_depth.get(depth, [])
        for i, gt_text in enumerate(gt_texts):
            pred_text = pred_texts[i] if i < len(pred_texts) else ""
            total_score += ned(gt_text, pred_text)
            total_items += 1
    return total_score / total_items if total_items else 1.0


def gsa(gt_header: list[str], gt_rows: list[list[str]],
        pred_header: list[str], pred_rows: list[list[str]]) -> float:
    r_star, c_star = len(gt_rows), len(gt_header)
    r_hat, c_hat = len(pred_rows), len(pred_header)
    if r_star == 0 and c_star == 0:
        return 1.0
    row_score = min(r_star, r_hat) / max(r_star, r_hat) if max(r_star, r_hat) > 0 else 1.0
    col_score = min(c_star, c_hat) / max(c_star, c_hat) if max(c_star, c_hat) > 0 else 1.0
    return row_score * col_score


def cned(gt_header: list[str], gt_rows: list[list[str]],
         pred_header: list[str], pred_rows: list[list[str]]) -> float:
    r_star, c_star = len(gt_rows), len(gt_header)
    if r_star == 0 or c_star == 0:
        return 1.0
    total = 0.0
    for i in range(r_star):
        for j in range(c_star):
            gt_cell = gt_rows[i][j] if i < len(gt_rows) and j < len(gt_rows[i]) else ""
            pred_cell = (pred_rows[i][j]
                         if i < len(pred_rows) and j < len(pred_rows[i]) else "")
            total += ned(gt_cell, pred_cell)
    return total / (r_star * c_star)


def fdr(gt_formulas: list[str], pred_formulas: list[str]) -> float:
    n_star = len(gt_formulas)
    if n_star == 0:
        return 1.0
    return min(n_star, len(pred_formulas)) / n_star


def ftls(gt_formulas: list[str], pred_formulas: list[str]) -> float:
    n_star = len(gt_formulas)
    if n_star == 0:
        return 1.0
    total = 0.0
    for i, gt_f in enumerate(gt_formulas):
        pred_f = pred_formulas[i] if i < len(pred_formulas) else ""
        total += ted(gt_f, pred_f)
    return total / n_star


def bdr(gt_blocks: list[str], pred_blocks: list[str]) -> float:
    k_star = len(gt_blocks)
    if k_star == 0:
        return 1.0
    return min(k_star, len(pred_blocks)) / k_star


def brs(gt_blocks: list[str], pred_blocks: list[str]) -> float:
    k_star = len(gt_blocks)
    if k_star == 0:
        return 1.0
    total = 0.0
    for i, gt_b in enumerate(gt_blocks):
        pred_b = pred_blocks[i] if i < len(pred_blocks) else ""
        total += ted(gt_b, pred_b)
    return total / k_star


def jbs(gt_blocks: list[str], pred_blocks: list[str]) -> float:
    return bdr(gt_blocks, pred_blocks) * brs(gt_blocks, pred_blocks)


def esa(gt_seq: list[str], pred_seq: list[str]) -> float:
    if not gt_seq and not pred_seq:
        return 1.0
    denom = max(len(gt_seq), len(pred_seq))
    return 1.0 - Levenshtein.distance(gt_seq, pred_seq) / denom


def pecs(gt_md: str, pred_md: str,
         gt_seq: list[str], pred_seq: list[str]) -> float:
    gt_elems = extract_elements_by_type(gt_md)
    pred_elems = extract_elements_by_type(pred_md)
    counters: dict[str, int] = defaultdict(int)
    scores: list[float] = []

    for label in gt_seq:
        idx = counters[label]
        counters[label] += 1
        gt_blocks = gt_elems.get(label, [])
        pred_blocks_list = pred_elems.get(label, [])
        gt_block = gt_blocks[idx] if idx < len(gt_blocks) else ""
        pred_block = pred_blocks_list[idx] if idx < len(pred_blocks_list) else ""

        if label in ("H1", "H2", "H3", "H4", "para", "blockquote"):
            # Strip heading markers for comparison
            gt_text = re.sub(r'^#+\s*', '', gt_block).strip()
            pred_text = re.sub(r'^#+\s*', '', pred_block).strip()
            scores.append(ned(gt_text, pred_text))
        elif label == "table":
            gt_t = parse_table(gt_block)
            pred_t = parse_table(pred_block)
            if gt_t is None:
                scores.append(1.0)
            elif pred_t is None:
                scores.append(0.0)
            else:
                scores.append(cned(*gt_t, *pred_t))
        elif label == "list":
            scores.append(ined(parse_list(gt_block), parse_list(pred_block)))
        elif label == "block_formula":
            gt_b = parse_block_formulas(gt_block)
            pred_b = parse_block_formulas(pred_block)
            scores.append(jbs(gt_b, pred_b))
        elif label == "hr":
            scores.append(1.0 if "hr" in pred_seq else 0.0)

    return sum(scores) / len(scores) if scores else 1.0


# ═══════════════════════════════════════════════════════════════════════════════
# 5. Per-category scorers
# ═══════════════════════════════════════════════════════════════════════════════

def score_nested_lists(gt_md: str, pred_md: str) -> dict[str, float]:
    gt_items = parse_list(gt_md)
    pred_items = parse_list(pred_md)
    return {
        "HDS": hds(gt_items, pred_items),
        "INED": ined(gt_items, pred_items),
    }


def score_tables(gt_md: str, pred_md: str) -> dict[str, float]:
    gt_t = parse_table(gt_md)
    pred_t = parse_table(pred_md)
    if gt_t is None:
        return {"GSA": 1.0, "CNED": 1.0}
    if pred_t is None:
        return {"GSA": 0.0, "CNED": 0.0}
    return {
        "GSA": gsa(*gt_t, *pred_t),
        "CNED": cned(*gt_t, *pred_t),
    }


def score_inline_formulas(gt_md: str, pred_md: str) -> dict[str, float]:
    gt_f = parse_inline_formulas(gt_md)
    pred_f = parse_inline_formulas(pred_md)
    return {
        "FDR": fdr(gt_f, pred_f),
        "FTLS": ftls(gt_f, pred_f),
    }


def score_block_formulas(gt_md: str, pred_md: str) -> dict[str, float]:
    gt_b = parse_block_formulas(gt_md)
    pred_b = parse_block_formulas(pred_md)
    _bdr = bdr(gt_b, pred_b)
    _brs = brs(gt_b, pred_b)
    return {
        "BDR": _bdr,
        "BRS": _brs,
        "JBS": _bdr * _brs,
    }


def score_mixed_layouts(gt_md: str, pred_md: str) -> dict[str, float]:
    gt_seq = parse_element_sequence(gt_md)
    pred_seq = parse_element_sequence(pred_md)
    return {
        "ESA": esa(gt_seq, pred_seq),
        "PECS": pecs(gt_md, pred_md, gt_seq, pred_seq),
    }


def score_combined(gt_md: str, pred_md: str) -> dict[str, float]:
    scores: dict[str, float] = {}
    scores.update(score_nested_lists(gt_md, pred_md))
    scores.update(score_tables(gt_md, pred_md))
    scores.update(score_inline_formulas(gt_md, pred_md))
    scores.update(score_block_formulas(gt_md, pred_md))
    scores.update(score_mixed_layouts(gt_md, pred_md))
    return scores


CATEGORY_SCORER = {
    "nested_lists": score_nested_lists,
    "tables": score_tables,
    "inline_formulas": score_inline_formulas,
    "block_formulas": score_block_formulas,
    "mixed_layouts": score_mixed_layouts,
    "combined": score_combined,
}

# ═══════════════════════════════════════════════════════════════════════════════
# 6. Orchestrator
# ═══════════════════════════════════════════════════════════════════════════════

def load_md(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except Exception:
        return ""


def run_evaluation() -> list[dict]:
    results = []
    for tool in TOOLS:
        for category in CATEGORIES:
            for level in LEVELS:
                fname = f"{category}_L{level}.md"
                gt_path = GT_DIR / category / fname
                pred_path = OUT_DIR / tool / category / fname

                gt_md = load_md(gt_path)
                pred_md = load_md(pred_path)

                scorer = CATEGORY_SCORER[category]
                try:
                    metrics = scorer(gt_md, pred_md)
                except Exception as exc:
                    print(f"  WARNING: {tool}/{category}/{fname} — {exc}")
                    metrics = {}

                results.append({"tool": tool, "category": category,
                                 "level": level, **metrics})
    return results


# ═══════════════════════════════════════════════════════════════════════════════
# 7. Output: CSV + console summary
# ═══════════════════════════════════════════════════════════════════════════════

def write_csv(results: list[dict], out_path: Path) -> None:
    fieldnames = ["tool", "category", "level"] + ALL_METRIC_COLS
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for row in results:
            out_row: dict = {}
            for k in fieldnames:
                v = row.get(k, float("nan"))
                if isinstance(v, float):
                    out_row[k] = "" if v != v else f"{v:.4f}"  # nan → empty
                else:
                    out_row[k] = v
            writer.writerow(out_row)


def _mean(values: list[float]) -> str:
    if not values:
        return "  —  "
    return f"{sum(values) / len(values):.3f}"


def print_summary(results: list[dict]) -> None:
    # metric → tool → level → list of scores
    data: dict[str, dict[str, dict[int, list[float]]]] = {}
    for metric in ALL_METRIC_COLS:
        data[metric] = {t: {l: [] for l in LEVELS} for t in TOOLS}

    for row in results:
        for metric in ALL_METRIC_COLS:
            v = row.get(metric)
            if v is None or (isinstance(v, float) and v != v):
                continue
            data[metric][row["tool"]][row["level"]].append(v)

    col_w = 7
    level_headers = [f"{'L'+str(l):^{col_w}}" for l in LEVELS] + [f"{'Avg':^{col_w}}"]
    header_line = f"{'Metric':<28} {'Tool':<12}" + " ".join(level_headers)
    sep = "─" * len(header_line)

    print(f"\n{sep}")
    print(header_line)
    print(sep)

    for metric in ALL_METRIC_COLS:
        for t_idx, tool in enumerate(TOOLS):
            label = metric if t_idx == 0 else ""
            row_cells = []
            all_scores: list[float] = []
            for level in LEVELS:
                vals = data[metric][tool][level]
                row_cells.append(f"{_mean(vals):^{col_w}}")
                all_scores.extend(vals)
            row_cells.append(f"{_mean(all_scores):^{col_w}}")
            print(f"{label:<28} {tool:<12}" + " ".join(row_cells))
        print()


# ═══════════════════════════════════════════════════════════════════════════════
# 8. main
# ═══════════════════════════════════════════════════════════════════════════════

def main() -> None:
    EVAL_DIR.mkdir(exist_ok=True)
    print(f"Evaluating {len(TOOLS)} tools × {len(CATEGORIES)} categories × {len(LEVELS)} levels …\n")

    results = run_evaluation()

    csv_path = EVAL_DIR / "results.csv"
    write_csv(results, csv_path)
    print(f"\nResults written to {csv_path.relative_to(ROOT)}")

    print_summary(results)


if __name__ == "__main__":
    main()
