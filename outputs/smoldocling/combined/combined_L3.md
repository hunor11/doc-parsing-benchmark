## Structural Reconstruction in Document Parsing: A Formal Analysis

## 1. Theoretical Framework

## 1.1 Problem Formulation

Let denote the space of rendered document pages and the space of structured markdown representations. A document parsing system maps each page image x D to a predicted structured output y 2 M. For all x D , the ideal mapping f : x 1 y 2 is defined by the original source document; evaluation measures how closely S approximates f 2 under a fidelity criterion y 2 y 2 .

The posterior probability that a region r has label given image evidence is is P (y x r), modelled as where , where is the region feature vector and . The full conditional distribution factorises over detected regions as , with independence assumed across non-overlapping regions. For sequences of regions in reading order, the joint probability is , which introduces the autoregressive dependency exploited by VLM decoders.

Definition (Structural Fidelity): A system achieves structural fidelity on document d if NED (y 2 d), S (d)) 2 p, where NED (g, p) 2 1-ED (g, p) and ED (··) denotes the Levenshtein distance over character sequences.

## 1.2 Attention-Based Extraction

The scaled dot-product attention mechanism used in VLM decoders computes:

$$\text {Attention} ( Q , K , V ) = \text {softmax} \left ( \frac { Q K ^ { \top } } { \sqrt { d _ { k } } } \right ) V$$

The query, key, and value matrices are obtained via learned linear projections of the input X 2 R n × d $\_{model}$;

$$\begin{bmatrix} Q \\ K \\ V \end{bmatrix} = \begin{bmatrix} W _ { Q } \\ W _ { K } \\ W _ { V } \end{bmatrix} X , \quad W _ { Q } , W _ { K } , W _ { V } \in \mathbb { R } ^ { d _ { k } \times d _ { model } }$$

The multihead variant computes MHA (Q, K, V) = Concat (h 1, . . . , h H ) W O , where each head h i = Attention (QW Q i , KW K i , VW V i ) operates in a subspace of dimension d k = d model / H . The total parameter count across all projection matrices is ∑ H i = 1 ( d model / d k + d k · d model ) = 2 Hd k d model , which scales linearly with both H and d model .

## 2. System Taxonomy and Failure Analysis

## 2.1 Architectural Classification

The systems evaluated in this benchmark span three paradigms. Their architectural properties and known failure modes are structured below.

## · Pipeline Systems

- 1. Layout detection stage
- Region proposal using anchor-free detector DINO-based
- a. Backbone produces feature maps at scale 1 4, 1 8, 1 16 of input resolution
- b. Detection head applies NMS with IoU threshold τ nms = 0.5 to suppress overlaps
- Region classification assigns label ℓ ∈ { text, table, figure, formula }
- a. Softmax output: P (ℓ| x, r) = e ℓ k e ℓ k over logit vector z
- b. Confidence threshold conf\_thresh = 0.35 determines accepted detections
- 2. Per-region extraction with specialised models
- Text via Paddle0CR or Tesseract depending on document origin
- a. Character error rate CER = S+D+I N where S, D, I are substitutions, deletions, insertions
- b. Language model rescoring: beam search with width beam\_size = 5
- Tables via TATR structure recognition. TATR predicts row and column separators independently, then infers the cell grid from their intersections. This two-stage approach fails when separator lines are visually absent.
- a. Cell content assigned by spatial overlap: cell\_ij ← argmax$\_{t}$ IoU ( b t, b ij )
- b. Merged cells detected via colspan / rowspan heuristics on separator gaps

## · Vision-Language Model Systems

- 1. Visual encoding pipeline
- Image tokenised at resolution 448×448 with patch size 14×14
- a. Produces 448 14 2 = 1024 visual tokens per page
- b. Positional encoding: PE (pos, 2 i) = sin (pos/ 10000 2 i/ d model )

- Visual tokens concatenated with task prompt tokens [IMG] ... [/IMG] Extract markdown:
- a. Combined sequence passed to decoder with max\_new\_tokens = 4096
- b. Output constrained to markdown vocabulary via logit\_bias where supported
- 2. Decoding and post-processing
- Autoregressive generation: P (y | x) = ∏ T t=1 P (y t | y
- a. Greedy decoding used for deterministic evaluation: ˆ t = argmax$\_{t}$ P (y | y
- b. Hallucination detection via repetition\_penalty = 1.2 and entropy monitoring

## Hybrid Systems

- 1. Detection-extraction split
- Pipeline layout model produces bounding boxes with confidence c$\_{r}$ ∈ [0, 1]
- a. Regions with c$\_{r}$ ≥ t high = 0.8 routed to fast pipeline extractor
- b. Regions with c$\_{r}$
- VLM receives cropped region image plus type label as conditioning context
- a. Type-conditioned prompt: Extract the {label} from this image as markdown:
- b. Output merged into global document tree by spatial ordering on b$\_{r}$ = (x$\_{1}$ , y$\_{1}$ , x$\_{2}$ , y$\_{2}$)

## 2.2 Benchmark Results

The table below reports per-element F$\_{1}$ scores for all evaluated systems. Performance on formula elements is reported separately for inline and block categories due to their substantially different failure modes. Values ≥ 85.0 exceed the strong baseline threshold; missing entries (-) indicate the system does not support that element type.

| System      | Paradigm   | Structural Elements   | Structural Elements   | Structural Elements   | Formula Handling   | Formula Handling   |
|-------------|------------|-----------------------|-----------------------|-----------------------|--------------------|--------------------|
|             |            | Tables                | Lists                 | Headings              | Inline             | Block              |
| Docling 2.0 | Pipeline   | 84.3                  | 91.2                  | 96.5                  | 61.4               | 45.7               |
| MinerU 1.3  | Pipeline   | 86.1                  | 89.7                  | 95.8                  | 58.9               | 42.3               |
| SmolDocling | VLM        | 79.4                  | 85.3                  | 93.1                  | 74.2               | 68.5               |
| MonkeyOCR   | Hybrid     | 88.7                  | 90.1                  | 97.2                  | 76.8               | 71.3               |

Table 1: F$\_{1}$ scores (%) on the synthetic benchmark. Values 85.0 exceed the strong baseline. Missing entries (-) indicate no formula support. Confidence interval 1.5% at the 95% level.

| System       | Paradigm   | Structural Elements   | Structural Elements   | Structural Elements   | Formula Handling   | Formula Handling   |
|--------------|------------|-----------------------|-----------------------|-----------------------|--------------------|--------------------|
|              |            | Tables                | Lists                 | Headings              | Inline             | Block              |
| GOT-OCR 2.0  | VLM        | 75.2                  | 88.6                  | 94.4                  | 79.5               | 73.1               |
| InternVL-Doc | VLM        | 80.1                  | 87.4                  | 95.0                  | 81.2               | 75.6               |
| LayoutLMv3   | Pipeline   | 82.5                  | 90.3                  | 97.0                  | -                  | -                  |
| Nougat 0.1   | VLM        | 71.3                  | 83.1                  | 92.6                  | 82.4               | 78.9               |

## 3. Scoring Methodology

## 3.1 Composite Score Derivation

## 3.1.1 Formula Reconstruction Score

Block formula reconstruction is evaluated via a two-stage criterion. Let S$\_{detect}$ 0, 1 be binary detection success and S$\_{content}$ 0 NED(y$\_{formula}$ , ˆ y$\_{formula}$) be content fidelity. The joint score is:

$$S _ { f o r m u l a } = S _ { d e t e c t } \cdot S _ { c o n t e n t }$$

Across a document containing K block formulas, the length-weighted aggregate score is:

$$\tilde { S } _ { d o c } = \frac { \sum _ { k = 1 } ^ { K } w _ { k } \cdot S _ { k } } { \sum _ { k = 1 } ^ { K } w _ { k } } , \quad w _ { k } = \frac { | y _ { k } ^ { * } | } { \sum _ { j = 1 } ^ { K } | y _ { j } ^ { * } | }$$

The activation function applied within the scoring model's hidden layers is:

$$f ( x ) = \begin{cases} x & \text {if $x>0$} \\ \alpha ( e ^ { x } - 1 ) & \text {if $x\leq 0$} \end{cases}$$

with 1 0 = throughout all experiments.

## 3.1.2 Forward Pass Decomposition

The layer-wise computation for the scoring model follows the standard transformer residual structure. For layer 0, the output z(t) is derived from input x(t) as:

$$a ^ { ( t ) } = \text {LayerNorm} \left ( x ^ { ( t ) } \right )$$

$$s ^ { ( t ) } = \text {Attention} \left ( a ^ { ( t ) } W _ { Q } , \, a ^ { ( t ) } W _ { K } , \, a ^ { ( t ) } W _ { V } \right )$$

$$r ^ { ( t ) } = x ^ { ( t ) } + s ^ { ( t ) }$$

$$z ^ { ( t ) } = r ^ { ( t ) } + \text {FF} \left ( \text {LayerNorm} \left ( r ^ { ( t ) } \right ) \right )$$

Each residual connection preserves the gradient path across layers, which is essential for stable training of deep scoring networks.

## 3.2 Variance Analysis

For a corpus of N documents, the macro-averaged NED is ˆ S = 1 N i=1 NED(g$\_{i}$, p$\_{i}$), and the across-document variance is Var(ˆ S) = 1 N i=1 (S$\_{i}$-S)$^{2}$. The classifier f : R d → Y assigns each document region r a label ˆ y ∈ Y ; the macro-F1 across label classes is ˆ F$\_{1}$ = 1 | y | ∑$\_{ℓ}$ ∈ $\_{y}$F$\_{1}$ , where F$\_{1}$ = 2 P $^{'}$R$\_{1}$ P$^{'}$+ R$\_{1}$ and P (y = ℓ | x ) is the model's predicted probability for class ℓ . Confidence intervals are computed by bootstrap resampling with B = 1000 replications; the reported interval is [ ˆ S - 1.96 ˆ σ$\_{B}$ , ˆ S + 1.96 ˆ σ$\_{B}$ ] , where ˆ σ$\_{B}$ is the bootstrap standard deviation of the mean estimator.