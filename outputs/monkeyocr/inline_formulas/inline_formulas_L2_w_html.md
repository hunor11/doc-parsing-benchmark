# Inline Formulas — Level 2 (Moderate)  

This document embeds moderately complex inline formulas — fractions, Greek symbols, and combined subscript-superscript expressions — within domain-appropriate prose. Between three and five formulas appear per paragraph.  

In gradient-based optimisation, a learning rate $\alpha$ controls the magnitude of each parameter update. The update rule at step $t$ modifies each weight by $-\alpha\frac{\partial\mathcal{L}}{\partial w}$, where $\mathcal{L}$ is the scalar loss. For adaptive methods, the effective rate is scaled by $\frac{\alpha}{\sqrt{v_t+\epsilon}}$, making it sensitive to the curvature of the loss surface.  

A Gaussian distribution with mean $\mu$ and variance $\sigma^{2}$ assigns probability density $\frac{1}{\sigma\sqrt{2\pi}}$ to each input value. When inputs are standardised so that $\mu=0$ and $\sigma=1$, the distribution simplifies considerably. Batch normalisation approximates this transformation by computing $\hat{x}_{i}^{(k)}$ as the normalised activation of unit $k$ in sample $i$, using running estimates of $\mu$ and $\sigma$ accumulated during training.  

The attention score between query vector $q_i$ and key vector $k_j$ is computed as $\frac{q_i \cdot k_j}{\sqrt{d_k}}$, where $d_k$ is the key dimensionality. The denominator $\sqrt{d_k}$ prevents the dot product from growing large in high-dimensional spaces, which would push the softmax function into regions with near-zero gradient. The resulting weight $\alpha_{ij}$ represents how much token $i$ attends to token $j$.  