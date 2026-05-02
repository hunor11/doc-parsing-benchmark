# Structural Reconstruction in Document Parsing: A Formal Analysis

## 1. Theoretical Framework

### 1.1 Problem Formulation

Let $\mathcal{D}$ denote the space of rendered document pages and $\mathcal{M}$ the space of structured markdown representations. A document parsing system $\mathcal{S} : \mathcal{D} \to \mathcal{M}$ maps each page image $\mathbf{x} \in \mathcal{D}$ to a predicted structured output $\hat{\mathbf{y}} \in \mathcal{M}$. For all $\mathbf{x} \in \mathcal{D}$, the ideal mapping $f^* : \mathbf{x} \mapsto \mathbf{y}^*$ is defined by the original source document; evaluation measures how closely $\mathcal{S}$ approximates $f^*$ under a fidelity criterion $\rho(\mathbf{y}^*, \hat{\mathbf{y}})$.

The posterior probability that a region $r$ has label $\ell$ given image evidence $\mathbf{x}$ is $P(\ell | \mathbf{x}, r)$, modelled as $\sigma(\mathbf{w}_\ell^\top \phi(\mathbf{x}, r) + b_\ell)$, where $\phi(\mathbf{x}, r) \in \mathbb{R}^d$ is the region feature vector and $\sigma(z) = \frac{1}{1 + e^{-z}}$. The full conditional distribution $P(\mathbf{y} | \mathbf{x})$ factorises over detected regions as $\prod_{r \in R(\mathbf{x})} P(\ell_r | \mathbf{x}, r)$, with independence assumed across non-overlapping regions. For sequences of regions in reading order, the joint probability is $\prod_{t=1}^{T} P(y_t | y_{<t}, \mathbf{x})$, which introduces the autoregressive dependency exploited by VLM decoders.

> **Definition (Structural Fidelity):** A system $\mathcal{S}$ achieves structural fidelity $\rho$ on document $d$ if $\text{NED}(\mathbf{y}^*(d), \mathcal{S}(d)) \geq \rho$, where $\text{NED}(\mathbf{g}, \mathbf{p}) = 1 - \frac{\text{ED}(\mathbf{g}, \mathbf{p})}{\max(|\mathbf{g}|, |\mathbf{p}|)}$ and $\text{ED}(\cdot, \cdot)$ denotes the Levenshtein distance over character sequences.

### 1.2 Attention-Based Extraction

The scaled dot-product attention mechanism used in VLM decoders computes:

$$\text{Attention}(Q, K, V) = \text{softmax}\!\left(\frac{QK^\top}{\sqrt{d_k}}\right)V$$

The query, key, and value matrices are obtained via learned linear projections of the input $X \in \mathbb{R}^{n \times d_{\text{model}}}$:

$$\begin{bmatrix} Q \\ K \\ V \end{bmatrix} = \begin{bmatrix} W_Q \\ W_K \\ W_V \end{bmatrix} X, \qquad W_Q, W_K, W_V \in \mathbb{R}^{d_k \times d_{\text{model}}}$$

The multihead variant computes $\text{MHA}(\mathbf{Q}, \mathbf{K}, \mathbf{V}) = \text{Concat}(h_1, \ldots, h_H)\mathbf{W}^O$, where each head $h_i = \text{Attention}(\mathbf{Q}\mathbf{W}_i^Q, \mathbf{K}\mathbf{W}_i^K, \mathbf{V}\mathbf{W}_i^V)$ operates in a subspace of dimension $d_k = d_{\text{model}} / H$. The total parameter count across all projection matrices is $\sum_{i=1}^{H}(d_{\text{model}} \cdot d_k + d_k \cdot d_{\text{model}}) = 2Hd_kd_{\text{model}}$, which scales linearly with both $H$ and $d_{\text{model}}$.

---

## 2. System Taxonomy and Failure Analysis

### 2.1 Architectural Classification

The systems evaluated in this benchmark span three paradigms. Their architectural properties and known failure modes are structured below.

- **Pipeline Systems**
  1. Layout detection stage
     - Region proposal using anchor-free detector `DINO-based`
       a. Backbone produces feature maps at scale $\frac{1}{4}, \frac{1}{8}, \frac{1}{16}$ of input resolution
       b. Detection head applies $\text{NMS}$ with IoU threshold $\tau_{\text{nms}} = 0.5$ to suppress overlaps
     - Region classification assigns label $\ell \in \{\text{text}, \text{table}, \text{figure}, \text{formula}\}$
       a. Softmax output: $P(\ell | \mathbf{x}, r) = \frac{e^{z_\ell}}{\sum_{k} e^{z_k}}$ over logit vector $\mathbf{z}$
       b. Confidence threshold `conf_thresh = 0.35` determines accepted detections
  2. Per-region extraction with specialised models
     - Text via `PaddleOCR` or `Tesseract` depending on document origin
       a. Character error rate $\text{CER} = \frac{S + D + I}{N}$ where $S, D, I$ are substitutions, deletions, insertions
       b. Language model rescoring: beam search with width `beam_size = 5`
     - Tables via TATR structure recognition. TATR predicts row and column separators independently, then infers the cell grid from their intersections. This two-stage approach fails when separator lines are visually absent.
       a. Cell content assigned by spatial overlap: $\text{cell}_{ij} \leftarrow \text{argmax}_{t} \, \text{IoU}(b_t, b_{ij})$
       b. Merged cells detected via `colspan`/`rowspan` heuristics on separator gaps

- **Vision-Language Model Systems**
  1. Visual encoding pipeline
     - Image tokenised at resolution `448×448` with patch size `14×14`
       a. Produces $\frac{448}{14}^2 = 1024$ visual tokens per page
       b. Positional encoding: $\text{PE}(pos, 2i) = \sin(pos / 10000^{2i/d_{\text{model}}})$
     - Visual tokens concatenated with task prompt tokens `[IMG] ... [/IMG] Extract markdown:`
       a. Combined sequence passed to decoder with `max_new_tokens = 4096`
       b. Output constrained to markdown vocabulary via `logit_bias` where supported
  2. Decoding and post-processing
     - Autoregressive generation: $P(\mathbf{y} | \mathbf{x}) = \prod_{t=1}^{T} P(y_t | y_{<t}, \mathbf{x})$
       a. Greedy decoding used for deterministic evaluation: $\hat{y}_t = \text{argmax}_{v} P(v | y_{<t}, \mathbf{x})$
       b. Hallucination detection via `repetition_penalty = 1.2` and entropy monitoring

- **Hybrid Systems**
  1. Detection-extraction split
     - Pipeline layout model produces bounding boxes with confidence $c_r \in [0, 1]$
       a. Regions with $c_r \geq \tau_{\text{high}} = 0.8$ routed to fast pipeline extractor
       b. Regions with $c_r < \tau_{\text{high}}$ routed to VLM: $\mathbb{E}[\text{NED}]$ improves by $+8.2$ pp on formula regions
     - VLM receives cropped region image plus type label as conditioning context
       a. Type-conditioned prompt: `Extract the {label} from this image as markdown:`
       b. Output merged into global document tree by spatial ordering on $\mathbf{b}_r = (x_1, y_1, x_2, y_2)$

### 2.2 Benchmark Results

The table below reports per-element $F_1$ scores for all evaluated systems. Performance on formula elements is reported separately for inline and block categories due to their substantially different failure modes. Values ≥ 85.0 exceed the strong baseline threshold; missing entries (—) indicate the system does not support that element type.


| System       | Paradigm | Structural Elements — Tables | Structural Elements — Lists | Structural Elements — Headings | Formula Handling — Inline | Formula Handling — Block |
| ------------ | -------- | ---------------------------- | --------------------------- | ------------------------------ | ------------------------- | ------------------------ |
| Docling 2.0  | Pipeline | 84.3                         | 91.2                        | 96.5                           | 61.4                      | 45.7                     |
| MinerU 1.3   | Pipeline | 86.1                         | 89.7                        | 95.8                           | 58.9                      | 42.3                     |
| SmolDocling  | VLM      | 79.4                         | 85.3                        | 93.1                           | 74.2                      | 68.5                     |
| MonkeyOCR    | Hybrid   | 88.7                         | 90.1                        | 97.2                           | 76.8                      | 71.3                     |
| GOT-OCR 2.0  | VLM      | 75.2                         | 88.6                        | 94.4                           | 79.5                      | 73.1                     |
| InternVL-Doc | VLM      | 80.1                         | 87.4                        | 95.0                           | 81.2                      | 75.6                     |
| LayoutLMv3   | Pipeline | 82.5                         | 90.3                        | 97.0                           | —                         | —                        |
| Nougat 0.1   | VLM      | 71.3                         | 83.1                        | 92.6                           | 82.4                      | 78.9                     |


_Table 1: $F_1$ scores (%) on the synthetic benchmark. Values ≥ 85.0 exceed the strong baseline. Missing entries (—) indicate no formula support. Confidence interval ±1.5% at the 95% level._

---

## 3. Scoring Methodology

### 3.1 Composite Score Derivation

#### 3.1.1 Formula Reconstruction Score

Block formula reconstruction is evaluated via a two-stage criterion. Let $S_{\text{detect}} \in \{0, 1\}$ be binary detection success and $S_{\text{content}} = \text{NED}(\mathbf{y}^*_{\text{formula}}, \hat{\mathbf{y}}_{\text{formula}})$ be content fidelity. The joint score is:

$$S_{\text{formula}} = S_{\text{detect}} \cdot S_{\text{content}}$$

Across a document containing $K$ block formulas, the length-weighted aggregate score is:

$$\bar{S}_{\text{doc}} = \frac{\sum_{k=1}^{K} w_k \cdot S_k}{\sum_{k=1}^{K} w_k}, \qquad w_k = \frac{|\mathbf{y}^*_k|}{\sum_{j=1}^{K} |\mathbf{y}^*_j|}$$

The activation function applied within the scoring model's hidden layers is:

$$f(x) = \begin{cases} x & \text{if } x > 0 \\ \alpha\left(e^x - 1\right) & \text{if } x \leq 0 \end{cases}$$

with $\alpha = 1.0$ throughout all experiments.

#### 3.1.2 Forward Pass Decomposition

The layer-wise computation for the scoring model follows the standard transformer residual structure. For layer $\ell$, the output $z^{(\ell)}$ is derived from input $x^{(\ell)}$ as:

$$
\begin{align}
a^{(\ell)} &= \text{LayerNorm}\!\left(x^{(\ell)}\right) \\
s^{(\ell)} &= \text{Attention}\!\left(a^{(\ell)} W_Q,\; a^{(\ell)} W_K,\; a^{(\ell)} W_V\right) \\
r^{(\ell)} &= x^{(\ell)} + s^{(\ell)} \\
z^{(\ell)} &= r^{(\ell)} + \text{FF}\!\left(\text{LayerNorm}\!\left(r^{(\ell)}\right)\right)
\end{align}
$$

Each residual connection preserves the gradient path across layers, which is essential for stable training of deep scoring networks.

### 3.2 Variance Analysis

For a corpus of $N$ documents, the macro-averaged NED is $\bar{S} = \frac{1}{N}\sum_{i=1}^{N} \text{NED}(\mathbf{g}_i, \mathbf{p}_i)$, and the across-document variance is $\text{Var}(\bar{S}) = \frac{1}{N^2}\sum_{i=1}^{N}(S_i - \bar{S})^2$. The classifier $f : \mathbb{R}^d \to \mathcal{Y}$ assigns each document region $r$ a label $\hat{y} \in \mathcal{Y}$; the macro-F1 across label classes is $\bar{F}_1 = \frac{1}{|\mathcal{Y}|}\sum_{\ell \in \mathcal{Y}} F_1^\ell$, where $F_1^\ell = \frac{2P^\ell R^\ell}{P^\ell + R^\ell}$ and $P(y=\ell | \mathbf{x})$ is the model's predicted probability for class $\ell$. Confidence intervals are computed by bootstrap resampling with $B = 1000$ replications; the reported interval is $[\bar{S} - 1.96\hat{\sigma}_B,\; \bar{S} + 1.96\hat{\sigma}_B]$, where $\hat{\sigma}_B$ is the bootstrap standard deviation of the mean estimator.
