## Block Formulas-Level 2 (Moderate)

This document contains multiple display equations in sequence, including an alignment environment with derivation steps, summation notation with explicit bounds, and equation labels for cross-referencing.

The cross-entropy loss for a classification task over N samples is the primary training objective. For binary labels y$\_{i}$ ∈ {0, 1} and predicted probabilities y$\_{i}$ , it is defined as:

$$\mathcal { L } = - \frac { 1 } { N } \sum _ { i = 1 } ^ { N } [ y _ { i } \log ( \hat { y } _ { i } ) + ( 1 - y _ { i } ) \log ( 1 - \hat { y } _ { i } ) ]$$

To apply gradient descent, we require the derivative of equation (1) with respect to each prediction y$\_{i}$ . The derivation proceeds by differentiating the two logarithmic terms separately:

$$\frac { \partial \mathcal { L } } { \partial \hat { y } _ { i } } = - \frac { 1 } { N } \left ( \frac { y _ { i } } { \hat { y } _ { i } } - \frac { 1 - y _ { i } } { 1 - \hat { y } _ { i } } \right )$$

$$= - \frac { 1 } { N } \cdot \frac { y _ { i } ( 1 - \hat { y } _ { i } ) - ( 1 - y _ { i } ) \hat { y } _ { i } } { \hat { y } _ { i } ( 1 - \hat { y } _ { i } ) }$$

$$= - \frac { 1 } { N } \cdot \frac { y _ { i } - \hat { y } _ { i } } { \hat { y } _ { i } ( 1 - \hat { y } _ { i } ) }$$

The quantity in equation (4) equals zero when y$\_{i}$ = y$\_{i}$ , confirming that the gradient vanishes at a perfect prediction. In practice, a batch approximation replaces the full sum in (1) with a random subset of B ≪ N samples per update step, giving an unbiased estimate of the true gradient.