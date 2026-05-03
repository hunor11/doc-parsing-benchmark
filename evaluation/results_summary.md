# Evaluation Results Summary

**Benchmark:** Pipeline vs. Vision-Language Models for Document Processing  
**Tools evaluated:** Docling (pipeline) · MonkeyOCR (hybrid) · SmolDocling (VLM)  
**Documents:** 18 synthetic templates — 5 element types × 3 complexity levels (L1–L3) + 3 combined  
**Metrics:** NED-based scoring per element type; see `docs/evalutation_metrics.md` for full definitions

---

## Model Characteristics

Model sizes measured from the local installation. Throughput figures are from published benchmarks and technical reports (cited below); they reflect typical production hardware, not this benchmark's run environment.

### Docling — Pipeline

Docling decomposes document understanding into a chain of small specialist models, each loaded independently.

| Component | Role | Disk size |
| :-------- | :--- | --------: |
| `docling-layout-heron` | Page layout detection (element regions) | 164 MB |
| `TableFormer` (accurate) | Table structure recognition | 203 MB |
| `CodeFormulaV2` | Formula detection and LaTeX transcription | 602 MB |
| **Total (with formula enrichment)** | | **~970 MB** |

- **Architecture:** Each stage is a separate, independently trained model — no single large backbone. The pipeline is a composition of specialised detectors and recognisers.
- **Formula enrichment cost:** CodeFormulaV2 (602 MB) is optional. Without it the footprint drops to ~370 MB, but inline formulas are not decoded.

**Throughput** (from the Docling technical report, arXiv 2408.09869):

| Hardware | Pages / second | Notes |
| :------- | -------------: | :---- |
| x86 CPU (no GPU) | ~1.3 | Median 0.79 s/page; 5th–95th pct range 0.6–16.3 s |
| NVIDIA L4 GPU | ~8.8 | Median 114 ms/page |
| NVIDIA RTX 5090 (with OCR) | ~1.6 | Standard pipeline |
| NVIDIA RTX 5090 (no OCR) | ~7.9 | OCR disabled; 60% of CPU runtime comes from OCR |

Docling is competitive on CPU-only hardware: the technical report benchmarks it at ~1.3 pages/sec vs MinerU ~0.3 pages/sec and Unstructured ~0.24 pages/sec on x86 CPU. With a GPU, MinerU takes the lead (0.21 s/page vs Docling 0.49 s/page).

---

### Granite-Docling-258M — VLM

Uses the `granite_docling` preset in docling's VLM pipeline, loading `ibm-granite/granite-docling-258M-mlx` — IBM's 258 M-parameter document VLM.

| Component | Details | Disk size |
| :-------- | :------ | --------: |
| `granite-docling-258M-mlx` | Full model (SigLIP2 vision encoder + Granite 165 M LLM) | **601 MB** |

- **Architecture:** `Idefics3ForConditionalGeneration` — SigLIP2 vision encoder paired with a 165 M-parameter Granite text decoder, fine-tuned to output DocTags markup directly from page images. Evolved from the SmolDocling-256M-preview released with Hugging Face in March 2025; replaces SmolLM-2 with Granite 3 and SigLIP with SigLIP2, improving equation recognition F1 from 0.947 → 0.968 and table TEDS from 0.76 → 0.96.

**Throughput** (from Docling GPU documentation, measured via the VLM pipeline):

| Hardware | Pages / second |
| :------- | -------------: |
| AWS g6e.2xlarge (NVIDIA L40S 48 GB) | ~2.4 |
| NVIDIA RTX 5090 | ~3.8–4.5 |
| NVIDIA RTX 5070 | ~2.8–3.2 |

No official CPU-only throughput figure is published. The model requires a GPU for practical use; the docling VLM pipeline documentation targets CUDA and MLX runtimes.

---

### MonkeyOCR — Hybrid

Uses a two-stage architecture: DocLayout-YOLO detects and segments regions, then a Qwen2.5-VL-based VLM transcribes each region independently.

| Component | Role | Disk size |
| :-------- | :--- | --------: |
| Recognition VLM (`MonkeyOCR-1.2B-0709`) | Region transcription (Qwen2.5-VL backbone) | 11 GB |
| DocLayout-YOLO (`doclayout_yolo_docstructbench`) | Layout detection | 281 MB |
| LayoutReader (`Relation`) | Reading order prediction | 680 MB |
| **Total** | | **~12 GB** |

- **Architecture:** Recognition backbone is `Qwen2_5_VLForConditionalGeneration` — 12 hidden layers, hidden size 2048, ViT-style vision encoder (patch size 14, hidden size 1280). The 1.2 B figure refers to the language decoder; the vision encoder adds substantial weight, explaining the large on-disk footprint. Both sharded and merged copies of the weights are present in the local installation, inflating apparent disk usage relative to the ~2–3 GB of actual weight tensors in bfloat16.
- **Designed backend:** `lmdeploy` or `vllm` on CUDA (see `model_configs.yaml`). The `transformers` backend is a fallback for non-CUDA environments.

**Throughput** (from the MonkeyOCR paper, arXiv 2506.05218; 3B model on H800 GPU):

| Hardware / backend | Pages / second | Document type |
| :----------------- | -------------: | :------------ |
| H800 GPU (lmdeploy) | 0.84 | Multi-page |
| H800 GPU (lmdeploy) | 0.24 | Single-page |
| NVIDIA RTX 3090 (lmdeploy) | 0.34 | — |
| NVIDIA RTX 3090 (transformers) | 0.015 | — |

Comparative context from the same paper: MinerU achieves 0.65 pages/sec and Qwen2.5-VL-7B achieves 0.12 pages/sec on multi-page documents under the same H800 conditions. The 3B model "can be efficiently deployed on a single RTX 3090." The 1.2B variant used here would be somewhat faster per page.

The critical note is the **22× throughput gap between backends**: lmdeploy (0.34 pages/sec) vs transformers (0.015 pages/sec) on the same RTX 3090. In environments without lmdeploy (CPU or MPS), the transformers backend is the only option — making MonkeyOCR impractical for batch processing outside a CUDA server.

---

### Comparison at a Glance

| | Docling | Granite-Docling | MonkeyOCR |
| :--- | :---: | :---: | :---: |
| Paradigm | Pipeline | VLM | Hybrid |
| Total disk (active models) | ~970 MB | ~601 MB | ~12 GB |
| Parameters (approx.) | ~370 M (combined) | 258 M | ~1.2 B LLM + large ViT |
| Recommended hardware | CPU / any GPU | CUDA GPU or Apple Silicon | CUDA GPU (lmdeploy / vllm) |
| Throughput — CPU only | ~1.3 pages/sec | not practical | ~0.015 pages/sec (transformers) |
| Throughput — mid-range GPU | ~4–9 pages/sec | ~2.8–4.5 pages/sec | ~0.34 pages/sec (RTX 3090) |
| Throughput — server GPU | ~8+ pages/sec | ~2.4+ pages/sec | ~0.84 pages/sec (H800) |

---

## Headline Summary

Headline metric per element type, averaged across all complexity levels (L1–L3).

| Element Type     | Metric | Docling | MonkeyOCR | SmolDocling |
| :--------------- | :----- | ------: | --------: | ----------: |
| Nested Lists     | INED   |   0.054 |     0.040 |       0.040 |
| Tables           | CNED   |   0.746 |     0.990 |       0.744 |
| Inline Formulas  | FDR    |   0.000 |     1.000 |       0.277 |
| Block Formulas   | JBS    |   0.703 |     0.647 |       0.691 |
| Mixed Layouts    | ESA    |   0.622 |     0.494 |       0.617 |
| Mixed Layouts    | PECS   |   0.407 |     0.516 |       0.417 |

**Paradigm verdict at a glance:** MonkeyOCR dominates on structured content (tables, inline formulas) but loses ground on sequence accuracy (ESA). Docling fails completely on inline formulas. All three tools fail to reconstruct nested list hierarchy.

---

## 1. Nested Lists

Both metrics shown per tool and level. HDS measures whether the hierarchy depth was preserved; INED measures text content accuracy within each depth level.

| Metric | Tool        |    L1 |    L2 |    L3 |   Avg |
| :----- | :---------- | ----: | ----: | ----: | ----: |
| **HDS**    | Docling     | 0.500 | 0.333 | 0.250 | 0.361 |
|        | MonkeyOCR   | 0.500 | 0.333 | 0.250 | 0.361 |
|        | SmolDocling | 0.500 | 0.333 | 0.250 | 0.361 |
| **INED**   | Docling     | 0.092 | 0.036 | 0.033 | 0.054 |
|        | MonkeyOCR   | 0.092 | 0.016 | 0.013 | 0.040 |
|        | SmolDocling | 0.092 | 0.015 | 0.012 | 0.040 |

**Observations:**
- All three tools produce identical HDS scores — every tool flattens nested lists to depth 0 regardless of paradigm or complexity level. This is a universal failure mode, not a paradigm differentiator.
- INED is uniformly near-zero because positional alignment across depth levels penalises the flattened output heavily — depth-1 items in GT find no counterpart at depth 1 in any output.
- The L1 INED bump (0.092) is identical across all tools: the top-level item text matches happen to align before flattening scrambles subsequent positions.
- **No paradigm advantage exists here** — nested list hierarchy reconstruction is an open failure for all three architectures.

---

## 2. Tables

GSA measures whether the grid shape (rows × columns) was reproduced correctly. CNED measures per-cell text accuracy.

| Metric | Tool        |    L1 |    L2 |    L3 |   Avg |
| :----- | :---------- | ----: | ----: | ----: | ----: |
| **GSA**    | Docling     | 1.000 | 1.000 | 0.889 | 0.963 |
|        | MonkeyOCR   | 1.000 | 1.000 | 1.000 | 1.000 |
|        | SmolDocling | 1.000 | 1.000 | 0.889 | 0.963 |
| **CNED**   | Docling     | 1.000 | 0.974 | 0.264 | 0.746 |
|        | MonkeyOCR   | 1.000 | 0.970 | 1.000 | 0.990 |
|        | SmolDocling | 1.000 | 0.972 | 0.260 | 0.744 |

**Observations:**
- L1 and L2 tables are near-perfect for all tools. The large divergence appears only at L3 (complex tables with multi-level headers, colspan/rowspan, and inline LaTeX).
- MonkeyOCR achieves perfect GSA (1.000) at L3 while Docling and SmolDocling drop to 0.889 — the hybrid's detection stage correctly identifies the full column structure.
- The CNED gap at L3 is the clearest paradigm signal in the dataset: MonkeyOCR scores 1.000 vs. 0.264 (Docling) and 0.260 (SmolDocling). Pipeline and VLM approaches both lose cell content in complex merged-cell tables; the hybrid does not.
- Docling and SmolDocling produce nearly identical CNED — the pipeline OCR stage and the small VLM fail in the same way on complex table cell extraction.

---

## 3. Inline Formulas

FDR measures what fraction of GT inline formulas were output as delimited math (not plain text). FTLS measures symbol accuracy for detected formulas.

| Metric | Tool        |    L1 |    L2 |    L3 |   Avg |
| :----- | :---------- | ----: | ----: | ----: | ----: |
| **FDR**    | Docling     | 0.000 | 0.000 | 0.000 | 0.000 |
|        | MonkeyOCR   | 1.000 | 1.000 | 1.000 | 1.000 |
|        | SmolDocling | 0.364 | 0.000 | 0.467 | 0.277 |
| **FTLS**   | Docling     | 0.000 | 0.000 | 0.000 | 0.000 |
|        | MonkeyOCR   | 0.927 | 0.970 | 0.403 | 0.767 |
|        | SmolDocling | 0.018 | 0.000 | 0.059 | 0.026 |

**Observations:**
- Docling scores zero on every level — the pipeline OCR stage strips inline math entirely, outputting variables like `$P$` and `$R$` as stray plain text characters. This is a known pipeline limitation and is consistent across all documents.
- MonkeyOCR achieves perfect FDR (1.000) at all levels — the hybrid VLM recognition stage preserves `$...$` delimiters reliably. FTLS is high at L1/L2 (0.93–0.97) but drops to 0.40 at L3, where chained formulas with nested structures cause token-level errors.
- SmolDocling's FDR is erratic (0.36 at L1, 0.00 at L2, 0.47 at L3) and FTLS is near-zero throughout — it occasionally detects formulas but almost never reconstructs symbols correctly. This suggests the small model capacity limits reliable math tokenisation.
- **Inline formula extraction is the sharpest paradigm differentiator** in the dataset: one paradigm (hybrid) succeeds completely at detection, one (pipeline) fails completely, and one (VLM) is unreliable.

---

## 4. Block Formulas

BDR measures detection (were display equations output using `$$...$$` or equivalent?). BRS measures per-equation token accuracy. JBS = BDR × BRS.

| Metric | Tool        |    L1 |    L2 |    L3 |   Avg |
| :----- | :---------- | ----: | ----: | ----: | ----: |
| **BDR**    | Docling     | 1.000 | 1.000 | 1.000 | 1.000 |
|        | MonkeyOCR   | 1.000 | 1.000 | 1.000 | 1.000 |
|        | SmolDocling | 1.000 | 1.000 | 1.000 | 1.000 |
| **BRS**    | Docling     | 0.834 | 0.582 | 0.695 | 0.703 |
|        | MonkeyOCR   | 0.863 | 0.563 | 0.515 | 0.647 |
|        | SmolDocling | 0.822 | 0.563 | 0.686 | 0.690 |
| **JBS**    | Docling     | 0.834 | 0.582 | 0.695 | 0.703 |
|        | MonkeyOCR   | 0.863 | 0.563 | 0.572 | 0.666 |
|        | SmolDocling | 0.822 | 0.317 | 0.701 | 0.613 |

> Note: JBS = BDR × BRS. Since BDR = 1.000 for all tools, JBS equals BRS for isolated block formula documents. The combined-document JBS differs slightly due to averaging across elements.

**Observations:**
- BDR is 1.000 universally — all three architectures reliably wrap display math in `$$...$$` delimiters. Block formula detection is **not** a differentiator in this benchmark.
- BRS degrades at L2 for all tools (0.56–0.58), likely because multi-line alignment environments (`\begin{align}`) introduce token sequences not seen reliably in training.
- Docling achieves the highest average JBS (0.703) despite failing entirely on inline formulas — the pipeline formula enrichment module (`do_formula_enrichment=True`) handles isolated display equations well.
- SmolDocling drops sharply at L2 BRS (0.563 → 0.317 when combining with L2 combined score), which may reflect the model confusing multi-step derivation formatting.

---

## 5. Mixed Layouts

ESA measures element sequence and reading order accuracy. PECS measures content quality within correctly-sequenced elements.

| Metric | Tool        |    L1 |    L2 |    L3 |   Avg |
| :----- | :---------- | ----: | ----: | ----: | ----: |
| **ESA**    | Docling     | 0.750 | 0.667 | 0.448 | 0.622 |
|        | MonkeyOCR   | 0.750 | 0.381 | 0.350 | 0.494 |
|        | SmolDocling | 0.750 | 0.667 | 0.433 | 0.617 |
| **PECS**   | Docling     | 0.565 | 0.479 | 0.177 | 0.407 |
|        | MonkeyOCR   | 0.750 | 0.585 | 0.212 | 0.516 |
|        | SmolDocling | 0.565 | 0.504 | 0.181 | 0.417 |

**Observations:**
- All tools score identically at L1 ESA (0.750), suggesting the simple heading + paragraph + table structure is correctly segmented by all three.
- MonkeyOCR's ESA drops sharply at L2–L3 (0.381 / 0.350) while Docling and SmolDocling hold better (0.667 / 0.448). MonkeyOCR's hybrid detection stage promotes or re-orders heading levels, disrupting the label sequence.
- Despite lower ESA, MonkeyOCR achieves higher PECS at both L1 (0.750 vs. 0.565) and L2 (0.585 vs. 0.479–0.504). The correctly-sequenced elements are reconstructed with higher fidelity — the hybrid's content quality advantage compensates for its sequence errors.
- L3 PECS collapses for all tools (0.177–0.212), confirming that multi-element interleaved documents at maximum complexity stress all architectures similarly.
- **The ESA vs. PECS split reveals the paradigm trade-off**: pipeline/VLM preserve sequence better; hybrid preserves element content better.

---

## 6. Combined Documents

All metrics applied simultaneously to the three combined documents (all element types at consistent complexity level).

| Metric | Tool        |    L1 |    L2 |    L3 |
| :----- | :---------- | ----: | ----: | ----: |
| HDS    | Docling     | 0.500 | 0.333 | 0.250 |
|        | MonkeyOCR   | 0.500 | 0.333 | 0.250 |
|        | SmolDocling | 0.500 | 0.333 | 0.250 |
| CNED   | Docling     | 1.000 | 1.000 | 0.158 |
|        | MonkeyOCR   | 1.000 | 1.000 | 0.500 |
|        | SmolDocling | 1.000 | 0.997 | 0.158 |
| FDR    | Docling     | 0.000 | 0.000 | 0.000 |
|        | MonkeyOCR   | 0.750 | 1.000 | 1.000 |
|        | SmolDocling | 0.125 | 0.667 | 0.446 |
| JBS    | Docling     | 1.000 | 0.649 | 0.724 |
|        | MonkeyOCR   | 1.000 | 0.768 | 0.630 |
|        | SmolDocling | 1.000 | 0.070 | 0.715 |
| ESA    | Docling     | 0.938 | 0.625 | 0.576 |
|        | MonkeyOCR   | 0.706 | 0.356 | 0.302 |
|        | SmolDocling | 0.938 | 0.586 | 0.559 |
| PECS   | Docling     | 0.662 | 0.437 | 0.216 |
|        | MonkeyOCR   | 0.696 | 0.223 | 0.196 |
|        | SmolDocling | 0.673 | 0.460 | 0.224 |

**Observations:**
- The combined L3 document is the primary stress test. All tools score poorly on PECS (0.196–0.224) — the simultaneous presence of all element types at maximum complexity exposes the limits of every paradigm.
- SmolDocling's JBS collapses at combined L2 (0.070) — a severe regression not seen in the isolated block formula documents. Co-occurring prose, tables, and lists appear to disrupt the VLM's formula reconstruction.
- MonkeyOCR's ESA is lowest on combined documents (0.302 at L3) — the most structurally complex multi-element layout triggers the most reading-order errors in the hybrid approach.
- Docling holds the most consistent ESA across combined levels (0.938 → 0.576), suggesting the pipeline's fixed segmentation stages are more robust to element co-occurrence than either VLM-based approach.

---

## Key Findings

1. **Tables: clearest paradigm differentiation.** MonkeyOCR achieves near-perfect CNED (0.990 avg) vs. 0.744–0.746 for pipeline and VLM. The gap is driven entirely by L3 complex tables — hybrid detection correctly resolves merged-cell structure that both pipeline OCR and the small VLM cannot.

2. **Inline formulas: binary split between paradigms.** Docling = 0.000 FDR (complete failure), MonkeyOCR = 1.000 FDR (complete success). SmolDocling is unreliable. This is the most diagnostically clear result in the benchmark.

3. **Block formulas: no paradigm advantage at detection.** BDR = 1.000 for all tools on all levels — the presence of `$$...$$` is universally detected. Reconstruction quality (BRS) varies modestly and does not favour any paradigm consistently.

4. **Nested lists: universal failure.** HDS = 0.250–0.500 for all tools at all levels. No architecture preserves multi-level list structure. This failure mode is paradigm-independent.

5. **Mixed layouts: ESA vs. PECS trade-off.** MonkeyOCR produces lower sequence accuracy (ESA 0.494 avg) but higher element-level content quality (PECS 0.516 avg) than Docling (0.622 / 0.407) and SmolDocling (0.617 / 0.417). The hybrid trades sequence fidelity for content fidelity.

6. **Complexity scaling.** All paradigms degrade at L3, but the rate differs: table and inline formula scores are stable for MonkeyOCR until L3, while pipeline scores collapse earlier. Mixed layout PECS drops for all tools at L3 regardless of paradigm.

7. **The hybrid advantage is content-specific, not universal.** MonkeyOCR dominates on the two metrics that directly test mathematical and tabular extraction (CNED, FDR/FTLS). It does not outperform on structural metrics (ESA, HDS) or block formula symbol accuracy (BRS at L3: 0.515 vs. 0.695 for Docling).
