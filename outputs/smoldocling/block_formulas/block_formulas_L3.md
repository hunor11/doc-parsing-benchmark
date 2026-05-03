## Block Formulas-Level 3 (Complex)

This document embeds matrix expressions, a piecewise definition, and a multi-step equation array within a sequence of prose paragraphs. Equations are not grouped; each is surrounded by descriptive text.

The scaled dot-product attention mechanism operates on three input matrices. Given query matrix Q, key matrix K, and value matrix V, the output is computed as:

$$\text {Attention} ( Q , K , V ) = \text {softmax} \left ( \frac { Q K ^ { \top } } { \sqrt { d _ { k } } } \right ) V$$

These three matrices are obtained by applying learned linear projections to the input sequence X ∈ R n × d $\_{model}$. The projection is expressed compactly using a stacked matrix formulation:

$$\begin{bmatrix} Q \\ K \\ V \end{bmatrix} = \begin{bmatrix} W _ { Q } \\ W _ { K } \\ W _ { V } \end{bmatrix} X , \quad W _ { Q } , W _ { K } , W _ { V } \in \mathbb { R } ^ { d _ { k } \times d _ { model } }$$

The computational cost of the attention operation scales quadratically with sequence length n, since the QK ⊤ product produces an n × n matrix. This motivates the use of approximate or sparse attention variants for long documents.

The activation function applied to intermediate representations affects both training dynamics and the model's expressiveness. A commonly used piecewise variant, the ELU function, is defined as:

$$f ( x ) = \begin{cases} x & \text {if $x>0$} \\ \alpha ( e ^ { x } - 1 ) & \text {if $x\leq 0$} \end{cases}$$

Unlike ReLU, ELU produces negative outputs for x ≤ 0, which keeps the mean activation closer to zero and can accelerate convergence. The parameter α &gt; 0 controls the saturation value in the negative region.

The full forward pass through a single transformer layer involves layer normalisation, attention, a residual connection, and a feed-forward sublayer. The derivation of the layer output z (t) from its input x (t) can be expanded step by step:

$$a ^ { ( t ) } = \text {LayerNorm} \left ( x ^ { ( t ) } \right )$$

$$s ^ { ( t ) } = \text {Attention} \left ( a ^ { ( t ) } W _ { Q } , \, a ^ { ( t ) } W _ { K } , \, a ^ { ( t ) } W _ { V } \right )$$

$$r ^ { ( t ) } = x ^ { ( t ) } + s ^ { ( t ) }$$

$$z ^ { ( t ) } = r ^ { ( t ) } + \text {FF} \left ( \text {LayerNorm} \left ( r ^ { ( t ) } \right ) \right )$$

Each residual addition in the above derivation preserves the gradient path across layers, which is the primary mechanism enabling stable training of deep networks.