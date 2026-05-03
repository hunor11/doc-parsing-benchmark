# Block Formulas — Level 3 (Complex)  

This document embeds matrix expressions, a piecewise definition, and a multi-step equation array within a sequence of prose paragraphs. Equations are not grouped; each is surrounded by descriptive text.  

The scaled dot-product attention mechanism operates on three input matrices. Given query matrix $Q$, key matrix $K$, and value matrix $V$, the output is computed as:  

$$
\mathrm { A t t e n t i o n } ( Q , K , V ) = \mathrm { s o f t m a x } \left( \frac { Q K ^ { \top } } { \sqrt { d _ { k } } } \right) V
$$  

These three matrices are obtained by applying learned linear projections to the input sequence $X \in \mathbb{R}^{n \times d_{\text{model}}}$. The projection is expressed compactly using a stacked matrix formulation:  

$$
\begin{array} { r l } { \left[ \begin{array} { l } { Q } \\ { K } \\ { V } \end{array} \right] = \left[ \begin{array} { l } { W _ { Q } } \\ { W _ { K } } \\ { W _ { V } } \end{array} \right] X , \qquad W _ { Q } , W _ { K } , W _ { V } \in \mathbb { R } ^ { d _ { k } \times d _ { \mathrm { m o d e l } } } } \end{array}
$$  

The computational cost of the attention operation scales quadratically with sequence length $n$, since the $QK^\top$ product produces an $n \times n$ matrix. This motivates the use of approximate or sparse attention variants for long documents.  

The activation function applied to intermediate representations affects both training dynamics and the model's expressiveness. A commonly used piecewise variant, the ELU function, is defined as:  

$$
f ( x ) = \left\{ \begin{array} { l l } { x } & { \mathrm { i f ~ } x > 0 } \\ { \alpha \left( e ^ { x } - 1 \right) } & { \mathrm { i f ~ } x \leq 0 } \end{array} \right.
$$  

Unlike ReLU, ELU produces negative outputs for $x \leq 0$, which keeps the mean activation closer to zero and can accelerate convergence. The parameter $\alpha > 0$ controls the saturation value in the negative region.  

The full forward pass through a single transformer layer involves layer normalisation, attention, a residual connection, and a feed-forward sublayer. The derivation of the layer output $z^{(\ell)}$ from its input $x^{(\ell)}$ can be expanded step by step:  

$$
a ^ { ( \ell ) } = \operatorname { L a y e r N o r m } \left( x ^ { ( \ell ) } \right)
$$  

$$
s ^ { ( \ell ) } = \mathrm { A t t e n t i o n } \Bigl ( a ^ { ( \ell ) } W _ { Q } , \ a ^ { ( \ell ) } W _ { K } , \ a ^ { ( \ell ) } W _ { V } \Bigr )
$$  

$$
r ^ { ( \ell ) } = x ^ { ( \ell ) } + s ^ { ( \ell ) }
$$  

$$
z ^ { ( \ell ) } = r ^ { ( \ell ) } + \mathrm { F F } \Bigl ( \mathrm { L a y e r N o r m } \Bigl ( r ^ { ( \ell ) } \Bigr ) \Bigr )
$$  

Each residual addition in the above derivation preserves the gradient path across layers, which is the primary mechanism enabling stable training of deep networks.  