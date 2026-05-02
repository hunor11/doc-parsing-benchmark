# Introduction to Document Parsing  

# Overview  

Document parsing refers to the process of converting a document file into a structured, machine-readable representation. The three main approaches currently in use are pipeline-based systems, vision-language models, and hybrid methods. Each approach makes different trade-offs between modularity, accuracy, and computational cost.  

The table below summarises the three paradigms covered in this report.  

<table><tr><td>Paradigm</td><td>Example System</td><td>Approach</td></tr><tr><td>Pipeline</td><td>Docling</td><td>Modular</td></tr><tr><td>VLM</td><td>SmolDocling</td><td>End-to-end</td></tr><tr><td>Hybrid</td><td>MonkeyOCR</td><td>Mixed</td></tr></table>  

# Core Concepts  

A document page can be thought of as a grid of pixel values. Each pixel is assigned an intensity value $v_{ij}$ at row $i$ and column $j$. Segmentation algorithms use these values to identify regions of interest on the page.  

The total number of pixels in a page of width $w$ and height $h$ is $w \times h$. For a standard A4 page scanned at 300 DPI, this results in several million individual values that must be processed before any text extraction can begin.  

# Pipeline Components  

A typical pipeline system consists of the following stages, applied in sequence:  

- Layout Detection
- Identify bounding boxes for each page region
- Classify each region as text, table, figure, or formula
- Text Extraction
- Apply OCR to each text region
- Preserve reading order across columns  

- Post-processing
- Merge fragmented text blocks
- Normalise whitespace and encoding artefacts
- Output Serialisation
- Convert extracted content to target format
- Validate structure against output schema  

# Evaluation Criteria  

The quality of a parsing system is measured by comparing its output against a known ground truth. One common metric is the normalised edit distance, which quantifies how many character-level changes are needed to transform the system output into the reference string. A score of 1 indicates a perfect match; a score of 0 indicates no overlap.  

The evaluation set used in this study consists of documents drawn from three independent sources.  

<table><thead><tr><td>Source</td><td>Count</td><td>Format</td></tr></thead><tbody><tr><td>arXiv papers</td><td>20</td><td>PDF</td></tr><tr><td>SEC filings</td><td>15</td><td>PDF</td></tr><tr><td>Gov. forms</td><td>10</td><td>Scan</td></tr></tbody></table>  

Each document was processed without any preprocessing beyond format normalisation. Results are reported separately for born-digital and scanned documents to isolate the effect of image quality on extraction fidelity.  