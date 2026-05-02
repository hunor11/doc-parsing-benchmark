## Nested Lists - Level 3 (Complex)

This document contains a four-level hierarchy with mixed list types at every level, inline code, inline formulas, and multi-sentence items.

- Transformer-Based Architectures
1. Encoder design
- Attention mechanism with complexity O(n^2) per layer
- a. Compute query-key similarity using sim( Q , K ) = QK / ⊤ d k
- b. Apply softmax normalization: output weights sum to 1 across each row α ij
- Feed-forward sublayer with hidden dimension d\_ff
- a. Activation via gelu or relu nonlinearity
- b. Residual connection preserves gradient flow: x +FF( x )
2. Decoder design with cross-attention. The decoder attends jointly to its own previous outputs and the encoder memory, making it sensitive to both local context and global document structure.
- Cross-attention keys and values drawn from encoder output enc\_out
- a. Causal masking applied via causal\_mask to prevent future token leakage
- b. Positional encoding added prior to cross-attention: PE( pos , 2 i ) = sin( pos /10000 ) 2 i / d
- Optimization Strategies
1. First-order methods
- Stochastic gradient descent with momentum parameter μ
- a. Update rule: w = w - lr * grad
- b. Nesterov variant uses lookahead gradient for faster convergence
- Adam optimizer tracks first and second moment estimates and mt v t
- a. Bias correction applied at each step: = m ^ t m /(1 t β ) 1 t
- b. Effective learning rate is lr / (sqrt(v\_hat) + eps)
2. Second-order methods approximate the Hessian matrix to scale gradients. These methods converge faster per iteration but are computationally expensive for large models. H
- L-BFGS maintains a low-rank approximation using m vector pairs
- a. Memory cost is where is parameter count O ( m ⋅ d ) d
- b. Suitable for full-batch optimization on small datasets

## Evaluation Protocols

1. Held-out test sets
2. Standard split uses random\_seed for reproducibility
- a. Stratified sampling preserves class balance: equal across splits P ( y = k )
- b. Report mean and standard deviation over multiple seeds
5. Cross-validation with folds reduces variance in performance estimates k
- a. Compute metric for each fold, report M ± M ˉ σ M
- b. Nested CV required when tuning hyperparameters
2. Benchmark datasets provide standardized evaluation across research groups. Each benchmark targets a specific capability, so no single dataset provides a complete picture of model quality.
9. Document understanding benchmarks include DocVQA , InfoVQA , and ChartQA
- a. Metrics vary: exact match , normalized edit distance , ANLS EM NED
- b. Leaderboard results must specify the inference\_config used