# Inline Formulas — Level 1 (Simple)  

This document embeds simple inline formulas — single-variable expressions with superscripts or subscripts only — within plain English prose. At most two formulas appear per paragraph. No Greek symbols, fractions, or complex operators are used.  

The computational cost of a naive matrix multiplication grows as $n^{3}$, which becomes prohibitive for large inputs. When the input size doubles, the runtime increases by a factor of $2^{3}$, making algorithmic efficiency critical in document layout analysis.  

A sequence of token embeddings is indexed as $x_i$, where each position in the document contributes one vector to the input representation. The total sequence length is denoted $n$, and the memory required to store all embeddings scales linearly with $n$.  

The probability assigned to the correct output label at position $t$ is written as $p_t$. Averaging this quantity over all positions in the document gives a single scalar summary of extraction quality.  

Pixel intensity in a grayscale document image is represented as $v_{ij}$ for the pixel at row $i$ and column $j$. Thresholding operations compare $v_{ij}$ against a fixed cutoff to produce binary masks used in layout segmentation.  