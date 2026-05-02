## Block Formulas - Level 3 (Complex)

This document embeds matrix expressions, a piecewise definition, and a multi-step equation array within a sequence of prose paragraphs. Equations are not grouped; each is surrounded by descriptive text.

The scaled dot-product attention mechanism operates on three input matrices. Given query matrix , key matrix , and value matrix , the output is computed as: Q K V

$$A t t e n t i o n ( Q , K , V ) = \text {softmax} \left ( \frac { Q K ^ { \top } } { \sqrt { d _ { k } } } \right ) V$$

These three matrices are obtained by applying learned linear projections to the input sequence . The projection is expressed compactly using a stacked matrix formulation: X ∈ R n × d model

$$\begin{bmatrix} Q \\ K \\ V \end{bmatrix} = \begin{bmatrix} W _ { Q } \\ W _ { K } \\ W _ { V } \end{bmatrix} X , \quad W _ { Q } , W _ { K } , W _ { V } \in \mathbb { R } ^ { d _ { k } \times d _ { m o d e } }$$

The computational cost of the attention operation scales quadratically with sequence length , since the product produces an matrix. This motivates the use of approximate or sparse attention variants for long documents. n QK ⊤ n × n

The activation function applied to intermediate representations affects both training dynamics and the model's expressiveness. A commonly used piecewise variant, the ELU function, is defined as:

$$f ( x ) = \begin{cases} x & \text {if } x > 0 \\ \alpha \left ( e ^ { x } - 1 \right ) & \text {if } x \leq 0 \end{cases}$$

Unlike ReLU, ELU produces negative outputs for , which keeps the mean activation closer to zero and can accelerate convergence. The parameter controls the saturation value in the negative region. x ≤ 0 α &gt; 0

The full forward pass through a single transformer layer involves layer normalisation, attention, a residual connection, and a feed-forward sublayer. The derivation of the layer output from its input can be expanded step by step: z (ℓ) x (ℓ)

(

)

$$a ^ { ( \ell ) } = L a v e r N o r m \left ( x ^ { ( \ell ) } \right )$$

$$s ^ { ( \ell ) } = A t t e n t i o n \left ( a ^ { ( \ell ) } W _ { Q } , \ a ^ { ( \ell ) } W _ { K } , \ a ^ { ( \ell ) } W _ { V } \right )$$

$$r ^ { ( \ell ) } = x ^ { ( \ell ) } + s ^ { ( \ell ) }$$

$$z ^ { ( \ell ) } = r ^ { ( \ell ) } + F F \left ( L a v e r N o r m ( r ^ { ( \ell ) } ) \right )$$

Each residual addition in the above derivation preserves the gradient path across layers, which is the primary mechanism enabling stable training of deep networks.