# Tables — Level 2 (Moderate)  

This document contains a wider table with numeric data, multi-line cells, inline code, and descriptive column headers. All columns have explicit alignment.  

The table below reports benchmark results across six document parsing models evaluated on the held-out test set.  

<table><thead><tr><th>Model Architecture</th><th>Precision (Macro %)</th><th>Recall (%)</th><th>F1 Score (%)</th><th>Latency (ms/page)</th><th>Configuration Tag &amp; Parameters</th></tr></thead><tbody><tr><td>DocParserBase</td><td>81.4</td><td>79.2</td><td>80.3</td><td>143</td><td>base_v1</td></tr><tr><td>DocParserLarge (8-bit quantized)</td><td>85.7</td><td>83.1</td><td>84.4</td><td>210</td><td>large_v1</td></tr><tr><td>VLMExtract-S</td><td>78.9</td><td>82.6</td><td>80.7</td><td>310</td><td>v1m_small (vision-only)</td></tr><tr><td>VLMExtract-B</td><td>83.2</td><td>86.0</td><td>84.6</td><td>480</td><td>v1m_base</td></tr><tr><td>HybridParse (heuristic fallback)</td><td>87.1</td><td>85.4</td><td>86.2</td><td>390</td><td>hybrid_r1</td></tr><tr><td>HybridParse+</td><td>88.5</td><td>87.3</td><td>87.9</td><td>415</td><td>hybrid_r2 (tuned, epoch 12)</td></tr></tbody></table>  

Note: Latency measured on a single A100 GPU with batch size 1. All models evaluated on the same 200-page held-out set.  