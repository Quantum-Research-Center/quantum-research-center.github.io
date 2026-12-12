## How does a measured quantity become an operator?

A Stern–Gerlach magnet measures an atom's spin along its axis and gives one of two values, up or down. An energy measurement on an atom gives one of its energy levels. Each measurement has numerical outcomes \(a_1, a_2, \dots\), and for each outcome a set of states that give it with certainty. We would like to pack all of this into a single object that we can compute with: one that returns the average value in any state, and from which the outcomes and their states can be recovered. That object is a Hermitian operator, one equal to its own adjoint, \(A = A^\dagger\).

## Building the operator from the measurement

Suppose the measurement's outcomes are perfectly distinguishable, so that the states giving outcome \(a_k\) span a subspace, and different outcomes give orthogonal subspaces. Let \(P_k\) be the [[projectors|projector]] onto the \(k\)th one. A state \(\ket\psi\) gives outcome \(a_k\) with probability \(p_k = \bra\psi P_k \ket\psi\), and the average outcome is

\[
\sum_k a_k\,p_k = \bra\psi \Big(\sum_k a_k P_k\Big) \ket\psi = \bra\psi A \ket\psi, \qquad A = \sum_k a_k P_k .
\]

So the operator \(A\) carries the average directly, and it carries more: \(A^2 = \sum_k a_k^2 P_k\) gives the average of the squared outcome, hence the spread. Because each \(a_k\) is real and each \(P_k = P_k^\dagger\), the adjoint of \(A\) is \(\sum_k \overline{a_k} P_k^\dagger = A\). A measurement with real outcomes and orthogonal outcome states always produces a Hermitian operator.

## Going back: from the operator to the measurement

Does every Hermitian operator come from a measurement in this way? Two short arguments show that its eigenvalues and eigenvectors have the right properties.

- **Its eigenvalues are real.** If \(A\ket v = \lambda\ket v\), then \(\lambda\braket{v}{v} = \braket{v}{Av} = \braket{Av}{v} = \overline\lambda\braket{v}{v}\), using \(A = A^\dagger\) in the middle step. Since \(\braket{v}{v} > 0\), \(\lambda = \overline\lambda\).
- **Eigenvectors for different eigenvalues are orthogonal.** If \(A\ket u = \mu\ket u\) and \(A\ket v = \lambda\ket v\) with \(\mu \ne \lambda\), then \(\lambda\braket{u}{v} = \braket{u}{Av} = \braket{Au}{v} = \mu\braket{u}{v}\), using that \(\mu\) is real. So \(\braket{u}{v} = 0\).

Real eigenvalues are possible measured values, and orthogonal eigenvectors are outcomes that one measurement can tell apart. The [[spectral-theorem|spectral theorem]] completes the picture: the eigenvectors of a Hermitian operator form an orthonormal basis, so \(A = \sum_k a_k P_k\) with \(P_k\) the projector onto the eigenvectors of \(a_k\). Hermitian operators and measurements with real outcomes are two descriptions of the same thing, which is why [[observables|observables]] are Hermitian.

Real eigenvalues alone are not enough. The operator \(B = \begin{pmatrix} 1 & 1 \\ 0 & -1 \end{pmatrix}\) has eigenvalues \(1\) and \(-1\), with eigenvectors \(\ket0\) and \((\ket0 - 2\ket1)/\sqrt5\). They are not orthogonal: their overlap squared is \(1/5\). A state that gives \(-1\) with certainty would pass a test for \(+1\) a fifth of the time, so no measurement has these outcome states. \(B\) is not Hermitian, since \(B^\dagger\) has its off-diagonal 1 in the other corner.

## Observables generate motion

Hermitian operators have a second role. For Hermitian \(H\), the operator \(U(t) = e^{-iHt}\) satisfies \(U(t)^\dagger = e^{iHt} = U(t)^{-1}\), so it is unitary for every \(t\), and \(U(s)U(t) = U(s+t)\). Stone (1932) proved the converse: every continuous one-parameter family of unitaries with this composition law has the form \(e^{-iHt}\) for exactly one Hermitian \(H\), its generator. The same operator is then both a quantity that can be measured and a motion that can be applied. Energy, the [[hamiltonian|Hamiltonian]], generates time evolution; momentum generates translations in space; angular momentum generates rotations. A quantity whose generator commutes with the Hamiltonian is conserved.

## A worked example

Take the spin component halfway between the \(x\) and \(z\) axes, \(A = (X + Z)/\sqrt2\):

\[
A = \frac{1}{\sqrt2}\begin{pmatrix} 1 & 1 \\ 1 & -1 \end{pmatrix}, \qquad A^\dagger = A, \qquad A^2 = I .
\]

From \(A^2 = I\) the eigenvalues square to one, so they are \(\pm1\). The eigenvector for \(+1\) is \(\cos\tfrac\pi8\ket0 + \sin\tfrac\pi8\ket1\), a spin pointing along the axis at \(45^\circ\) between \(z\) and \(x\).

In the state \(\ket0\), the average is \(\bra0 A \ket0 = 1/\sqrt2 \approx 0.707\). Directly from the outcomes: \(+1\) occurs with probability \(\cos^2\tfrac\pi8 = \tfrac12\big(1 + \tfrac1{\sqrt2}\big) \approx 0.854\) and \(-1\) with \(\approx 0.146\), and \(0.854 - 0.146 = 0.707\). The spread is \(\bra0 A^2 \ket0 - \bra0 A\ket0^2 = 1 - \tfrac12 = \tfrac12\).

As a generator, because \(A^2 = I\) the exponential series splits into even and odd terms, \(e^{-iAt} = \cos t\, I - i\sin t\, A\). At \(t = \pi/2\) this is \(-iA\), which is \(A\) itself up to an overall phase. And \(A\) is the Hadamard gate: the same matrix is an observable, a spin component, and a reversible gate, a rotation by \(\pi\) about that spin's axis.

## Where it leads

The spectral theorem turns a Hermitian operator into its outcomes and projectors, and the [[eigenvalues-and-eigenvectors|eigenvalue problem]] is how they are found in practice. When two Hermitian operators commute they share an eigenbasis and are [[compatible-observables|compatible]]; when they do not, the [[uncertainty-relations|uncertainty relations]] bound how sharply both can be fixed. The Hamiltonian, through \(e^{-iHt}\), connects them to [[unitary-operators|unitary]] dynamics.

In infinite dimensions, operators such as position and momentum are defined only on part of the space, and "Hermitian" has to be sharpened to "self-adjoint", with matching domains, before the spectral theorem and Stone's theorem apply. The [Observables and Uncertainty](/education/foundations/10-observables.html) chapter of Quantum Foundations develops this, and [Infinite Dimensions](/education/foundations/16-infinite-dimensions.html) shows why the domains matter.
