# Nested Lists — Level 3 (Complex)

This document contains a four-level hierarchy with mixed list types at every level, inline code, inline formulas, and multi-sentence items.

- **Transformer-Based Architectures**
  1. Encoder design
     - Attention mechanism with complexity `O(n^2)` per layer
       a. Compute query-key similarity using $\text{sim}(Q, K) = QK^\top / \sqrt{d_k}$
       b. Apply softmax normalization: output weights $\alpha_{ij}$ sum to 1 across each row
     - Feed-forward sublayer with hidden dimension `d_ff`
       a. Activation via `gelu` or `relu` nonlinearity
       b. Residual connection preserves gradient flow: $x + \text{FF}(x)$
  2. Decoder design with cross-attention. The decoder attends jointly to its own previous outputs and the encoder memory, making it sensitive to both local context and global document structure.
     - Cross-attention keys and values drawn from encoder output `enc_out`
       a. Causal masking applied via `causal_mask` to prevent future token leakage
       b. Positional encoding added prior to cross-attention: $\text{PE}(pos, 2i) = \sin(pos / 10000^{2i/d})$

- Optimization Strategies
  1. **First-order methods**
     - Stochastic gradient descent with momentum parameter $\mu$
       a. Update rule: `w = w - lr * grad`
       b. Nesterov variant uses lookahead gradient for faster convergence
     - Adam optimizer tracks first and second moment estimates $m_t$ and $v_t$
       a. Bias correction applied at each step: $\hat{m}_t = m_t / (1 - \beta_1^t)$
       b. Effective learning rate is `lr / (sqrt(v_hat) + eps)`
  2. Second-order methods approximate the Hessian matrix $H$ to scale gradients. These methods converge faster per iteration but are computationally expensive for large models.
     - L-BFGS maintains a low-rank approximation using `m` vector pairs
       a. Memory cost is $O(m \cdot d)$ where $d$ is parameter count
       b. Suitable for full-batch optimization on small datasets

- **Evaluation Protocols**
  1. Held-out test sets
     - Standard split uses `random_seed` for reproducibility
       a. Stratified sampling preserves class balance: $P(y=k)$ equal across splits
       b. Report mean and standard deviation over multiple seeds
     - Cross-validation with $k$ folds reduces variance in performance estimates
       a. Compute metric $M$ for each fold, report $\bar{M} \pm \sigma_M$
       b. Nested CV required when tuning hyperparameters
  2. Benchmark datasets provide standardized evaluation across research groups. Each benchmark targets a specific capability, so no single dataset provides a complete picture of model quality.
     - Document understanding benchmarks include `DocVQA`, `InfoVQA`, and `ChartQA`
       a. Metrics vary: exact match $EM$, normalized edit distance $NED$, ANLS
       b. Leaderboard results must specify the `inference_config` used
