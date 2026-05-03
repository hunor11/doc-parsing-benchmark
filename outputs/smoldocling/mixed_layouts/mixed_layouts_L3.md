## Methodology: Synthetic Benchmark Construction and Evaluation Framework

## 1. Motivation and Design Principles

## 1.1 Rationale for Synthetic Data

Evaluating document parsing systems on real-world corpora introduces a confounding variable: the ground truth itself must be approximated, since no authoritative machinereadable representation exists for most production documents. For all x D , the mapping f : x ↦ y * from document image to structured output is undefined in the absence of a reference standard. This renders fair comparison between paradigms difficult, as disagreements between system output and reference may reflect errors in the reference rather than the system.

The synthetic approach resolves this by constructing documents from structured source files whose content is exactly known. The evaluation pipeline reduces to a well-posed string comparison: the fidelity of reconstruction is measured as NED y , y , where y * is the original markdown source and y ˆ is the system's extracted output.

Definition (Ground Truth Fidelity): A document parsing system S is said to achieve ground truth fidelity r on template T if NED y , y , S (T)) ≥ r , where y * (T) denotes the source markdown of T and S (T) denotes the system's markdown output when given the rendered PDF of T as input.

## 1.2 Complexity Axes

Each template in the benchmark is characterised along five structural axes. The complexity assigned to each axis is drawn from the three-level scheme defined in Section 2.

## 2. Template Taxonomy

## 2.1 Element Categories and Complexity Levels

The benchmark covers five element categories at three complexity levels each, yielding 15 individual templates. The structural properties of each level are summarised below.

Table 1: Benchmark template taxonomy. Complexity increases left to right within each element category.

| Element          | Complexity Level              | Complexity Level                    | Complexity Level                                    |
|------------------|-------------------------------|-------------------------------------|-----------------------------------------------------|
|                  | L1- Simple                    | L2- Moderate                        | L3- Complex                                         |
| Nested Lists     | 2 levels, single  type        | 3 levels, mixed types,  bold/italic | 4+ levels, inline code,  α- formulas                |
| Tables           | 3×3, plain text               | 5-6 cols, numeric, multi- line      | Merged cells,  F$_{1}$ = 2 PR P+ $_{R}$,  Unicode ≥ |
| Inline  Formulas | 𝑥 2 , 𝑎$_{𝑖}$ , 1-2 per  para | α , Greek, 3-5 per para             | P ( 𝑦 &#124; x ) , w $^{⊤}$, 5+ per para            |
| Block  Formulas  | Single equation               | Aligned derivation,  ∑ notation     | Matrix  [ · ] , piecewise                           |
| Mixed  Layouts   | Heading + para + table        | H1-H3, table, list,  formula        | All elements, interleaved, 1.5- 2 pp                |

## 2.2 Combined Stress-Test Documents

## 2.2.1 Construction Approach

In addition to the 15 isolated templates, three combined documents are constructed-one per complexity level-by assembling all five element types within a single continuous document. The combined L3 document, which this template exemplifies, is the primary stress test for cross-element failure analysis.

## 2.2.2 Evaluation Significance

The combined documents expose failure interactions that are invisible in isolated templates. A system that handles tables and block formulas correctly in isolation may fail when the two elements appear on the same page, because the layout segmentation stage must simultaneously assign distinct regions to two structurally different element types.

## 3. Evaluation Protocol

## 3.1 Scoring Pipeline

For each template T$\_{k}$ and system S$\_{j}$ , the scoring procedure is as follows:

## · Element detection

- 1. Parse the system output ˆ y$\_{jk}$ using a reference markdown parser
- Extract each structural element: headings, paragraphs, tables, lists, formulas
- Assign each extracted element a type label ˆ t ∈ T
- 2. Align extracted elements to ground truth elements using the Hungarian algorithm
- Compute pairwise similarity sim (e$\_{i}$ , ˆ e$\_{j}$ ) for all element pairs
- Match on maximum weight bipartite assignment: sim threshold τ = 0.5

## · Content scoring

- 1. For each matched pair (e$\_{i}$ , ˆ e$\_{j}$ ), compute NED (e$\_{i}$ , ˆ e$\_{j}$ )
- For tables: compute cell-level NED averaged across the full grid
- For formulas: apply token-level comparison after LaTeX normalisation using pylatexenc
- 2. Aggregate scores per element type and per document
- Macro-average across templates: S$\_{type}$ = 1 | T | ∑$\_{k}$ S$\_{type}$ jk
- Report S ± σ to quantify variance across the test set

## 3.2 Block Formula Reconstruction

Block formula reconstruction is evaluated using a two-stage criterion. The first stage checks structural detection: was the display equation identified as a formula region at all? The second stage checks content fidelity, conditioned on correct detection. The joint score is:

$$S _ { f o r m u l a } = S _ { d e t e c t } \cdot S _ { c o n t e n t }$$

where S$\_{detect}$ ∈ {0, 1} is binary and S$\_{content}$ = NED (y$\_{formula}$ , ˆ y$\_{formula}$ ).

The attention-weighted aggregation of formula scores across a document of K formulas is:

$$\bar { S } _ { d o c } = \frac { \sum _ { k = 1 } ^ { K } w _ { k } \cdot S _ { k } } { \sum _ { k = 1 } ^ { K } w _ { k } } , \quad w _ { k } = \frac { | y _ { k } ^ { * } | } { \sum _ { j } | y _ { j } ^ { * } | }$$

This weighting scheme assigns higher importance to longer, more complex formulas, which are both harder to reconstruct and more consequential for downstream tasks such as semantic search over scientific literature.

## 