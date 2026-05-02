## Structural Reconstruction in Document Parsing: A Formal Analysis

## 1. Theoretical Framework

## 1.1 Problem Formulation

Let denote the space of rendered document pages and the space of structured markdown representations. A document parsing system maps each page image to a predicted structured output . For all , the ideal mapping is defined by the original source document; evaluation measures how closely approximates under a fidelity criterion . D M S : D → M x ∈ D ∈ y ^ M x ∈ D f : ∗ x ↦ y ∗ S f ∗ ρ ( y , ) ∗ y ^

The posterior probability that a region has label given image evidence is , modelled as , where is the region feature vector and . The full conditional distribution factorises over detected regions as , with independence assumed across non-overlapping regions. For sequences of regions in reading order, the joint probability is , which introduces the autoregressive dependency exploited by VLM decoders. r ℓ x P (ℓ∣ x , r ) σ ( w ϕ ( x , r ) + ℓ ⊤ b ℓ ) ϕ ( x , r ) ∈ R d σ ( z ) = 1+ e -z 1 P ( y ∣ x ) P (ℓ ∣ x , r ) ∏ r ∈ R ( x ) r P ( y ∣ y , x ) ∏ t =1 T t &lt; t

Definition (Structural Fidelity): A system achieves structural fidelity on document if , where and denotes the Levenshtein distance over character sequences. S ρ d NED( y ( d ), S ( d )) ≥ ∗ ρ NED( g , p ) = 1 max(∣ g ∣,∣ p ∣) ED( g , p ) ED(⋅, ⋅)

## 1.2 Attention-Based Extraction

The scaled dot-product attention mechanism used in VLM decoders computes:

$$A t t e n t i o n ( Q , K , V ) = \text {softmax} \left ( \frac { Q K ^ { \top } } { \sqrt { d _ { k } } } \right ) V$$

The query, key, and value matrices are obtained via learned linear projections of the input : X ∈ R n × d model

$$\begin{bmatrix} Q \\ K \\ V \end{bmatrix} = \begin{bmatrix} W _ { Q } \\ W _ { K } \\ W _ { V } \end{bmatrix} X , \quad W _ { Q } , W _ { K } , W _ { V } \in \mathbb { R } ^ { d _ { k } \times d _ { m o d e l } }$$

The multihead variant computes , where each head operates in a subspace of dimension . The total parameter count across all projection matrices is , which scales linearly with both and . MHA( Q , K , V ) = Concat( h , …, h ) W 1 H O h = i Attention( QW , KW , VW ) i Q i K i V d = k d / H model ( d ⋅ ∑ i =1 H model d + k d ⋅ k d model ) = 2 Hd d k model H d model

## 2. System Taxonomy and Failure Analysis

## 2.1 Architectural Classification

The systems evaluated in this benchmark span three paradigms. Their architectural properties and known failure modes are structured below.

## Pipeline Systems

1. Layout detection stage
2. Region proposal using anchor-free detector DINO-based
- a. Backbone produces feature maps at scale of input resolution , , 4 1 8 1 16 1
- b. Detection head applies with IoU threshold to suppress overlaps NMS τ nms  = 0.5
5. Region classification assigns label ℓ ∈ {text, table, figure, formula}
- a. Softmax output: over logit vector P (ℓ∣ x , r ) = e ∑ k z k e z ℓ z
- b. Confidence threshold conf\_thresh = 0.35 determines accepted detections
2. Per-region extraction with specialised models
9. Text via PaddleOCR or Tesseract depending on document origin
- a. Character error rate where are substitutions, deletions, insertions CER = N S + D + I S , D , I
- b. Language model rescoring: beam search with width beam\_size = 5
12. Tables via TATR structure recognition. TATR predicts row and column separators independently, then infers the cell grid from their intersections. This two-stage approach fails when separator lines are visually absent.
- a. Cell content assigned by spatial overlap: cell ← ij argmax IoU( b , b ) t t ij
- b. Merged cells detected via colspan / rowspan heuristics on separator gaps

## Vision-Language Model Systems

1. Visual encoding pipeline
2. Image tokenised at resolution 448×448 with patch size 14×14
- a. Produces visual tokens per page = 14 448 2 1024
- b. Positional encoding: PE( pos , 2 i ) = sin( pos /10000 ) 2 i / d model
5. Visual tokens concatenated with task prompt tokens [IMG] ... [/IMG] Extract markdown:
- a. Combined sequence passed to decoder with max\_new\_tokens = 4096
- b. Output constrained to markdown vocabulary via logit\_bias where supported
2. Decoding and post-processing
9. Autoregressive generation: P ( y ∣ x ) = P ( y ∣ y , x ) ∏ t =1 T t &lt; t
- a. Greedy decoding used for deterministic evaluation: = y ^ t argmax P ( v ∣ y , x ) v &lt; t
- b. Hallucination detection via repetition\_penalty = 1.2 and entropy monitoring

## Hybrid Systems

1. Detection-extraction split
2. Pipeline layout model produces bounding boxes with confidence c ∈ r [0, 1]
- a. Regions with routed to fast pipeline extractor c ≥ r τ high  = 0.8
- b. Regions with routed to VLM: improves by pp on formula regions c &lt; r τ high E [NED] +8.2
5. VLM receives cropped region image plus type label as conditioning context
- a. Type-conditioned prompt: Extract the {label} from this image as markdown:
- b. Output merged into global document tree by spatial ordering on b = r ( x , y , x , y ) 1 1 2 2

## 2.2 Benchmark Results

The table below reports per-element scores for all evaluated systems. Performance on formula elements is reported separately for inline and block categories due to their substantially different failure modes. Values ≥ 85.0 exceed the strong baseline threshold; missing entries (-) indicate the system does not support that element type. F 1

| System      | Paradigm   | Structural Elements   | Structural Elements   | Structural Elements   | Formula Handling   | Formula Handling   |
|-------------|------------|-----------------------|-----------------------|-----------------------|--------------------|--------------------|
|             |            | Tables                | Lists                 | Headings              | Inline             | Block              |
| Docling 2.0 | Pipeline   | 84.3                  | 91.2                  | 96.5                  | 61.4               | 45.7               |
| MinerU 1.3  | Pipeline   | 86.1                  | 89.7                  | 95.8                  | 58.9               | 42.3               |
| SmolDocling | VLM        | 79.4                  | 85.3                  | 93.1                  | 74.2               | 68.5               |
| MonkeyOCR   | Hybrid     | 88.7                  | 90.1                  | 97.2                  | 76.8               | 71.3               |

Table 1: scores (%) on the synthetic benchmark. Values ≥ 85.0 exceed the strong baseline. Missing entries (-) indicate no formula support. Confidence interval ±1.5% at the 95% level. F 1

| System       | Paradigm   | Structural Elements   | Structural Elements   | Structural Elements   | Formula Handling   | Formula Handling   |
|--------------|------------|-----------------------|-----------------------|-----------------------|--------------------|--------------------|
| System       | Paradigm   | Tables                | Lists                 | Headings              | Inline             | Block              |
| GOT-OCR 2.0  | VLM        | 75.2                  | 88.6                  | 94.4                  | 79.5               | 73.1               |
| InternVL-Doc | VLM        | 80.1                  | 87.4                  | 95.0                  | 81.2               | 75.6               |
| LayoutLMv3   | Pipeline   | 82.5                  | 90.3                  | 97.0                  | -                  | -                  |
| Nougat 0.1   | VLM        | 71.3                  | 83.1                  | 92.6                  | 82.4               | 78.9               |

## 3. Scoring Methodology

## 3.1 Composite Score Derivation

## 3.1.1 Formula Reconstruction Score

Block formula reconstruction is evaluated via a two-stage criterion. Let be binary detection success and be content fidelity. The joint score is: S detect ∈ {0, 1} S content  = NED( y , ) formula ∗ y ^ formula

$$S _ { f o r m u l a } = S _ { d e t e c t } \cdot S _ { c o n t e n t }$$

Across a document containing block formulas, the length-weighted aggregate score is: K

$$\bar { S } _ { d o c } = \frac { \sum _ { k = 1 } ^ { K } w _ { k } \cdot S _ { k } } { \sum _ { k = 1 } ^ { K } w _ { k } } , \quad w _ { k } = \frac { | y _ { k } ^ { * } | } { \sum _ { j = 1 } ^ { K } | y _ { j } ^ { * } | }$$

The activation function applied within the scoring model's hidden layers is:

$$f ( x ) = \begin{cases} x & \text {if } x > 0 \\ \alpha \left ( e ^ { x } - 1 \right ) & \text {if } x \leq 0 \end{cases}$$

with throughout all experiments. α = 1.0

## 3.1.2 Forward Pass Decomposition

The layer-wise computation for the scoring model follows the standard transformer residual structure. For layer , the output is derived from input as: ℓ z (ℓ) x (ℓ)

(

)

$$a ^ { ( \ell ) } = L a v e r N o r m \left ( x ^ { ( \ell ) } \right )$$

$$s ^ { ( \ell ) } = A t t e n t i o n \left ( a ^ { ( \ell ) } W _ { Q } , \ a ^ { ( \ell ) } W _ { K } , \ a ^ { ( \ell ) } W _ { V } \right )$$

$$r ^ { ( \ell ) } = x ^ { ( \ell ) } + s ^ { ( \ell ) }$$

$$z ^ { ( \ell ) } = r ^ { ( \ell ) } + F F \left ( L a v e r N o r m ( r ^ { ( \ell ) } ) \right )$$

Each residual connection preserves the gradient path across layers, which is essential for stable training of deep scoring networks.

## 3.2 Variance Analysis

For a corpus of documents, the macro-averaged NED is , and the across-document variance is . The classifier assigns each document region a label ; the macro-F1 across label classes is , where and is the model's predicted probability for class . Confidence intervals are computed by bootstrap resampling with replications; the reported interval is , where is the bootstrap standard deviation of the mean estimator. N = S ˉ NED( g , p ) N 1 ∑ i =1 N i i Var( ) = S ˉ ( S -N 2 1 ∑ i =1 N i ) S ˉ 2 f : R → d Y r ∈ y ^ Y = F ˉ 1 F ∣ Y ∣ 1 ∑ ℓ∈ Y 1 ℓ F 1   = ℓ P + R ℓ ℓ 2 P R ℓ ℓ P ( y = ℓ∣ x ) ℓ B = 1000 [ -S ˉ 1.96 , + σ ^ B S ˉ 1.96 ] σ ^ B σ ^ B