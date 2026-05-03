## Tables-Level 2 (Moderate)

This document contains a wider table with numeric data, multi-line cells, inline code, and descriptive column headers. All columns have explicit alignment.

The table below reports benchmark results across six document parsing models evaluated on the held-out test set.

| Model Architecture  Name          |   Precision  (Macro %) |   Recall  (%) |   F1  Score  (%) |   Latency  (ms/page) | Configuration Tag &  Parameters   |
|-----------------------------------|------------------------|---------------|------------------|----------------------|-----------------------------------|
| DocParserBase                     |                   81.4 |          79.2 |             80.3 |                  143 | base_v1                           |
| DocParserLarge  (8-bit quantized) |                   85.7 |          83.1 |             84.4 |                  210 | large_v1                          |
| VLMExtract-S                      |                   78.9 |          82.6 |             80.7 |                  310 | vlm_small  (vision-only)          |
| VLMExtract-B                      |                   83.2 |          86.0 |             84.6 |                  480 | vlm_base                          |
| HybridParse  (heuristic fallback) |                   87.1 |          85.4 |             86.2 |                  390 | hybrid_r1                         |
| HybridParse+                      |                   88.5 |          87.3 |             87.9 |                  415 | hybrid_r2  (tuned, epoch 12)      |

Note: Latency measured on a single A100 GPU with batch size 1. All models evaluated on the same 200-page held-out set.