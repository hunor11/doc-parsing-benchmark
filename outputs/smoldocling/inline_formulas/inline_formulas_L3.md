## Inline Formulas-Level 3 (Complex)

This document embeds complex inline formulas-chained expressions, vector notation, conditional membership, and pipe-character conflicts-at high density across multiple paragraphs. Five or more formulas appear per paragraph with minimal prose separation.

For all x 2 R $^{d}$, the posterior probability P (y = 1| x ) is modelled as σ (w $^{⊤}$x + b ), where σ (z) = 1+e-i is the logistic function and w 2 R d is the weight vector. The decision boundary is the hyperplane { x : w $^{⊤}$x + b = 0}, which partitions R d into two half-spaces. Regularised training minimises L (w) + λ w 2 2, where the penalty λ w 2 2 controls the ℓ$\_{2}$ -norm of the solution.

The multihead attention output is MHA (Q, K, V) = Concat (h$\_{1}$, . . . , h$\_{H}$) W $^{O}$, where each head h$\_{i}$ = Attention (QW Q i , KW i , VW i ) operates on a projected subspace of dimension d$\_{k}$ = d$\_{model}$ / H . The conditional distribution P (y | x ) factorises autoregressively as ∏ T t =1 P (y$\_{t}$ | y$\_{

A document region r is assigned a label y 2 Y by the classifier f : R d → Y . The normalised edit distance between ground truth g and prediction p is NED (g, p) = 1-ED (g, p) max (g|, p|) , where ED (·, ·) denotes the Levenshtein distance. For a corpus of N documents the macro-averaged score is ¯ S = 1 N ∑ N i =1 NED (g$\_{i}$, p$\_{i}$), and the variance Var (¯ S) = 1 N 2 ∑ N i =1 (S$\_{i}$ - ¯ S) 2 quantifies stability across the test set.