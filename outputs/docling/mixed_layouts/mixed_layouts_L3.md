## Methodology: Synthetic Benchmark Construction and Evaluation Framework

## 1. Motivation and Design Principles

## 1.1 Rationale for Synthetic Data

Evaluating document parsing systems on real-world corpora introduces a confounding variable: the ground truth itself must be approximated, since no authoritative machinereadable representation exists for most production documents. For all , the mapping from document image to structured output is undefined in the absence of a reference standard. This renders fair comparison between paradigms difficult, as disagreements between system output and reference may reflect errors in the reference rather than the system. x ∈ D f : x ↦ y ∗

The synthetic approach resolves this by constructing documents from structured source files whose content is exactly known. The evaluation pipeline reduces to a well-posed string comparison: the fidelity of reconstruction is measured as , where is the original markdown source and is the system's extracted output. NED( y , ) ∗ y ^ y ∗ y ^

Definition (Ground Truth Fidelity): A document parsing system is said to achieve ground truth fidelity on template if , where denotes the source markdown of and denotes the system's markdown output when given the rendered PDF of as input. S ρ T NED( y ( T ), S ( T )) ≥ ∗ ρ y ( T ) ∗ T S ( T ) T

## 1.2 Complexity Axes

Each template in the benchmark is characterised along five structural axes. The complexity assigned to each axis is drawn from the three-level scheme defined in Section 2.

## 2. Template Taxonomy

## 2.1 Element Categories and Complexity Levels

The benchmark covers five element categories at three complexity levels each, yielding 15 individual templates. The structural properties of each level are summarised below.

Table 1: Benchmark template taxonomy. Complexity increases left to right within each element category.

| Element         | Complexity Level         | Complexity Level                   | Complexity Level                           |
|-----------------|--------------------------|------------------------------------|--------------------------------------------|
| Element         | L1 -Simple               | L2 -Moderate                       | L3 -Complex                                |
| Nested Lists    | 2 levels, single type    | 3 levels, mixed types, bold/italic | 4+ levels, inline code, - formulas α       |
| Tables          | 3×3, plain text          | 5-6 cols, numeric, multi- line     | Merged cells, , Unicode ≥ F = 1 P + R 2 PR |
| Inline Formulas | , , 1-2 per para x 2 a i | , Greek, 3-5 per para σ α          | , , 5+ per para P ( y ∣ x ) w ⊤            |
| Block Formulas  | Single equation          | Aligned derivation, notation ∑     | Matrix , piecewise [ ⋅ ]                   |
| Mixed Layouts   | Heading + para + table   | H1-H3, table, list, formula        | All elements, interleaved, 1.5- 2 pp       |

## 2.2 Combined Stress-Test Documents

## 2.2.1 Construction Approach

In addition to the 15 isolated templates, three combined documents are constructed - one per complexity level - by assembling all five element types within a single continuous document. The combined L3 document, which this template exemplifies, is the primary stress test for cross-element failure analysis.

## 2.2.2 Evaluation Significance

The combined documents expose failure interactions that are invisible in isolated templates. A system that handles tables and block formulas correctly in isolation may fail when the two elements appear on the same page, because the layout segmentation stage must simultaneously assign distinct regions to two structurally different element types.

## 3. Evaluation Protocol

## 3.1 Scoring Pipeline

For each template and system , the scoring procedure is as follows: T k S j

## Element detection

1. Parse the system output using a reference markdown parser y ^ jk
2. Extract each structural element: headings, paragraphs, tables, lists, formulas
3. Assign each extracted element a type label ∈ t ^ T
2. Align extracted elements to ground truth elements using the Hungarian algorithm
5. Compute pairwise similarity for all element pairs sim( e , ) i e ^ j
6. Match on maximum weight bipartite assignment: threshold sim τ = 0.5

## Content scoring

1. For each matched pair , compute ( e , ) i e ^ j NED( e , ) i e ^ j
2. For tables: compute cell-level NED averaged across the full grid
3. For formulas: apply token-level comparison after LaTeX normalisation using pylatexenc
2. Aggregate scores per element type and per document
5. Macro-average across templates: = S ˉ type S ∣ T ∣ 1 ∑ k jk type
6. Report to quantify variance across the test set ± S ˉ σ

## 3.2 Block Formula Reconstruction

Block formula reconstruction is evaluated using a two-stage criterion. The first stage checks structural detection: was the display equation identified as a formula region at all? The second stage checks content fidelity, conditioned on correct detection. The joint score is:

$$S _ { f o r m u l a } = S _ { d e t e c t } \cdot S _ { c o n t e n t }$$

where is binary and . S detect  ∈ {0, 1} S content  = NED( y , ) formula ∗ y ^ formula

The attention-weighted aggregation of formula scores across a document of formulas is: K

$$\bar { S } _ { d o c } = \frac { \sum _ { k = 1 } ^ { K } w _ { k } \cdot S _ { k } } { \sum _ { k = 1 } ^ { K } w _ { k } } , \quad w _ { k } = \frac { | y _ { k } ^ { * } | } { \sum _ { j } | y _ { j } ^ { * } | }$$

This weighting scheme assigns higher importance to longer, more complex formulas, which are both harder to reconstruct and more consequential for downstream tasks such as semantic search over scientific literature.