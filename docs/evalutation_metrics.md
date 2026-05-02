# Step 5 — Evaluation Metrics and Scoring Protocol

**Project:** Pipeline vs. Vision-Language Models for Document Processing  
**Purpose:** This document defines the exact metrics used to evaluate each element type in the benchmark. Definitions are precise enough for full reproducibility — any researcher following these specifications should produce identical scores given the same inputs.

**Elements covered:** Nested Lists · Tables · Inline Formulas · Block Formulas · Mixed Layouts  
**Notation:** $\mathbf{y}^*$ denotes ground truth, $\hat{\mathbf{y}}$ denotes system output throughout.

---

## 0. Shared Primitives

The following building blocks are referenced across multiple element-specific metrics.

### 0.1 Normalised Edit Distance (NED)

For two character sequences $a$ and $b$, the normalised edit distance is:

$$\text{NED}(a, b) = 1 - \frac{\text{ED}(a, b)}{\max(|a|, |b|)}$$

where $\text{ED}(a, b)$ is the Levenshtein distance (minimum number of single-character insertions, deletions, and substitutions to transform $a$ into $b$). A value of $1.0$ indicates a perfect match; $0.0$ indicates no shared content. When both $a$ and $b$ are empty, $\text{NED}$ is defined as $1.0$.

### 0.2 Token-Level Edit Distance (TED)

For LaTeX expressions, character-level NED is too granular — a single missing backslash produces a large character penalty but a semantically small error. Token-level edit distance operates on a tokenised representation instead.

Tokenisation splits a LaTeX string into the following token types:

- **Command tokens:** any sequence matching `\[a-zA-Z]+` — e.g. `\frac`, `\alpha`, `\begin`
- **Bracket tokens:** `{`, `}`, `[`, `]`, `(`, `)`
- **Operator tokens:** `^`, `_`, `+`, `-`, `=`, `\cdot`, `\times`, etc.
- **Numeral tokens:** contiguous digit sequences — e.g. `12`, `3`
- **Identifier tokens:** single Latin letters not preceded by `\`

$$\text{TED}(a, b) = 1 - \frac{\text{ED}_{\text{tok}}(\text{tok}(a),\, \text{tok}(b))}{\max(|\text{tok}(a)|,\, |\text{tok}(b)|)}$$

where $\text{ED}_{\text{tok}}$ is edit distance over the token sequence and $\text{tok}(\cdot)$ is the tokenisation function.

### 0.3 Positional Alignment

When ground truth contains $n$ elements of the same type (e.g. $n$ inline formulas in a paragraph) and the output contains $m$, alignment is required before per-element scoring.

**Strategy:** greedy positional alignment. Ground truth elements are ordered by their character offset in the source. Output elements are ordered by their character offset in the output. Element $i$ in ground truth is aligned to element $i$ in output. If $m < n$, unmatched ground truth elements contribute a score of $0.0$. If $m > n$, surplus output elements are ignored (they do not increase the score).

This strategy is intentionally simple — it reflects the reading order assumption and does not reward a system for producing correct formulas in the wrong order.

---

## 1. Nested Lists

### 1.1 Rationale

Two failure modes occur independently and require separate metrics. A system may correctly extract all item text but flatten the hierarchy (structural failure), or it may preserve hierarchy depth but garble item content (content failure). A single NED over the full list block conflates both and masks which failure is occurring.

### 1.2 Metrics

#### M1.1 — Hierarchy Depth Score (HDS)

Let $D^*$ be the maximum nesting depth in the ground truth and $\hat{D}$ be the maximum nesting depth in the output. The hierarchy depth score is:

$$\text{HDS} = \frac{\min(D^*, \hat{D})}{D^*}$$

This ranges from $0.0$ (output is entirely flat) to $1.0$ (correct depth). It does not penalise for producing extra depth beyond the ground truth.

#### M1.2 — List Type Accuracy (LTA)

For each nesting level $d \in \{1, \ldots, D^*\}$, let $t^*_d \in \{\text{ordered}, \text{unordered}\}$ be the ground truth list type and $\hat{t}_d$ be the output list type. If level $d$ is absent in the output, it is counted as incorrect.

$$\text{LTA} = \frac{1}{D^*} \sum_{d=1}^{D^*} \mathbf{1}[\hat{t}_d = t^*_d]$$

#### M1.3 — Item Content NED (INED)

Items are aligned positionally within each depth level. Let $\mathcal{I}^*_d$ be the set of items at depth $d$ in the ground truth and $\hat{\mathcal{I}}_d$ the corresponding set in the output. For each aligned pair $(e^*_{d,i},\, \hat{e}_{d,i})$:

$$\text{INED} = \frac{1}{\sum_d |\mathcal{I}^*_d|} \sum_{d=1}^{D^*} \sum_{i=1}^{|\mathcal{I}^*_d|} \text{NED}(e^*_{d,i},\, \hat{e}_{d,i})$$

Unmatched ground truth items (where output depth $d$ is absent or has fewer items) contribute $\text{NED} = 0.0$.

### 1.3 Interpretation

| Score pattern                 | Diagnosis                                          |
| :---------------------------- | :------------------------------------------------- |
| Low HDS, high INED            | Hierarchy flattened; text content mostly recovered |
| High HDS, low INED            | Hierarchy preserved; text garbled or hallucinated  |
| Low HDS, low INED             | Total structural and content failure               |
| High HDS, high LTA, high INED | Correct reconstruction                             |

---

## 2. Tables

### 2.1 Rationale

Tables have the richest failure taxonomy of all element types. Pipeline systems tend to misalign columns or produce wrong grid dimensions; VLM systems tend to hallucinate cell content while preserving shape. Metrics must separate shape errors from content errors, since they require different mitigations.

### 2.2 Metrics

#### M2.1 — Grid Shape Accuracy (GSA)

Let the ground truth table have $R^*$ rows and $C^*$ columns (excluding the header row). Let the output have $\hat{R}$ rows and $\hat{C}$ columns.

$$\text{GSA} = \frac{\min(R^*, \hat{R})}{\max(R^*, \hat{R})} \cdot \frac{\min(C^*, \hat{C})}{\max(C^*, \hat{C})}$$

A value of $1.0$ indicates an exact shape match; any deviation reduces the score multiplicatively. This metric is computed before cell content scoring — if GSA is low, downstream cell metrics are less meaningful.

#### M2.2 — Cell-Level NED (CNED)

Cells are aligned by their $(row, column)$ index. Let $c^*_{ij}$ be the content of ground truth cell $(i, j)$ and $\hat{c}_{ij}$ be the corresponding output cell. Cells that exist in the ground truth but not in the output (due to shape mismatch) contribute $\text{NED} = 0.0$.

$$\text{CNED} = \frac{1}{R^* \cdot C^*} \sum_{i=1}^{R^*} \sum_{j=1}^{C^*} \text{NED}(c^*_{ij},\, \hat{c}_{ij})$$

For tables containing inline LaTeX formulas within cells, the cell content is compared as a raw string including the `$...$` delimiters. This penalises tools that strip formula delimiters and output plain text.

#### M2.3 — Column Alignment Accuracy (CAA)

Markdown tables specify column alignment via the separator row (`:---`, `:---:`, `---:`). For each column $j \in \{1, \ldots, C^*\}$, let $a^*_j \in \{\text{left}, \text{centre}, \text{right}, \text{none}\}$ and $\hat{a}_j$ be the ground truth and output alignments respectively.

$$\text{CAA} = \frac{1}{C^*} \sum_{j=1}^{C^*} \mathbf{1}[\hat{a}_j = a^*_j]$$

If the output omits the alignment row entirely, CAA = 0.0.

#### M2.4 — Header Detection Score (HDS\textsubscript{T})

Binary metric. The output receives a score of $1.0$ if and only if: (a) a header row is present and separated from data rows by an alignment row, and (b) the header cell content NED averaged across all columns exceeds $0.8$. Otherwise the score is $0.0$.

### 2.3 Headline Score

The recommended single headline metric for tables is CNED with GSA as a prerequisite filter. When $\text{GSA} < 0.5$, the table is flagged as a structural failure and reported separately from content-level failures.

---

## 3. Inline Formulas

### 3.1 Rationale

A single NED over the full paragraph conflates three distinct failure modes: formulas missing entirely, formulas present as plain text (delimiters stripped), and formulas present as LaTeX but with wrong symbols. These require separate treatment because they reflect different capabilities — detection, delimiter preservation, and symbol accuracy.

### 3.2 Metrics

#### M3.1 — Formula Detection Rate (FDR)

Let $N^*$ be the number of inline formulas in the ground truth paragraph (regions delimited by `$...$`). Let $\hat{N}$ be the number of inline formula regions in the output.

$$\text{FDR} = \frac{\min(N^*, \hat{N})}{N^*}$$

This measures what fraction of ground truth formulas were detected as formulas (not plain text). A tool that outputs all mathematical content as plain text without delimiters scores $\text{FDR} = 0.0$ regardless of how accurate the character content is.

#### M3.2 — Formula Token-Level Score (FTLS)

For each aligned formula pair $(f^*_i, \hat{f}_i)$, the token-level edit distance is computed as defined in Section 0.2. The macro-average across all $N^*$ ground truth formulas is:

$$\text{FTLS} = \frac{1}{N^*} \sum_{i=1}^{N^*} \text{TED}(f^*_i,\, \hat{f}_i)$$

Undetected formulas (where the output has fewer than $N^*$ delimited regions) contribute $\text{TED} = 0.0$.

#### M3.3 — Prose NED (PNED)

After stripping all inline formula regions from both the ground truth and the output, compute NED over the remaining prose text. This isolates content errors in the surrounding text from formula errors.

$$\text{PNED} = \text{NED}(\text{strip\_formulas}(\mathbf{y}^*),\; \text{strip\_formulas}(\hat{\mathbf{y}}))$$

### 3.3 Interpretation

| FDR  | FTLS | Diagnosis                                             |
| :--- | :--- | :---------------------------------------------------- |
| Low  | —    | Formulas not detected as math; output as plain text   |
| High | Low  | Formulas detected but symbols hallucinated or dropped |
| High | High | Correct formula reconstruction                        |

---

## 4. Block Formulas

### 4.1 Rationale

Block formulas are among the most common total-failure points for pipeline systems, which frequently miss the formula region entirely and produce no output for it. VLM systems usually detect the region but may reconstruct the wrong symbols or use the wrong LaTeX environment. The scoring must treat these as a two-stage problem: detection first, then content.

### 4.2 Metrics

#### M4.1 — Block Detection Recall (BDR)

Let $K^*$ be the number of block equations in the ground truth (regions delimited by `$$...$$` or a display math environment). Let $\hat{K}$ be the number of display math regions in the output.

$$\text{BDR} = \frac{\min(K^*, \hat{K})}{K^*}$$

A block equation is considered detected only if the output uses a display math delimiter — equations output as inline `$...$` or as plain text do not count as detected.

#### M4.2 — Block Reconstruction Score (BRS)

Conditioned on detection, for each aligned equation pair $(e^*_k, \hat{e}_k)$:

$$\text{BRS} = \frac{1}{K^*} \sum_{k=1}^{K^*} \text{TED}(e^*_k,\, \hat{e}_k)$$

Undetected equations contribute $\text{TED} = 0.0$ to the average.

#### M4.3 — Environment Accuracy (EA)

For each ground truth equation, let $\varepsilon^*_k \in \{\texttt{\$\$}, \texttt{equation}, \texttt{align}, \texttt{bmatrix}, \texttt{cases}, \ldots\}$ be the outermost environment. Let $\hat{\varepsilon}_k$ be the environment used in the output.

$$\text{EA} = \frac{1}{K^*} \sum_{k=1}^{K^*} \mathbf{1}[\hat{\varepsilon}_k = \varepsilon^*_k]$$

If the equation is not detected, the environment is counted as incorrect.

#### M4.4 — Joint Block Score (JBS)

The headline metric for block formulas combines detection and reconstruction into a single number:

$$\text{JBS} = \text{BDR} \cdot \text{BRS}$$

This equals zero if nothing is detected and equals the reconstruction quality if everything is detected. A system that detects all equations but reconstructs them poorly scores higher than one that drops half the equations — reflecting that partial recovery is better than total failure.

---

## 5. Mixed Layouts

### 5.1 Rationale

Mixed layout documents test the interaction between element types, not just each type in isolation. The primary failure mode unique to this category is reading order disruption — correct content placed in the wrong position — and cross-element contamination, where content from one element bleeds into another. Metrics must capture sequencing failures independently of content failures.

### 5.2 Metrics

#### M5.1 — Element Sequence Accuracy (ESA)

Parse both the ground truth and the output into a sequence of element-type labels. Define the label alphabet $\mathcal{T} = \{\texttt{H1}, \texttt{H2}, \texttt{H3}, \texttt{H4}, \texttt{para}, \texttt{table}, \texttt{list}, \texttt{block\_formula}, \texttt{blockquote}, \texttt{hr}\}$.

Let $\mathbf{s}^* = (s^*_1, \ldots, s^*_n)$ be the ground truth sequence and $\hat{\mathbf{s}} = (\hat{s}_1, \ldots, \hat{s}_m)$ be the output sequence.

$$\text{ESA} = 1 - \frac{\text{ED}(\mathbf{s}^*, \hat{\mathbf{s}})}{\max(n, m)}$$

Where $\text{ED}$ here operates over label sequences. This directly measures reading order and segmentation accuracy without being influenced by content quality within elements.

#### M5.2 — Per-Element Content Score (PECS)

For each element type $\tau \in \mathcal{T}$ present in the ground truth, apply the type-appropriate headline metric defined in Sections 1–4 to the corresponding element in the output. The per-element score is computed only on correctly sequenced elements — elements that appear at the correct position in the output sequence as determined by ESA alignment.

| Element type   | Metric applied         |
| :------------- | :--------------------- |
| Headings       | NED on heading text    |
| Paragraphs     | NED on paragraph text  |
| Tables         | CNED (Section 2.2)     |
| Lists          | INED (Section 1.2)     |
| Block formulas | JBS (Section 4.4)      |
| Blockquotes    | NED on blockquote text |

The overall PECS is the macro-average across all element instances in the document.

#### M5.3 — Cross-Contamination Flag (CCF)

For each pair of adjacent element types in the ground truth $(s^*_i, s^*_{i+1})$, check whether content belonging to $s^*_i$ appears in the region of the output corresponding to $s^*_{i+1}$, or vice versa. Contamination is detected heuristically by checking whether a substring of length $\geq 10$ characters from a ground truth element of type $A$ appears inside an output element of type $B \neq A$.

$$\text{CCF} \in \{0, 1\}$$

This is reported as a binary flag per document, not as a continuous score. A contaminated document is excluded from the PECS calculation and reported separately as a segmentation failure.

### 5.3 Interpretation

The distinction between ESA and PECS is the key diagnostic:

| ESA  | PECS              | Diagnosis                                                                    |
| :--- | :---------------- | :--------------------------------------------------------------------------- |
| Low  | —                 | Segmentation or reading order failure; content quality cannot be assessed    |
| High | Low               | Correct structure recovered; content within elements garbled or hallucinated |
| High | High              | Full reconstruction                                                          |
| High | Low (tables only) | Structural recovery with table-specific content failure                      |

---

## 6. Aggregation and Reporting

### 6.1 Per-Document Score

For each document $d$ and system $\mathcal{S}$, the per-document score is the macro-average of applicable headline metrics across all element instances in the document:

$$S(d, \mathcal{S}) = \frac{1}{|\mathcal{E}(d)|} \sum_{\tau \in \mathcal{E}(d)} M_\tau(d, \mathcal{S})$$

where $\mathcal{E}(d)$ is the set of element types present in document $d$ and $M_\tau$ is the headline metric for type $\tau$.

### 6.2 Aggregation Across the Benchmark

Scores are aggregated in two ways to support different analyses:

**By element type** — macro-average across all documents containing that element type, reported separately per complexity level (L1, L2, L3). This enables the degradation curve analysis: at which complexity level does each paradigm begin to fail?

**By paradigm** — macro-average of $S(d, \mathcal{S})$ across all documents, grouped by the paradigm of $\mathcal{S}$. This enables the headline comparison between pipeline, VLM, and hybrid approaches.

### 6.3 Summary Table Structure

Results are reported in a matrix with the following structure:

| Metric                 | L1  | L2  | L3  | Combined |
| :--------------------- | :-: | :-: | :-: | :------: |
| Nested Lists — HDS     |     |     |     |          |
| Nested Lists — INED    |     |     |     |          |
| Tables — CNED          |     |     |     |          |
| Tables — GSA           |     |     |     |          |
| Inline Formulas — FDR  |     |     |     |          |
| Inline Formulas — FTLS |     |     |     |          |
| Block Formulas — JBS   |     |     |     |          |
| Block Formulas — BDR   |     |     |     |          |
| Mixed Layouts — ESA    |     |     |     |          |
| Mixed Layouts — PECS   |     |     |     |          |

Each cell contains the score for a given system, averaged across all documents of that complexity level containing the relevant element. Results for pipeline, VLM, and hybrid systems are reported in separate sub-rows within each metric row.

---

_Document version: 1.0 — Metric definitions should be treated as fixed before scoring scripts are implemented (Step 5). Any deviation from these specifications during implementation should be logged as an evaluation note._
