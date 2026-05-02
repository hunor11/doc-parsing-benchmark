# Methodology: Synthetic Benchmark Construction and Evaluation Framework

<div style="display: flex; flex-wrap: wrap; gap: 2em;">
<div style="flex: 1; min-width: 300px;">

## 1. Motivation and Design Principles

### 1.1 Rationale for Synthetic Data

Evaluating document parsing systems on real-world corpora introduces a confounding variable: the ground truth itself must be approximated, since no authoritative machine-readable representation exists for most production documents. For all $\mathbf{x} \in \mathcal{D}$, the mapping $f : \mathbf{x} \mapsto \mathbf{y}^*$ from document image to structured output is undefined in the absence of a reference standard. This renders fair comparison between paradigms difficult, as disagreements between system output and reference may reflect errors in the reference rather than the system.

The synthetic approach resolves this by constructing documents from structured source files whose content is exactly known. The evaluation pipeline reduces to a well-posed string comparison: the fidelity of reconstruction is measured as $\text{NED}(\mathbf{y}^*, \hat{\mathbf{y}})$, where $\mathbf{y}^*$ is the original markdown source and $\hat{\mathbf{y}}$ is the system's extracted output.

> **Definition (Ground Truth Fidelity):** A document parsing system $\mathcal{S}$ is said to achieve ground truth fidelity $\rho$ on template $T$ if $\text{NED}(\mathbf{y}^*(T), \mathcal{S}(T)) \geq \rho$, where $\mathbf{y}^*(T)$ denotes the source markdown of $T$ and $\mathcal{S}(T)$ denotes the system's markdown output when given the rendered PDF of $T$ as input.

### 1.2 Complexity Axes

Each template in the benchmark is characterised along five structural axes. The complexity assigned to each axis is drawn from the three-level scheme defined in Section 2.

---

## 2. Template Taxonomy

### 2.1 Element Categories and Complexity Levels

The benchmark covers five element categories at three complexity levels each, yielding 15 individual templates. The structural properties of each level are summarised below.

<table>
<thead>
  <tr>
    <th rowspan="2">Element</th>
    <th colspan="3">Complexity Level</th>
  </tr>
  <tr>
    <th>L1 — Simple</th>
    <th>L2 — Moderate</th>
    <th>L3 — Complex</th>
  </tr>
</thead>
<tbody>
  <tr>
    <td>Nested Lists</td>
    <td>2 levels, single type</td>
    <td>3 levels, mixed types, bold/italic</td>
    <td>4+ levels, inline code, $\alpha$-formulas</td>
  </tr>
  <tr>
    <td>Tables</td>
    <td>3×3, plain text</td>
    <td>5–6 cols, numeric, multi-line</td>
    <td>Merged cells, $F_1 = \frac{2PR}{P+R}$, Unicode ≥</td>
  </tr>
  <tr>
    <td>Inline Formulas</td>
    <td>$x^2$, $a_i$, 1–2 per para</td>
    <td>$\frac{\alpha}{\sigma}$, Greek, 3–5 per para</td>
    <td>$P(y|\mathbf{x})$, $\mathbf{w}^\top$, 5+ per para</td>
  </tr>
  <tr>
    <td>Block Formulas</td>
    <td>Single equation</td>
    <td>Aligned derivation, $\sum$ notation</td>
    <td>Matrix $\begin{bmatrix}\cdot\end{bmatrix}$, piecewise</td>
  </tr>
  <tr>
    <td>Mixed Layouts</td>
    <td>Heading + para + table</td>
    <td>H1–H3, table, list, formula</td>
    <td>All elements, interleaved, 1.5–2 pp</td>
  </tr>
</tbody>
</table>

_Table 1: Benchmark template taxonomy. Complexity increases left to right within each element category._

### 2.2 Combined Stress-Test Documents

#### 2.2.1 Construction Approach

In addition to the 15 isolated templates, three combined documents are constructed — one per complexity level — by assembling all five element types within a single continuous document. The combined L3 document, which this template exemplifies, is the primary stress test for cross-element failure analysis.

#### 2.2.2 Evaluation Significance

The combined documents expose failure interactions that are invisible in isolated templates. A system that handles tables and block formulas correctly in isolation may fail when the two elements appear on the same page, because the layout segmentation stage must simultaneously assign distinct regions to two structurally different element types.

---

</div>
<div style="flex: 1; min-width: 300px;">

## 3. Evaluation Protocol

### 3.1 Scoring Pipeline

For each template $T_k$ and system $\mathcal{S}_j$, the scoring procedure is as follows:

- **Element detection**
  1. Parse the system output $\hat{\mathbf{y}}_{jk}$ using a reference markdown parser
     - Extract each structural element: headings, paragraphs, tables, lists, formulas
     - Assign each extracted element a type label $\hat{t} \in \mathcal{T}$
  2. Align extracted elements to ground truth elements using the Hungarian algorithm
     - Compute pairwise similarity $\text{sim}(e_i, \hat{e}_j)$ for all element pairs
     - Match on maximum weight bipartite assignment: $\text{sim}$ threshold $\tau = 0.5$
- **Content scoring**
  1. For each matched pair $(e_i, \hat{e}_j)$, compute $\text{NED}(e_i, \hat{e}_j)$
     - For tables: compute cell-level NED averaged across the full grid
     - For formulas: apply token-level comparison after LaTeX normalisation using `pylatexenc`
  2. Aggregate scores per element type and per document
     - Macro-average across templates: $\bar{S}_{\text{type}} = \frac{1}{|T|}\sum_{k} S_{jk}^{\text{type}}$
     - Report $\bar{S} \pm \sigma$ to quantify variance across the test set

### 3.2 Block Formula Reconstruction

Block formula reconstruction is evaluated using a two-stage criterion. The first stage checks structural detection: was the display equation identified as a formula region at all? The second stage checks content fidelity, conditioned on correct detection. The joint score is:

$$S_{\text{formula}} = S_{\text{detect}} \cdot S_{\text{content}}$$

where $S_{\text{detect}} \in \{0, 1\}$ is binary and $S_{\text{content}} = \text{NED}(\mathbf{y}^*_{\text{formula}}, \hat{\mathbf{y}}_{\text{formula}})$.

The attention-weighted aggregation of formula scores across a document of $K$ formulas is:

$$\bar{S}_{\text{doc}} = \frac{\sum_{k=1}^{K} w_k \cdot S_k}{\sum_{k=1}^{K} w_k}, \qquad w_k = \frac{|\mathbf{y}^*_k|}{\sum_{j} |\mathbf{y}^*_j|}$$

This weighting scheme assigns higher importance to longer, more complex formulas, which are both harder to reconstruct and more consequential for downstream tasks such as semantic search over scientific literature.

</div>
</div>
