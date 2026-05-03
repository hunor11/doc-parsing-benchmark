# Benchmark Results for Document Parsing Systems  

# 1. Evaluation Methodology  

# 1.1 Metrics and Scoring  

System performance is measured using two primary metrics. The first is normalised edit distance, defined as $NED = 1 - \frac{\text{ED}(g,p)}{\max(|g|, |p|)}$, where $\text{ED}$ denotes Levenshtein distance between ground truth $g$ and prediction $p$. The second is structural F1, computed as $F_1 = \frac{2PR}{P+R}$ over detected structural elements, treating each heading, table, list, and formula as a separate retrievable unit.  

Figure 1: Distribution of NED scores across document categories for each evaluated system.  

# 1.2 Systems Under Evaluation  

The following systems were included in the benchmark. Each represents a distinct architectural paradigm currently used in production document processing.  

<table><tr><th>System Name</th><th>Paradigm</th><th>Backbone Model</th><th>Release Year</th><th>Open Source</th><th>Avg. NED (%)</th></tr><tr><td>Docling 2.0</td><td>Pipeline</td><td>LayoutLMv3 + TATR</td><td>2024</td><td>Yes</td><td>87.4</td></tr><tr><td>MinerU 1.3</td><td>Pipeline</td><td>PP-Structure v3</td><td>2024</td><td>Yes</td><td>85.9</td></tr><tr><td>SmolDocling</td><td>VLM</td><td>DocOwl-256M</td><td>2025</td><td>Yes</td><td>83.1</td></tr><tr><td>MonkeyOCR</td><td>Hybrid</td><td>Qwen2-VL + heuristic</td><td>2025</td><td>Yes</td><td>88.7</td></tr><tr><td>GOT-OCR 2.0</td><td>VLM</td><td>GOT-580M</td><td>2024</td><td>Yes</td><td>82.6</td></tr></table>  

# 1.3 Observed Performance Patterns  

Performance varied substantially across document types, with all systems showing stronger results on born-digital PDFs than on scanned material. The gap between paradigms was most pronounced on formula-dense documents, where pipeline systems scored on average $\mu_{\text{pipe}} = 61.4$ on block formula reconstruction while VLM-based systems achieved $\mu_{\text{vlm}} = 74.2$.  

The ranking of systems was not stable across element categories:  

- Structural elements (headings, paragraphs)  

1. All systems performed well, with NED above 90%  

- Born-digital PDFs showed near-perfect heading detection
- Scanned documents degraded all systems by approximately 8–12 percentage points  

2. Pipeline systems benefited from dedicated heading classifiers  

- Explicit rule-based post-processing reduced false positives
- Threshold sensitivity was the primary tuning parameter  

- Formula elements (inline and block)  

1. VLM systems outperformed pipelines at all complexity levels  

- Advantage grew with formula complexity: +6.4 pp at L1, +11.2 pp at L3
- Hybrid systems captured most of the VLM advantage while preserving pipeline speed  

2. Pipeline systems frequently dropped block equations entirely  

- Detection recall for isolated display equations fell below 50% on dense pages
- Multi-column layouts compounded the failure by misassigning formula regions to adjacent text columns  