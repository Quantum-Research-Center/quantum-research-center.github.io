## How do we describe two systems at once?

We know how to describe one qubit: a vector in a two-dimensional space. Now take two qubits, A and B. What is the state space of the pair? The first guess is to list both states, a vector for A and a vector for B, which would need \(2 + 2\) complex numbers. Count instead what can be measured. Measuring both qubits gives one of four joint outcomes, 00, 01, 10 and 11, and these are perfectly distinguishable. A space with four perfectly distinguishable states has dimension four, and the superposition principle allows any combination of them:

\[
\ket\psi = c_{00}\ket{00} + c_{01}\ket{01} + c_{10}\ket{10} + c_{11}\ket{11} .
\]

The joint space is built from pairs of outcomes, so its dimension is the product of the parts' dimensions, not their sum. That construction is the tensor product, written \(\mathcal H_A \otimes \mathcal H_B\).

## Building the space

Given orthonormal bases \(\ket i\) of A and \(\ket j\) of B, the vectors \(\ket i \otimes \ket j\), written \(\ket{ij}\) for short, form an orthonormal basis of \(\mathcal H_A \otimes \mathcal H_B\), which therefore has dimension \(d_A d_B\). The product of two vectors \(\ket a = \sum_i a_i\ket i\) and \(\ket b = \sum_j b_j\ket j\) is the vector with components \(a_i b_j\):

\[
\ket a \otimes \ket b = \sum_{i,j} a_i b_j \ket{ij} .
\]

For example, \(\ket+ \otimes \ket+\), with \(\ket+ = (\ket0 + \ket1)/\sqrt2\), has the four components \(\tfrac12(1, 1, 1, 1)\) in the order 00, 01, 10, 11. The product is linear in each factor, and inner products multiply, \(\big(\bra a \otimes \bra b\big)\big(\ket{a'} \otimes \ket{b'}\big) = \braket{a}{a'}\braket{b}{b'}\), so two products are orthogonal when either pair of factors is.

Why must the dimension multiply? Physically, the reason is that the joint state is fixed by the statistics of measurements made on the parts separately, and their correlations. The [Composite Systems](/education/foundations/04-composition.html) chapter of Quantum Foundations turns this principle, local tomography, into the rule that the number of parameters of a pair is the product of the parts' numbers.

## Most vectors are not products

Every product \(\ket a \otimes \ket b\) lies in the joint space, but the joint space holds much more. For two qubits, a product has components \(c_{ij} = a_i b_j\), so its four amplitudes satisfy

\[
c_{00}\,c_{11} = c_{01}\,c_{10} ,
\]

since both sides equal \(a_0a_1b_0b_1\). Conversely, any vector meeting this condition factorises. The condition fails for most vectors. The Bell state \((\ket{00} + \ket{11})/\sqrt2\) has \(c_{00}c_{11} = \tfrac12\) but \(c_{01}c_{10} = 0\), so it is not a product of a state of A and a state of B: it is entangled. Counting parameters makes the point general. Product states of \(n\) qubits need about \(2n\) real numbers, while general states need \(2^{n+1} - 2\), so almost every state of many qubits is entangled. This exponential room is what quantum computers work in and why classical computers struggle to follow them.

## Operators on the parts

An operation on A alone acts on the joint space as \(U \otimes I\), and in general \((S \otimes T)(\ket a \otimes \ket b) = S\ket a \otimes T\ket b\). As matrices, \(S \otimes T\) is the Kronecker product, each entry of \(S\) multiplied by the whole matrix \(T\). Operations of this form, done separately on each part, turn products into products. To create entanglement, an operation must act on both parts at once in a way that does not factorise, as the controlled-NOT and controlled-Z gates do.

## A worked example

Start from the product \(\ket+ \otimes \ket+ = \tfrac12(\ket{00} + \ket{01} + \ket{10} + \ket{11})\), and apply the controlled-Z gate, which flips the sign of \(\ket{11}\):

\[
\ket\psi = \tfrac12\big(\ket{00} + \ket{01} + \ket{10} - \ket{11}\big).
\]

Test the factorisation condition: \(c_{00}c_{11} = -\tfrac14\) while \(c_{01}c_{10} = \tfrac14\). They differ, so \(\ket\psi\) is entangled, created by one gate from a product.

What does the entanglement mean? Group the terms by the state of A:

\[
\ket\psi = \tfrac{1}{\sqrt2}\Big(\ket0 \otimes \ket+ \;+\; \ket1 \otimes \ket-\Big).
\]

Measure A in the basis \(\ket0, \ket1\). Each outcome has probability \(1/2\), and afterwards B is in \(\ket+\) if A gave 0, and in \(\ket-\) if A gave 1. A subsequent measurement of B in the basis \(\ket\pm\) then agrees with A's result every time. Measured on its own, B shows each of \(\ket\pm\) half the time, with no trace of any particular state: the information is in the correlation, not in either part.

## Where it leads

The tensor product is how every multi-part system is described. [[bipartite-entanglement|Entanglement]] is the study of its non-product vectors, and the [[no-cloning-theorem|no-cloning theorem]] is a statement about maps into a doubled space. [[quantum-circuits|Quantum circuits]] act on tensor products of qubits, one wire per factor. For [[identical-particles|identical particles]] only the symmetric or antisymmetric part of the product is allowed, and two angular momenta combine by splitting their product space, the [[addition-of-angular-momenta|addition of angular momenta]]. Describing a part of a larger system on its own, the reduced state, leads to density operators and to [[completely-positive-maps|completely positive maps]]. The [Multi-Qubit Computation](/education/computing/06-composite-systems.html) chapter of the Quantum Computing course works with registers of many qubits.
