## When can an operator be taken apart into numbers and directions?

The pages on [[hermitian-operators|Hermitian operators]] and [[eigenvalues-and-eigenvectors|eigenvalues]] used one fact repeatedly without proving it: that a Hermitian operator has enough orthogonal eigenvectors to form a basis, so that

\[
A = \sum_i \lambda_i P_i ,
\]

with real numbers \(\lambda_i\) and projectors \(P_i\) onto orthogonal subspaces that together fill the whole space. That fact is the spectral theorem. It is what lets us read an observable as a measurement, with outcomes \(P_i\) and values \(\lambda_i\), and what lets us apply functions to operators. Why is it true, which operators does it cover, and what replaces it when the space is infinite-dimensional?

## Why it holds in finite dimensions

The proof builds the basis one vector at a time.

1. **There is at least one eigenvector.** The eigenvalues are the roots of \(\det(A - \lambda I) = 0\), a polynomial of degree \(n\). Over the complex numbers every such polynomial has a root, so \(A\) has an eigenvalue \(\lambda_1\) and an eigenvector \(\ket{v_1}\), which we normalise. Over the real numbers this step can fail: a rotation of the plane by \(90^\circ\) leaves no direction unchanged. This is one more place where quantum mechanics needs complex numbers.
2. **The rest of the space is left alone.** Let \(W\) be the vectors orthogonal to \(\ket{v_1}\). For \(\ket w\) in \(W\), Hermiticity gives \(\braket{v_1}{Aw} = \braket{Av_1}{w} = \lambda_1\braket{v_1}{w} = 0\), using that \(\lambda_1\) is real. So \(A\) maps \(W\) into itself, and on \(W\) it is again a Hermitian operator, on a space one dimension smaller.
3. **Repeat.** Step 1 applied inside \(W\) gives an eigenvector \(\ket{v_2}\) orthogonal to \(\ket{v_1}\), and so on, until after \(n\) steps the eigenvectors form an orthonormal basis.

Grouping the basis vectors by eigenvalue and letting \(P_i\) project onto each group gives \(A = \sum_i \lambda_i P_i\). When an eigenvalue is degenerate, its eigenvectors can be chosen in many ways, but its projector \(P_i\) cannot: it is the projector onto the whole eigenspace. The decomposition into \(\lambda_i\) and \(P_i\) is unique even when the eigenbasis is not.

## Which operators it covers

Step 2 is where Hermiticity was used, and it is where the theorem fails for other operators. The matrix \(\begin{pmatrix} 1 & 1 \\ 0 & 1 \end{pmatrix}\) has the eigenvector \(\ket0\), but it sends \(\ket1\), the vector orthogonal to it, to \(\ket0 + \ket1\), out of the orthogonal subspace; the induction stops.

The exact condition is normality, \(AA^\dagger = A^\dagger A\). If \(A\) has an orthonormal eigenbasis, its matrix in that basis is diagonal, and diagonal matrices commute with their conjugates, so \(A\) is normal. Conversely, the same three steps go through for every normal operator, with possibly complex \(\lambda_i\). Hermitian operators are the normal operators with real eigenvalues, and [[unitary-operators|unitary operators]], also normal, are those whose eigenvalues are phases \(e^{i\theta}\).

A related consequence matters for measurement. Two Hermitian operators that commute can be diagonalised by one common orthonormal basis, so they can be measured together; these are [[compatible-observables|compatible observables]].

## Functions of operators

With the decomposition in hand, any function of real numbers becomes a function of Hermitian operators:

\[
f(A) = \sum_i f(\lambda_i)\, P_i .
\]

For polynomials this agrees with the algebra, since \(P_iP_j = 0\) for \(i \ne j\) and \(P_i^2 = P_i\) give \(A^2 = \sum_i \lambda_i^2 P_i\). It also gives meaning to operators that no finite algebra produces: the time evolution \(e^{-iHt/\hbar}\), the square root \(\sqrt\rho\), the logarithm \(\log\rho\), and the absolute value \(|A| = \sum_i |\lambda_i| P_i\). Quantum information theory is written in these: the [[von-neumann-entropy|von Neumann entropy]] is \(-\tr(\rho\log\rho)\), and the [[trace-distance|trace distance]] is \(\tfrac12\tr|\rho - \sigma|\).

## A worked example

Take the qubit [[density-operator|density operator]]

\[
\rho = \frac14\begin{pmatrix} 3 & 1 \\ 1 & 1 \end{pmatrix} = \frac12\Big(I + \frac{1}{\sqrt2}A\Big), \qquad A = \frac{X + Z}{\sqrt2} ,
\]

where \(A\) is the spin component of the Hermitian operators page, with eigenvalues \(\pm1\) and projectors \(P_\pm\). Since \(I = P_+ + P_-\) and \(A = P_+ - P_-\),

\[
\rho = \tfrac12\big(1 + \tfrac{1}{\sqrt2}\big) P_+ + \tfrac12\big(1 - \tfrac{1}{\sqrt2}\big) P_- \approx 0.854\, P_+ + 0.146\, P_- .
\]

This is its spectral decomposition: a mixture of the two eigenstates of \(A\) with weights \(0.854\) and \(0.146\), which sum to one as they must. Now apply functions.

- **Entropy.** The entropy is less than one bit, because the state is partly known:
  \[-\tr(\rho\log_2\rho) = -0.854\log_2 0.854 - 0.146\log_2 0.146 \approx 0.601 \text{ bits.}\]
- **Distance from the maximally mixed state.** \(\rho - I/2 = \tfrac{1}{2\sqrt2}(P_+ - P_-)\) has eigenvalues \(\pm\tfrac{1}{2\sqrt2} \approx \pm 0.354\), so its trace distance from \(I/2\) is \(\tfrac12(0.354 + 0.354) \approx 0.354\).

Neither number could be computed from the matrix entries directly; both come from the eigenvalues.

## Infinite dimensions

The position operator \(x\), acting on wavefunctions by \((x\psi)(x) = x\,\psi(x)\), is self-adjoint, but it has no eigenvectors at all. An eigenvector with eigenvalue \(x_0\) would satisfy \((x - x_0)\psi(x) = 0\), so \(\psi\) would vanish everywhere except at \(x_0\), and its squared integral would be zero. The sum over projectors must change shape.

What survives is the projectors, attached to sets of values instead of single values. For an interval \(\Delta\), let \(P(\Delta)\) multiply a wavefunction by 1 inside \(\Delta\) and by 0 outside. Then \(\bra\psi P(\Delta) \ket\psi = \int_\Delta |\psi(x)|^2\,dx\) is the probability of finding the particle in \(\Delta\), and the theorem takes the form \(x = \int \lambda\, dP(\lambda)\), an integral over a projection-valued measure (von Neumann 1932). Every self-adjoint operator, bounded or not, has such a decomposition. Dirac's position eigenstates \(\ket{x}\) are a convenient shorthand for this measure rather than vectors in the space. The [Observables and Uncertainty](/education/foundations/10-observables.html) and [Infinite Dimensions](/education/foundations/16-infinite-dimensions.html) chapters of Quantum Foundations work through the details.

## Where it leads

The theorem is what makes [[observables|observables]] measurements and density operators mixtures of orthogonal pure states. Applied to the coefficient matrix of a state of two systems, the related singular value decomposition gives the [[schmidt-decomposition|Schmidt decomposition]], the standard tool for describing entanglement.
