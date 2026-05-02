## Inline Formulas - Level 2 (Moderate)

This document embeds moderately complex inline formulas - fractions, Greek symbols, and combined subscript-superscript expressions - within domain-appropriate prose. Between three and five formulas appear per paragraph.

In gradient-based optimisation, a learning rate controls the magnitude of each parameter update. The update rule at step   modifies each weight by , where is the scalar loss. For adaptive methods, the effective rate is scaled by , making it sensitive to the curvature of the loss surface. α t -α ∂ w ∂ L L + ϵ v t α

A Gaussian distribution with mean and variance assigns probability density to each input value. When inputs are standardised so that and , the distribution simplifies considerably. Batch normalisation approximates this transformation by computing as the normalised activation of unit in sample  , using running estimates of and accumulated during training. μ σ 2 σ 2 π 1 μ = 0 σ = 1 x ^ i ( k ) k i μ σ

The attention score between query vector and key vector is computed as , where is the key dimensionality. The denominator prevents the dot product from growing large in high-dimensional spaces, which would push the softmax function into regions with near-zero gradient. The resulting weight represents how much token   attends to token . q i k j d k q ⋅ k i j d k d k α ij i j