# Block Formulas — Level 1 (Simple)  

This document contains a single standalone display equation on its own block. The equation is a well-known identity preceded and followed by plain prose. No alignment environments, matrices, or conditional expressions are used.  

In information retrieval, the F1 score balances precision $P$ and recall $R$ into a single scalar metric. It is defined as the harmonic mean of the two quantities:  

$$
F _ { 1 } = \frac { 2 P R } { P + R }
$$  

This formula assigns equal weight to precision and recall. When either quantity is zero, the F1 score is also zero, reflecting that a system with no true positives has no practical value regardless of the other measure.  

The mean squared error between a vector of predictions $\hat{y}$ and ground truth labels $y$ over $n$ samples is a common regression loss. It penalises large deviations quadratically:  

$$
\mathrm { M S E } = \frac { 1 } { n } \sum _ { i = 1 } ^ { n } ( y _ { i } - \hat { y } _ { i } ) ^ { 2 }
$$  

Taking the square root of this quantity yields the root mean squared error, which is expressed in the same units as the target variable.  