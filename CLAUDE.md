# CLAUDE.md

This file describes the project structure, goals, and conventions for the `doc-parsing-benchmark` repository. It is intended to orient any AI assistant or new contributor working on this codebase.

---

## What This Project Is

This is a university research project building a **synthetic benchmark for evaluating document parsing systems**. The central question is: how well do different document parsing paradigms — pipeline-based, vision-language model (VLM)-based, and hybrid — reconstruct structured content from PDF documents?

The core evaluation loop is:

```
templates/ (HTML+Markdown source)
    → pdfs/      (rendered via Pandoc + LaTeX)
    → outputs/   (extracted by each parsing tool)
    → compare against gt/ (clean Markdown ground truth)
```

The `templates/` files drive PDF rendering. The `gt/` files are what tool outputs are scored against. These are two distinct roles and two distinct file sets — see the Ground Truth section below for why.

---

## Paradigms Under Evaluation

Three architectural paradigms are compared:

- **Pipeline systems** decompose document understanding into sequential specialised subtasks: layout detection → OCR → reading order prediction → table structure recognition → formula detection. Each component is independently trained. Representative systems: **Docling**, **MinerU**.

- **Vision-language model (VLM) systems** pass the document image directly to a single large multimodal model that handles all tasks jointly. Representative systems: **SmolDocling**, **GOT-OCR 2.0**.

- **Hybrid systems** combine a detection or segmentation stage with a VLM-based extraction stage, aiming to capture benefits of both paradigms. Representative system: **MonkeyOCR**.

---

## Repository Structure

```
doc-parsing-benchmark/
│
├── templates/                        # Source files used for PDF rendering
│   ├── nested_lists/
│   │   ├── nested_lists_L1.md        # Simple: 2-level, single type, plain text
│   │   ├── nested_lists_L2.md        # Moderate: 3-level, mixed types, bold/italic
│   │   └── nested_lists_L3.md        # Complex: 4+ levels, inline code and formulas
│   ├── tables/
│   │   ├── tables_L1.md              # Simple: 3×3, plain text, single header
│   │   ├── tables_L2.md              # Moderate: 5–6 cols, numeric, multi-line cells
│   │   └── tables_L3.md              # Complex: HTML merged cells, LaTeX, Unicode
│   ├── inline_formulas/
│   │   ├── inline_formulas_L1.md     # Simple: single superscript/subscript
│   │   ├── inline_formulas_L2.md     # Moderate: fractions, Greek symbols
│   │   └── inline_formulas_L3.md     # Complex: chained formulas, vectors, | conflicts
│   ├── block_formulas/
│   │   ├── block_formulas_L1.md      # Simple: single standalone equation
│   │   ├── block_formulas_L2.md      # Moderate: aligned derivation, summation
│   │   └── block_formulas_L3.md      # Complex: matrices, piecewise, 4+ step arrays
│   ├── mixed_layouts/
│   │   ├── mixed_layouts_L1.md       # Simple: heading + paragraph + table
│   │   ├── mixed_layouts_L2.md       # Moderate: H1–H3, table, list, inline formulas
│   │   └── mixed_layouts_L3.md       # Complex: all elements interleaved, 1.5–2 pages
│   └── combined/
│       ├── combined_L1.md            # All element types at L1 in one document
│       ├── combined_L2.md            # All element types at L2 in one document
│       └── combined_L3.md            # All element types at L3 — primary stress test
│
├── gt/                               # Ground truth files used for evaluation scoring
│   ├── nested_lists/                 # Plain markdown equivalents of templates, no HTML
│   ├── tables/
│   ├── inline_formulas/
│   ├── block_formulas/
│   ├── mixed_layouts/
│   └── combined/
│
├── pdfs/                             # Rendered PDFs generated from templates
│
├── outputs/                          # Raw extraction outputs from each tool
│   ├── docling/                      # Pipeline
│   ├── monkeyocr/                    # Hybrid
│   └── smoldocling/                  # VLM
│
├── evaluation/                       # Scoring scripts
│
├── docs/
│   └── complexity_definitions.md     # Authoritative complexity level specs per element
│
└── CLAUDE.md                         # This file
```

---

## The templates/ vs gt/ Distinction

This is the most important structural concept in the repo. The two folders serve different purposes and must not be conflated.

**`templates/`** are the source files that get rendered into PDFs. Some of them — particularly complex tables — use raw HTML (`<table>`, `colspan`, `rowspan`) to produce the visual structure needed in the rendered PDF. Pandoc handles this correctly during rendering. However, HTML tables are not valid markdown and no parsing tool will output them, so they cannot serve as an evaluation target.

**`gt/`** contains the ground truth files that tool outputs are scored against. These are plain markdown equivalents of the templates — same content and structure, but with all HTML rewritten as standard markdown. For cases where HTML structure cannot be fully expressed in plain markdown (e.g. `colspan` multi-level headers), the gt file uses the closest faithful markdown approximation and the simplification is documented.

The relationship between the two is always 1-to-1: every file in `templates/` has a corresponding file in `gt/` with the same name and relative path. When editing a template, the corresponding gt file must be reviewed and updated if the content changes.

---

## Dataset Design

### Element Types

Five markdown element categories are evaluated, each chosen because pipeline and VLM systems fail on them in structurally different ways:

| Element         | Why it matters                                            |
| :-------------- | :-------------------------------------------------------- |
| Nested lists    | Tests hierarchy reconstruction and reading order          |
| Tables          | Most diagnostically valuable — paradigms fail differently |
| Inline formulas | Known VLM strength vs. pipeline weakness                  |
| Block formulas  | Common total-failure point for pipeline OCR stages        |
| Mixed layouts   | Primary differentiator in production-grade processing     |

### Complexity Levels

Each element is instantiated at three complexity levels:

- **L1 (Simple):** Minimal structure, plain content, no edge cases
- **L2 (Moderate):** Realistic complexity matching a standard technical document
- **L3 (Complex):** Maximal structural stress — mirrors a dense academic methods section

The exact structural constraints for each element × level combination are specified in `docs/complexity_definitions.md`. **These definitions are fixed.** Any deviation during template authoring must be logged as a dataset note.

### Dataset Composition

| Template type                                             |  Count |
| :-------------------------------------------------------- | -----: |
| Isolated element templates (5 elements × 3 levels)        |     15 |
| Combined stress-test documents (one per complexity level) |      3 |
| **Total**                                                 | **18** |

---

## PDF Rendering

All templates are converted to PDF using **Pandoc with a LaTeX backend (pdflatex)**. This renderer is chosen because:

- It handles LaTeX math natively, ensuring formulas render faithfully
- It produces output closest to real academic document structure
- HTML tables in source files render correctly via Pandoc's HTML passthrough
- The conversion is fully scriptable and reproducible from a single command

The renderer is treated as a fixed, documented variable. Any rendering artefacts that affect evaluation results are noted explicitly.

---

## Evaluation Approach

For each template and each system, the scoring pipeline:

1. Takes the tool's markdown output from `outputs/{tool}/{template}.md`
2. Compares it against the corresponding file in `gt/`
3. Computes **normalised edit distance (NED)** per element type and per document
4. Aggregates scores by element type, complexity level, and paradigm

The primary research questions driving the analysis:

- At which complexity level does each paradigm begin to degrade?
- Which element types expose the largest gap between paradigms?
- Do pipeline and VLM systems fail on the same documents, or on complementary subsets?
- Does the hybrid approach capture the strengths of both without inheriting their failure modes?

---

## Conventions

- Template and gt filenames follow the pattern `{element}_{level}.md` — e.g., `tables_L2.md`
- Every file in `templates/` has a 1-to-1 counterpart in `gt/` with the same relative path
- `gt/` files must be plain markdown only — no HTML tags of any kind
- `docs/complexity_definitions.md` is the authoritative spec — templates must conform to it, not the other way around
- All LaTeX uses standard delimiters: `$...$` for inline, `$$...$$` or `\begin{equation}` for display math
- Missing data in tables is represented as `—` (em dash), not empty cells or `N/A`
- Do not commit generated PDFs or tool outputs — only source markdown, gt files, and scripts belong in version control
