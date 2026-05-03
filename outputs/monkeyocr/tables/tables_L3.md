# Tables — Level 3 (Complex)  

This document contains a table with multi-level HTML headers, inline LaTeX formulas in cells, Unicode special characters, and a column with mixed value types including missing data markers.  

The table below presents a detailed comparison of document extraction systems across structural element categories. Performance is reported using $F_{1}=\frac{2PR}{P+R}$ for each element type.  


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
  

Table 1: $F_{1}$ scores (%) on the synthetic benchmark. Values $\geq$ 85.0 exceed the strong baseline threshold. Missing entries ($-$) indicate the system does not support formula extraction. All scores reported at confidence level $\pm$1.5%.
