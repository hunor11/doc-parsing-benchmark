# Nested Lists — Level 2 (Moderate)

This document contains a three-level list with mixed ordered and unordered types. Bold and italic formatting appear at each level.

- **Document Parsing Pipeline**
  1. Input ingestion with _format detection_
     - Parse PDF byte stream
     - Identify encoding type
  2. Layout analysis
     - Detect **column boundaries**
     - Segment text regions from figure regions
  3. Output serialization
     - Convert to _target format_
     - Validate against schema

- Vision-Language Model Approach
  1. **Image preprocessing**
     - Resize to fixed resolution
     - Apply _normalization transform_
  2. Token generation
     - Pass image through visual encoder
     - Decode with **autoregressive head**
  3. Post-processing
     - Strip hallucinated tokens
     - Re-align _reading order_

- **Hybrid Methods**
  1. Detection stage
     - Run _layout detector_ on page image
     - Classify each region by type
  2. Extraction stage
     - Apply **specialized extractor** per region type
     - Merge outputs into unified document tree
  3. Validation stage
     - Cross-check extracted text with _confidence scores_
     - Flag low-confidence regions for review
