# Step 1 — Complexity Level Definitions for Synthetic Dataset Elements

**Project:** Pipeline vs. Vision-Language Models for Document Processing  
**Purpose:** This document defines the exact structural and content properties of each complexity level for the five evaluated markdown elements. Definitions are intended to be precise enough for full reproducibility — any researcher following these specifications should produce structurally equivalent templates.

**Elements covered:** Nested Lists · Tables · Inline Formulas · Block Formulas · Mixed Layouts  
**Complexity levels per element:** Simple (L1) · Moderate (L2) · Complex (L3)

---

## 1. Nested Lists

Nested lists test a tool's ability to reconstruct hierarchical enumeration structures, preserve list type (ordered vs. unordered), and maintain correct indentation depth. They also probe reading order fidelity when list items contain inline formatting.

### L1 — Simple

**Definition:** A two-level hierarchy using a single list type throughout.

**Structural constraints:**

- Exactly 2 nesting levels (top-level + one sub-level)
- All items use the same list type (either all unordered `- ` or all ordered `1.`)
- Minimum 3 top-level items, each with at least 2 sub-items
- Plain text only — no bold, italic, code, or inline formulas inside items
- No item spans more than one line of prose

**Example structure:**

```markdown
- Item A
  - Sub-item A1
  - Sub-item A2
- Item B
  - Sub-item B1
  - Sub-item B2
- Item C
  - Sub-item C1
  - Sub-item C2
```

---

### L2 — Moderate

**Definition:** A three-level hierarchy mixing ordered and unordered list types.

**Structural constraints:**

- Exactly 3 nesting levels
- Top level and third level use unordered lists; second level uses ordered lists (or vice versa — must be mixed)
- Minimum 3 top-level items; at least 2 items at each deeper level
- At least one item per level contains **bold** or _italic_ inline formatting
- No cross-level type consistency — mixing is intentional and must be visible

**Example structure:**

```markdown
- Category A
  1. Step one
     - Detail alpha
     - Detail beta
  2. Step two
     - Detail gamma
- Category B
  1. First point with **emphasis**
     - Sub-detail with _italic note_
```

---

### L3 — Complex

**Definition:** A four-or-more level hierarchy with mixed list types, inline code, and inline formula fragments inside list items.

**Structural constraints:**

- At least 4 nesting levels
- Mixed list types across all levels (no two adjacent levels share the same type)
- At least one item per level contains one of: inline code `` `code` ``, inline formula `$x$`, or a hyperlink
- At least one item contains a multi-sentence prose description (2+ sentences)
- Minimum 2 items at each level at each nesting depth

**Example structure:**

```markdown
- Top-level concept
  1. First subtopic
     - Detail with `code_snippet`
       a. Sub-detail with formula $\alpha + \beta$
       b. Sub-detail with **bold and _nested italic_**
  2. Second subtopic with multi-sentence description. This item spans
     two sentences to test line continuation handling.
     - Leaf node
```

---

## 2. Tables

Tables are the most diagnostically valuable element in this study, as pipeline and VLM systems fail in structurally different ways. Pipelines tend to misalign columns; VLMs tend to hallucinate cell content or merge/split cells incorrectly.

### L1 — Simple

**Definition:** A small, flat table with a single header row and plain text cells.

**Structural constraints:**

- Exactly 3 columns and 4 rows (1 header + 3 data rows)
- Single header row only — no merged or multi-level headers
- All cells contain short plain text (one word to one short phrase)
- At least one column uses left-alignment, one center, one right (alignment row must be explicit in markdown)
- No special characters, formulas, or multi-line cells

**Example structure:**

```markdown
| Name  | Value | Category |
| :---- | :---: | -------: |
| Alpha |  12   |    TypeA |
| Beta  |  45   |    TypeB |
| Gamma |   7   |    TypeA |
```

---

### L2 — Moderate

**Definition:** A wider table with numeric data, multi-line cells, and mixed content types.

**Structural constraints:**

- 5 to 6 columns, 6 to 8 data rows
- At least one cell contains a multi-line entry (using `<br>` or blank line continuation)
- At least one column contains numeric data with decimal points
- At least one column contains a short inline code snippet `` `value` ``
- Column headers are descriptive phrases (3–5 words), not single words
- All columns have explicit alignment defined

**Example structure:**

```markdown
| Model Name  | Accuracy (%) | Latency (ms) | Parameters | Notes                          | Source    |
| :---------- | -----------: | -----------: | :--------: | :----------------------------- | :-------- |
| BaselineNet |         84.3 |          120 |    12M     | No augmentation                | `paper_A` |
| EnhancedNet |         87.1 |          145 |    18M     | With dropout<br>and batch norm | `paper_B` |
```

---

### L3 — Complex

**Definition:** A table with merged cells, multi-level headers, and cells containing inline formulas or special Unicode characters.

**Structural constraints:**

- At least 5 columns and 8 data rows
- Multi-level headers spanning at least 2 rows (use HTML `colspan`/`rowspan` in the source markdown, or construct using separator rows)
- At least 2 cells contain inline LaTeX formulas (e.g., `$F_1 = \frac{2PR}{P+R}$`)
- At least one cell contains a Unicode special character (e.g., `≥`, `±`, `→`, `∅`)
- At least one column contains values mixing integers, decimals, and dashes (missing data)
- A table caption or footnote line is included below the table

**Note on renderer compatibility:** Merged cells using HTML tags may not render identically across all PDF backends. Document the renderer behavior explicitly when using this template.

---

## 3. Inline Formulas

Inline formulas test how well each tool preserves mathematical notation embedded within flowing prose. The challenge increases when formulas contain multi-character operators, Greek symbols, or appear in rapid succession within the same sentence.

All formulas use standard LaTeX delimiters: `$...$` for inline.

### L1 — Simple

**Definition:** Single-variable or single-operation expressions embedded once or twice per paragraph.

**Structural constraints:**

- At most 2 inline formulas per paragraph
- Formula complexity: single variable with superscript or subscript only (e.g., `$x^2$`, `$a_i$`, `$n!$`)
- No Greek symbols
- No fractions, integrals, or summations
- Surrounding prose is plain English with no other special characters

**Example:**

```markdown
The area of a circle is proportional to $r^2$, where $r$ denotes the radius.
```

---

### L2 — Moderate

**Definition:** Fractions, subscripts, and Greek symbols embedded within technically dense prose, appearing 3–5 times per paragraph.

**Structural constraints:**

- 3 to 5 inline formulas per paragraph
- At least one formula contains a fraction: `$\frac{a}{b}$`
- At least one formula contains a Greek letter: `$\alpha$`, `$\beta$`, `$\mu$`, `$\sigma$`, etc.
- At least one formula combines subscript and superscript: `$x_i^2$`
- Surrounding prose is domain-appropriate (statistics, physics, or ML context)
- No multi-formula chaining within a single inline expression

**Example:**

```markdown
Given a learning rate $\alpha$ and a loss function $\mathcal{L}$, the parameter update
at step $t$ is defined as $\theta_{t+1} = \theta_t - \alpha \frac{\partial \mathcal{L}}{\partial \theta_t}$.
```

---

### L3 — Complex

**Definition:** Multiple chained formulas per sentence, including nested expressions, vectors/matrices in inline form, and conditional notation.

**Structural constraints:**

- At least 2 paragraphs each containing 5+ inline formulas
- At least one formula contains nested structures: `$\sum_{i=1}^{n} x_i^2$`
- At least one formula uses `\mathbf{}` or `\vec{}` notation for vectors
- At least one formula uses conditional or piecewise inline notation: `$f(x) \in \mathbb{R}$`
- Formulas appear in consecutive sentences without prose separation — testing the tool's ability to handle formula-dense text
- At least one formula contains an escaped special character that could be misread as markdown syntax (e.g., `$P(A|B)$` where `|` is inside the formula)

**Example:**

```markdown
For all $\mathbf{x} \in \mathbb{R}^d$, the probability $P(y=1|\mathbf{x})$ is modeled
as $\sigma(\mathbf{w}^\top \mathbf{x} + b)$ where $\sigma(z) = \frac{1}{1+e^{-z}}$
and $\mathbf{w} \in \mathbb{R}^d$ denotes the weight vector.
```

---

## 4. Block Formulas

Block formulas test standalone mathematical displays, which are among the most common failure points in both paradigms. Pipelines often fail to detect the formula region entirely; VLMs may reconstruct the structure but hallucinate specific symbols or operator precedence.

All formulas use standard LaTeX delimiters: `$$...$$` or `\begin{equation}...\end{equation}` for display math.

### L1 — Simple

**Definition:** A single, self-contained display equation on its own block.

**Structural constraints:**

- Exactly 1 block equation per template section
- Single-line expression only — no alignment environments
- Complexity equivalent to a basic identity or definition: quadratic formula, Pythagorean theorem, simple derivative
- No matrices, sums over multiple indices, or conditional expressions
- Equation is preceded and followed by at least one sentence of plain prose

**Example:**

```markdown
The quadratic formula gives the roots of $ax^2 + bx + c = 0$ as:

$$x = \frac{-b \pm \sqrt{b^2 - 4ac}}{2a}$$

This applies when $a \neq 0$.
```

---

### L2 — Moderate

**Definition:** Multiple display equations in sequence, using alignment environments to show derivation steps.

**Structural constraints:**

- 2 to 3 block equations in the same section
- At least one uses `\begin{align}...\end{align}` with 2–3 alignment steps
- At least one equation references a term defined in a prior equation (cross-referencing)
- At least one uses summation `\sum` or product `\prod` notation with explicit bounds
- Equations are numbered or labeled (using `\tag{}` or similar)

**Example:**

```markdown
The cross-entropy loss for $N$ samples is defined as:

$$\mathcal{L} = -\frac{1}{N} \sum_{i=1}^{N} y_i \log(\hat{y}_i) + (1 - y_i)\log(1-\hat{y}_i) \tag{1}$$

Taking the derivative with respect to $\hat{y}_i$:

\begin{align}
\frac{\partial \mathcal{L}}{\partial \hat{y}\_i} &= -\frac{y_i}{\hat{y}\_i} + \frac{1-y_i}{1-\hat{y}\_i} \tag{2}
\end{align}
```

---

### L3 — Complex

**Definition:** Matrix expressions, multi-line equation arrays, and piecewise definitions.

**Structural constraints:**

- At least one block equation uses `\begin{bmatrix}...\end{bmatrix}` or similar matrix environment (minimum 3×3)
- At least one block equation uses `\begin{cases}...\end{cases}` for piecewise definition
- At least one equation array contains 4+ alignment steps
- At least one equation contains nested fractions: `$\frac{\frac{a}{b}}{c}$`
- Equations are embedded within a paragraph sequence — not isolated as a standalone section

**Example:**

```markdown
The attention mechanism computes:

$$\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^\top}{\sqrt{d_k}}\right)V$$

where $Q$, $K$, $V$ are defined by the projection:

$$\begin{bmatrix} Q \\ K \\ V \end{bmatrix} = \begin{bmatrix} W_Q \\ W_K \\ W_V \end{bmatrix} X$$

The activation function used is:

$$f(x) = \begin{cases} x & \text{if } x > 0 \\ \alpha(e^x - 1) & \text{otherwise} \end{cases}$$
```

---

## 5. Mixed Layouts

Mixed layout templates test the most realistic and difficult scenario: documents that combine multiple element types in a single page, requiring tools to correctly segment, sequence, and reconstruct each element without cross-contamination. This element type is the primary differentiator between paradigms in production-grade document processing.

### L1 — Simple

**Definition:** A straightforward document section combining a heading hierarchy, a prose paragraph, and one simple table.

**Structural constraints:**

- One H1 heading, one H2 heading
- One paragraph of 4–6 sentences of plain prose
- One L1-complexity table (as defined in Section 2)
- Elements appear in strict linear order: heading → paragraph → table
- No formulas, no lists, no figures
- Total rendered page length: approximately half a page

**Rationale:** Tests whether tools correctly segment and sequence even the most basic structural combination without cross-contamination between the prose and table regions.

---

### L2 — Moderate

**Definition:** A document section simulating a technical report segment, combining prose, a table, a nested list, and at least one inline formula.

**Structural constraints:**

- Full heading hierarchy: H1 → H2 → H3
- Two paragraphs of prose, each containing 1–2 L2-complexity inline formulas
- One L2-complexity table (with numeric data and multi-line cells)
- One L2-complexity nested list (3 levels, mixed types)
- A figure caption placeholder (text-only: `*Figure 1: Description of figure.*`)
- Elements are interleaved — the table does not appear at the end; at least one prose section follows it
- Total rendered length: approximately one full page

**Rationale:** Tests element interleaving, which is where reading order prediction most commonly fails in pipeline systems.

---

### L3 — Complex

**Definition:** A document simulating a dense academic paper section, combining all five element types in a non-linear arrangement.

**Structural constraints:**

- Full heading hierarchy with at least 4 heading levels (H1–H4)
- At least 3 prose paragraphs, each containing L3-complexity inline formulas
- One L3-complexity table (with merged cells and formulas in cells)
- One L3-complexity nested list
- At least 2 L2-or-higher block equations interleaved with prose (not grouped together)
- A blockquote or callout section (using `> ` prefix) containing a key definition
- A horizontal rule (`---`) separating two major subsections
- Total rendered length: 1.5 to 2 full pages

**Rationale:** This template directly mirrors the structure of a methods section in a scientific paper — the most common real-world document type users need to parse accurately. It stresses all tool components simultaneously and is the primary template for observing cross-element failure interactions.

---

## Summary Table

| Element             | L1 (Simple)                                     | L2 (Moderate)                                      | L3 (Complex)                                           |
| :------------------ | :---------------------------------------------- | :------------------------------------------------- | :----------------------------------------------------- |
| **Nested Lists**    | 2 levels, single type, plain text               | 3 levels, mixed types, bold/italic items           | 4+ levels, mixed types, inline code and formulas       |
| **Tables**          | 3×3, plain text, single header                  | 5–6 cols, numeric + multi-line cells               | Merged cells, multi-level headers, inline formulas     |
| **Inline Formulas** | Single superscript/subscript, 1–2 per paragraph | Fractions + Greek symbols, 3–5 per paragraph       | Chained formulas, vectors, `\|` conflicts, 5+ per para |
| **Block Formulas**  | Single standalone equation                      | 2–3 equations with alignment environments          | Matrices, piecewise, 4+ line equation arrays           |
| **Mixed Layouts**   | Heading + paragraph + one table                 | Heading hierarchy + prose + table + list + formula | All elements combined, interleaved, 1.5–2 pages        |

---

## Dataset Composition

From these 15 complexity cells, the final dataset is composed as follows:

| Template Type       |  Count | Description                                              |
| :------------------ | -----: | :------------------------------------------------------- |
| Per element × level |     15 | One template per cell in the matrix above                |
| Combined documents  |      3 | One document per complexity level combining all elements |
| **Total**           | **18** |                                                          |

The 3 combined documents reuse elements defined above at consistent complexity levels (all L1, all L2, all L3) and serve as the primary stress-test documents for cross-element failure analysis.

---

_Document version: 1.0 — Definitions should be treated as fixed before template generation begins (Step 2). Any deviation from these constraints during template authoring should be logged as a dataset note._
