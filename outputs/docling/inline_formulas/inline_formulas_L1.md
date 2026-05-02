## Inline Formulas - Level 1 (Simple)

This document embeds simple inline formulas - single-variable expressions with superscripts or subscripts only - within plain English prose. At most two formulas appear per paragraph. No Greek symbols, fractions, or complex operators are used.

The computational cost of a naive matrix multiplication grows as , which becomes prohibitive for large inputs. When the input size doubles, the runtime increases by a factor of , making algorithmic efficiency critical in document layout analysis. n 3 2 3

A sequence of token embeddings is indexed as , where each position in the document contributes one vector to the input representation. The total sequence length is denoted , and the memory required to store all embeddings scales linearly with . x i n n

The probability assigned to the correct output label at position is written as . Averaging this quantity over all positions in the document gives a single scalar summary of extraction quality. t p t

Pixel intensity in a grayscale document image is represented as for the pixel at row   and column . Thresholding operations compare against a fixed cutoff to produce binary masks used in layout segmentation. v ij i j v ij