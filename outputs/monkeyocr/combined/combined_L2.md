# Comparative Analysis of Document Parsing
#Paradigms  

# 1. Background and Motivation  

# 1.1 Problem Definition  

Automated document parsing aims to recover the logical structure and textual content of a document from its rendered form. The core difficulty is that rendering is a lossy process: spatial layout, font metrics, and rendering engine decisions all introduce ambiguity that makes inversion non-trivial. A parsing system must simultaneously solve layout segmentation, reading order prediction, and content extraction — tasks that interact in ways that differ fundamentally between architectural paradigms.  

Performance is typically measured using normalised edit distance, defined as $NED = 1 - \frac{ED(g,p)}{\max(|g|,|p|)}$, where $ED$ is the Levenshtein distance between ground truth $g$ and prediction $p$. Structural fidelity is captured separately by $F_1 = \frac{2PR}{P+R}$ computed over detected element boundaries.  

Figure 1: Illustration of the markdown-to-PDF-to-markdown evaluation pipeline.  

# 1.2 Systems Evaluated  

The following systems were included in this comparative analysis. Each represents a distinct paradigm and was evaluated under identical conditions on the same set of 15 synthetic templates.  


| System Name | Paradigm | Backbone Model       | Release Year | Open Source | Avg. NED (%) |
| ----------- | -------- | -------------------- | ------------ | ----------- | ------------ |
| Docling 2.0 | Pipeline | LayoutLMv3 + TATR    | 2024         | Yes         | 87.4         |
| MinerU 1.3  | Pipeline | PP-Structure v3      | 2024         | Yes         | 85.9         |
| SmolDocling | VLM      | DocOwl-256M          | 2025         | Yes         | 83.1         |
| MonkeyOCR   | Hybrid   | Qwen2-VL + heuristic | 2025         | Yes         | 88.7         |
| GOT-OCR 2.0 | VLM      | GOT-580M             | 2024         | Yes         | 82.6         |
  

# 2. Paradigm Characteristics  

# 2.1 Pipeline Systems  

Pipeline systems decompose the parsing task into a sequence of specialised modules. Each module is independently trained and can be replaced or upgraded without retraining the full system. The main stages and their known failure modes are listed below.  

# - Layout Detection  

1. Region proposal with anchor-based detectors  

- Generates candidate bounding boxes per page
- Applies NMS to suppress overlapping proposals  

2. Region classification  

- Assigns each box a label: text, table, figure, formula
- Class imbalance is a persistent calibration challenge  

3. Output refinement  

- Merge fragmented text column detections
- Re-rank regions by reading order score  

# - OCR and Formula Handling  

1. Text regions processed by dedicated OCR engine  

- Character-level models outperform word-level on degraded scans
- Post-correction using language model rescoring  

2. Formula regions routed to separate detector  

- LaTeX reconstruction accuracy drops sharply at L3 complexity
- Block equations are most frequently dropped entirely  

# - Hybrid Integration  

1. Detection stage uses pipeline layout model  

- Bounding boxes passed to VLM for region-level extraction
- Confidence scores determine routing between fast and slow paths  

2. Aggregation layer merges outputs  

- Reading order resolved by spatial sorting of bounding box centroids
- Overlap resolution uses IoU threshold of 0.3  

# 2.2 Formula Sensitivity  

The gap between paradigms is largest for mathematical content. In gradient-based optimisation, a learning rate $\alpha$ controls the magnitude of each update applied to model parameters. The update at step $t$ is $\theta_{t+1} = \theta_t - \alpha \frac{\partial \mathcal{L}}{\partial \theta_t}$, where $\mathcal{L}$ denotes the scalar training loss. For adaptive methods, the effective step size is $\frac{\alpha}{\sqrt{v_t + \epsilon}}$, which adjusts the learning rate per parameter based on the second moment $v_t$.  

Pipeline systems consistently fail to reconstruct expressions of this complexity. VLM systems recover the structure but occasionally hallucinate specific symbol identities. Hybrid systems achieve the best results by routing formula regions to the VLM component while preserving fast pipeline processing for text.  

# 3. Benchmark Results  

# 3.1 Per-Paradigm Summary  

The cross-entropy training loss for a binary classifier over $N$ labelled samples is:  

$$
\mathcal { L } = - \frac { 1 } { N } \sum _ { i = 1 } ^ { N } [ y _ { i } \log ( \hat { y } _ { i } ) + ( 1 - y _ { i } ) \log ( 1 - \hat { y } _ { i } ) ]
$$  

Differentiating equation (1) with respect to prediction $\hat{y}_{i}$ yields the gradient used in parameter updates:  

$$
\begin{array} { r } { \frac { \partial \mathcal { L } } { \partial \hat { y } _ { i } } = - \frac { 1 } { N } \left( \frac { y _ { i } } { \hat { y } _ { i } } - \frac { 1 - y _ { i } } { 1 - \hat { y } _ { i } } \right) } \\ { = - \frac { 1 } { N } \cdot \frac { y _ { i } - \hat { y } _ { i } } { \hat { y } _ { i } ( 1 - \hat { y } _ { i } ) } } \end{array}
$$  

The gradient in equation (3) vanishes when $\hat{y}_i = y_i$, confirming convergence at a perfect prediction. These derivations are presented here to test whether parsing systems correctly reconstruct multi-equation sequences with alignment environments and cross-referenced labels.  

# 3.2 Performance by Element Type  

The attention score between query $q_i$ and key $k_j$ is computed as $\frac{q_i \cdot k_j}{\sqrt{d_k}}$, where $d_k$ is the key dimension. The normalisation by $\sqrt{d_k}$ prevents the softmax input $\alpha_{ij}$ from saturating in high-dimensional regimes. The resulting weight $\hat{x}_i^{(k)}$ reflects the relative contribution of each key to the attended output.  

All five systems achieved NED above 90% on plain prose paragraphs. The ranking diverged substantially on the remaining element categories. Results are presented in the table below; the Configuration Tag column records the exact model checkpoint used for each run.  


| System Name | Table NED (%) | List NED (%) | Formula NED (%) | Avg. Latency (ms) | Configuration Tag           |
| ----------- | ------------- | ------------ | --------------- | ----------------- | --------------------------- |
| Docling 2.0 | 84.3          | 91.2         | 53.6            | 143               | docling_v2_default          |
| MinerU 1.3  | 86.1          | 89.7         | 50.6            | 201               | mineru_v1.3_full            |
| SmolDocling | 79.4          | 85.3         | 71.4            | 480               | smoldocling_bf16            |
| MonkeyOCR   | 88.7          | 90.1         | 74.1            | 390               | monkeyocr_r1                |
| GOT-OCR 2.0 | 75.2          | 88.6         | 76.3            | 510               | got_ocr_v2(standard config) |
  

Note: Formula NED is macro-averaged across inline and block formula categories. Latency measured at batch size 1 on a single A100 GPU.
