# Structural Reconstruction in Document Parsing: A Formal Analysis  

# 1. Theoretical Framework  

# 1.1 Problem Formulation  

Let $\mathcal{D}$ denote the space of rendered document pages and $\mathcal{M}$ the space of structured markdown representations. A document parsing system $\mathcal{S} : \mathcal{D} \rightarrow \mathcal{M}$ maps each page image $\mathbf{x} \in \mathcal{D}$ to a predicted structured output $\hat{\mathbf{y}} \in \mathcal{M}$. For all $\mathbf{x} \in \mathcal{D}$, the ideal mapping $f^* : \mathbf{x} \mapsto \mathbf{y}^*$ is defined by the original source document; evaluation measures how closely $\mathcal{S}$ approximates $f^*$ under a fidelity criterion $\rho(\mathbf{y}^*, \hat{\mathbf{y}})$.  

The posterior probability that a region $r$ has label $\ell$ given image evidence $\mathbf{x}$ is $P(\ell|\mathbf{x},r)$, modelled as $\sigma(\mathbf{w}_{\ell}^{\top}\phi(\mathbf{x},r)+b_{\ell})$, where $\phi(\mathbf{x},r)\in\mathbb{R}^{d}$ is the region feature vector and $\sigma(z)=\frac{1}{1+e^{-z}}$. The full conditional distribution $P(\mathbf{y}|\mathbf{x})$ factorises over detected regions as $\prod_{r\in R(\mathbf{x})}P(\ell_{r}|\mathbf{x},r)$, with independence assumed across non-overlapping regions. For sequences of regions in reading order, the joint probability is $\prod_{t=1}^{T}P(y_{t}|y_{<t},\mathbf{x})$, which introduces the autoregressive dependency exploited by VLM decoders.  

Definition (Structural Fidelity): A system $\mathcal{S}$ achieves structural fidelity $\rho$ on document $d$ if NED($\mathbf{y}^*(d)$, $\mathcal{S}(d)$) $\geq \rho$, where NED($\mathbf{g}$, $\mathbf{p}$) = $1 - \frac{\text{ED}(\mathbf{g},\mathbf{p})}{\max(|\mathbf{g}|,|\mathbf{p}|)}$ and $\text{ED}(\cdot,\cdot)$ denotes the Levenshtein distance over character sequences.  

# 1.2 Attention-Based Extraction  

The scaled dot-product attention mechanism used in VLM decoders computes:  

$$
\mathrm { A t t e n t i o n } ( Q , K , V ) = \mathrm { s o f t m a x } \left( \frac { Q K ^ { \top } } { \sqrt { d _ { k } } } \right) V
$$  

The query, key, and value matrices are obtained via learned linear projections of the input $X \in \mathbb{R}^{n \times d_{\text{model}}}$.  

$$
\begin{array} { r l } { \left[ \begin{array} { l } { Q } \\ { K } \\ { V } \end{array} \right] = \left[ \begin{array} { l } { W _ { Q } } \\ { W _ { K } } \\ { W _ { V } } \end{array} \right] X , \qquad W _ { Q } , W _ { K } , W _ { V } \in \mathbb { R } ^ { d _ { k } \times d _ { \mathrm { m o d e l } } } } \end{array}
$$  

The multihead variant computes $\mathbf{MHA}(\mathbf{Q},\mathbf{K},\mathbf{V})=\operatorname{Concat}(h_{1},\ldots,h_{H})\mathbf{W}^{O}$, where each head $h_{i}=\operatorname{Attention}(\mathbf{Q}\mathbf{W}_{i}^{Q},\mathbf{K}\mathbf{W}_{i}^{K},\mathbf{V}\mathbf{W}_{i}^{V})$ operates in a subspace of dimension $d_{k}=d_{\mathrm{model}}/H$. The total parameter count across all projection matrices is $\sum_{i=1}^{H}(d_{\mathrm{model}}\cdot d_{k}+d_{k}\cdot d_{\mathrm{model}})=2Hd_{k}d_{\mathrm{model}}$, which scales linearly with both $H$ and $d_{\mathrm{model}}$.  

# 2. System Taxonomy and Failure Analysis  

# 2.1 Architectural Classification  

The systems evaluated in this benchmark span three paradigms. Their architectural properties and known failure modes are structured below.  

# - Pipeline Systems  

1. Layout detection stage  

- Region proposal using anchor-free detector DINO-based
a. Backbone produces feature maps at scale $\frac{1}{4}$, $\frac{1}{8}$, $\frac{1}{16}$ of input resolution
b. Detection head applies NMS with IoU threshold $\tau_{\mathrm{nms}} = 0.5$ to suppress overlaps

- Region classification assigns label $\ell \in \{\text{text}, \text{table}, \text{figure}, \text{formula}\}$
a. Softmax output: $P(\ell | \mathbf{x}, r) = \frac{e^{z\ell}}{\sum_{k} e^{z_k}}$ over logit vector $\mathbf{z}$
b. Confidence threshold $\text{conf\_thresh} = 0.35$ determines accepted detection  

2. Per-region extraction with specialised models  

- Text via PaddleOCR or Tesseract depending on document origin
a. Character error rate CER = $\frac{S+D+I}{N}$ where $S, D, I$ are substitutions, deletions, insertions
b. Language model rescoring: beam search with width beam_size = 5
- Tables via TATR structure recognition. TATR predicts row and column separators independently, then infers the cell grid from their intersections. This two-stage approach fails when separator lines are visually absent.
a. Cell content assigned by spatial overlap: cell$_{ij}$ ← argmax$_t$ IoU$(b_t, b_{ij})$
b. Merged cells detected via colspan / rowspan heuristics on separator gaps  

# - Vision-Language Model Systems  

1. Visual encoding pipeline  

- Image tokenised at resolution $448\times448$ with patch size $14\times14$

a. Produces $\frac{448^2}{14}=1024$ visual tokens per page

b. Positional encoding: PE($pos,2i$) = sin($pos/10000^{2i}/d_{model}$)  

- Visual tokens concatenated with task prompt tokens [IMG] ... [IMG]

Extract markdown:  

a. Combined sequence passed to decoder with max_new_tokens = 4096

b. Output constrained to markdown vocabulary via $logit\_bias$ where supported  

2. Decoding and post-processing  

- Autoregressive generation: $P(\mathbf{y}|\mathbf{x}) = \prod_{t=1}^{T} P(y_t|y_{<t}, \mathbf{x})$

a. Greedy decoding used for deterministic evaluation: $\hat{y}_t = \arg\max_v P(v|y_{<t}, \mathbf{x})$

b. Hallucination detection via repetition Penalty = 1.2 and entropy monitoring  

# - Hybrid Systems  

1. Detection-extraction split  

- Pipeline layout model produces bounding boxes with confidence $c_{r} \in [0,1]$
a. Regions with $c_{r} \geq \tau_{\text{high}} = 0.8$ routed to fast pipeline extractor
b. Regions with $c_{r} < \tau_{\text{high}}$ routed to VLM: $\mathbb{E}[\text{NED}]$ improves by +8.2 pp on formula regions

- VLM receives cropped region image plus type label as conditioning context
a. Type-conditioned prompt: Extract the {label} from this image as
    markdown:

b. Output merged into global document tree by spatial ordering on $\mathbf{b}_{r} = (x_{1}, y_{1}, x_{2}, y_{2})$  

# 2.2 Benchmark Results  

The table below reports per-element $F_{1}$ scores for all evaluated systems. Performance on formula elements is reported separately for inline and block categories due to their substantially different failure modes. Values $\geq$ 85.0 exceed the strong baseline threshold; missing entries ($-$) indicate the system does not support that element type.  

<table><thead><tr><td rowspan="2">System</td><td rowspan="2">Paradigm</td><td colspan="3">Structural Elements</td><td colspan="2">Formula Handling</td></tr><tr><td>Tables</td><td>Lists</td><td>Headings</td><td>Inlinie</td><td>Block</td></tr></thead><tbody><tr><td>Docling 2.0</td><td>Pipeline</td><td>84.3</td><td>91.2</td><td>96.5</td><td>61.4</td><td>45.7</td></tr><tr><td>MinerU 1.3</td><td>Pipeline</td><td>86.1</td><td>89.7</td><td>95.8</td><td>58.9</td><td>42.3</td></tr><tr><td>SmolDocling</td><td>VLM</td><td>79.4</td><td>85.3</td><td>93.1</td><td>74.2</td><td>68.5</td></tr><tr><td>MonkeyOCR</td><td>Hybrid</td><td>88.7</td><td>90.1</td><td>97.2</td><td>76.8</td><td>71.3</td></tr></tbody></table>  

Table 1: $F_{1}$ scores (%) on the synthetic benchmark. Values $\geq$ 85.0 exceed the strong baseline. Missing entries ($-$) indicate no formula support. Confidence interval $\pm$1.5% at the 95% level.   


<table><tr><td rowspan="2">System</td><td rowspan="2">Paradigm</td><td colspan="3">Structural Elements</td><td colspan="2">Formula Handling</td></tr><tr><td>Tables</td><td>Lists</td><td>Headings</td><td>Inline</td><td>Block</td></tr><tr><td>GOT-OCR 2.0</td><td>VLM</td><td>75.2</td><td>88.6</td><td>94.4</td><td>79.5</td><td>73.1</td></tr><tr><td>InternVL-Doc</td><td>VLM</td><td>80.1</td><td>87.4</td><td>95.0</td><td>81.2</td><td>75.6</td></tr><tr><td>LayoutLMv3</td><td>Pipeline</td><td>82.5</td><td>90.3</td><td>97.0</td><td>—</td><td>—</td></tr><tr><td>Nougat 0.1</td><td>VLM</td><td>71.3</td><td>83.1</td><td>92.6</td><td>82.4</td><td>78.9</td></tr></table>  

# 3. Scoring Methodology  

# 3.1 Composite Score Derivation  

# 3.1.1 Formula Reconstruction Score  

Block formula reconstruction is evaluated via a two-stage criterion. Let $S_{\text{detect}} \in \{0,1\}$ be binary detection success and $S_{\text{content}} = \text{NED}(\mathbf{y}_{\text{formula}}, \hat{\mathbf{y}}_{\text{formula}})$ be content fidelity. The joint score is:  

$$
S _ { \mathrm { f o r m u l a } } = S _ { \mathrm { d e t e c t } } \cdot S _ { \mathrm { c o n t e n t } }
$$  

Across a document containing $K$ block formulas, the length-weighted aggregate score is:  

$$
\bar { S } _ { \mathrm { d o c } } = \frac { \sum _ { k = 1 } ^ { K } w _ { k } \cdot S _ { k } } { \sum _ { k = 1 } ^ { K } w _ { k } } , \qquad w _ { k } = \frac { | \mathbf { y } _ { k } ^ { * } | } { \sum _ { j = 1 } ^ { K } | \mathbf { y } _ { j } ^ { * } | }
$$  

The activation function applied within the scoring model's hidden layers is:  

$$
f ( x ) = \left\{ \begin{array} { l l } { x } & { \mathrm { i f ~ } x > 0 } \\ { \alpha \left( e ^ { x } - 1 \right) } & { \mathrm { i f ~ } x \leq 0 } \end{array} \right.
$$  

with $\alpha = 1.0$ throughout all experiments.  

# 3.1.2 Forward Pass Decomposition  

The layer-wise computation for the scoring model follows the standard transformer residual structure. For layer $\ell$, the output $z^{(\ell)}$ is derived from input $x^{(\ell)}$ as:  

$$
a ^ { ( \ell ) } = \operatorname { L a y e r N o r m } \left( x ^ { ( \ell ) } \right)
$$  

$$
s ^ { ( \ell ) } = \mathrm { A t t e n t i o n } \Bigl ( a ^ { ( \ell ) } W _ { Q } , \ a ^ { ( \ell ) } W _ { K } , \ a ^ { ( \ell ) } W _ { V } \Bigr )
$$  

$$
r ^ { ( \ell ) } = x ^ { ( \ell ) } + s ^ { ( \ell ) }
$$  

$$
z ^ { ( \ell ) } = r ^ { ( \ell ) } + \mathrm { F F } \Bigl ( \mathrm { L a y e r N o r m } \Bigl ( r ^ { ( \ell ) } \Bigr ) \Bigr )
$$  

Each residual connection preserves the gradient path across layers, which is essential for stable training of deep scoring networks.  

# 3.2 Variance Analysis  

For a corpus of $N$ documents, the macro-averaged NED is $\bar{S} = \frac{1}{N} \sum_{i=1}^{N} \text{NED}(\mathbf{g}_i, \mathbf{p}_i)$, and the across-document variance is $\text{Var}(\bar{S}) = \frac{1}{N^2} \sum_{i=1}^{N} (S_i - \bar{S})^2$. The classifier $f : \mathbb{R}^d \to \mathcal{Y}$ assigns each document region $r$ a label $\hat{y} \in \mathcal{Y}$; the macro-F1 across label classes is $\bar{F}_1 = \frac{1}{|\mathcal{Y}|} \sum_{\ell \in \mathcal{Y}} F_1^\ell$, where $F_1^\ell = \frac{2P^\ell R^\ell}{P^\ell + R^\ell}$ and $P(y = \ell |\mathbf{x})$ is the model's predicted probability for class $\ell$. Confidence intervals are computed by bootstrap resampling with $B = 1000$ replications; the reported interval is $[\bar{S} - 1.96 \hat{\sigma}_B, \ \bar{S} + 1.96 \hat{\sigma}_B]$, where $\hat{\sigma}_B$ is the bootstrap standard deviation of the mean estimator.  