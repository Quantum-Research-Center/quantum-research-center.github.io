## Which states does an operator leave alone?

An operator usually turns a vector into a different vector, pointing somewhere new. But some vectors only get rescaled:

\[
A\ket v = \lambda\ket v, \qquad \ket v \ne 0 .
\]

Such a \(\ket v\) is an eigenvector of \(A\), and the number \(\lambda\) is its eigenvalue. Why single these out? Because on them the operator is as simple as it can be, multiplication by a number, and an operator that is simple on a whole basis of vectors is simple everywhere. Most of what it means to "solve" a quantum problem is to find this basis.

## Why the eigenbasis makes everything easy

Suppose \(A\) has a basis of eigenvectors \(\ket{v_1}, \dots, \ket{v_n}\) with eigenvalues \(\lambda_1, \dots, \lambda_n\). Write any state in that basis, \(\ket\psi = \sum_k c_k\ket{v_k}\). Then, by [[linear-operators|linearity]],

\[
A\ket\psi = \sum_k \lambda_k c_k\ket{v_k}, \qquad A^m\ket\psi = \sum_k \lambda_k^m c_k\ket{v_k}, \qquad f(A)\ket\psi = \sum_k f(\lambda_k)\, c_k\ket{v_k} .
\]

Applying the operator, or any power or function of it, acts on each coefficient separately. In this basis the matrix of \(A\) is diagonal, with the eigenvalues down the diagonal; finding the eigenvectors is called diagonalising \(A\).

The function that matters most is the exponential. Time evolution under a [[hamiltonian|Hamiltonian]] \(H\) is \(e^{-iHt/\hbar}\), so if \(H\ket{E_k} = E_k\ket{E_k}\),

\[
\ket{\psi(t)} = \sum_k c_k\, e^{-iE_k t/\hbar}\ket{E_k} .
\]

An energy eigenstate on its own only gains an overall phase, which changes no prediction: it is a stationary state. Everything that happens in time happens because a state mixes several energies, and their phases turn at different rates. Solving the time-independent [[schrodinger-equation|Schrödinger equation]], \(H\ket E = E\ket E\), is this eigenvalue problem.

## Finding them

If \(A\ket v = \lambda\ket v\) with \(\ket v \ne 0\), then \((A - \lambda I)\ket v = 0\), so \(A - \lambda I\) sends a nonzero vector to zero and cannot be inverted. That happens exactly when its determinant vanishes:

\[
\det(A - \lambda I) = 0 .
\]

For an \(n \times n\) matrix this is a polynomial equation of degree \(n\), the characteristic equation, whose roots are the eigenvalues. For \(2 \times 2\) matrices it reads \(\lambda^2 - (\operatorname{tr} A)\,\lambda + \det A = 0\). Each root is then put back into \((A - \lambda I)\ket v = 0\) to find its eigenvectors. Beyond small cases this is done numerically, and for the Hamiltonians of molecules and materials, whose matrices are astronomically large, it is the central difficulty of quantum chemistry and condensed-matter physics.

Two things can go wrong. Several independent eigenvectors may share one eigenvalue, a degeneracy; then any combination of them is also an eigenvector, and the basis within that subspace is a free choice. And some operators have too few eigenvectors to form a basis: \(\begin{pmatrix} 1 & 1 \\ 0 & 1 \end{pmatrix}\) has only the eigenvalue 1, and only multiples of \(\ket0\) as eigenvectors. The operators of quantum mechanics avoid the second problem. [[hermitian-operators|Hermitian operators]] have real eigenvalues and orthogonal eigenvectors, and the [[spectral-theorem|spectral theorem]] guarantees a full orthonormal eigenbasis for them and for unitaries.

## Eigenvalues of unitaries are phases

If \(U\) is [[unitary-operators|unitary]] and \(U\ket v = \lambda\ket v\), lengths are preserved, so \(\|v\| = \|Uv\| = |\lambda|\,\|v\|\) and \(|\lambda| = 1\). Every eigenvalue of a unitary is a phase \(e^{i\theta}\). Reading off that phase is [[phase-estimation|phase estimation]], the subroutine at the heart of Shor's algorithm and of quantum chemistry on a quantum computer.

## A worked example

A particle in a double well can sit on the left, \(\ket L\), or on the right, \(\ket R\), each with energy \(E_0\), and it tunnels between them with amplitude \(\Delta > 0\):

\[
H = \begin{pmatrix} E_0 & -\Delta \\ -\Delta & E_0 \end{pmatrix} .
\]

The trace is \(2E_0\) and the determinant \(E_0^2 - \Delta^2\), so the characteristic equation \(\lambda^2 - 2E_0\lambda + E_0^2 - \Delta^2 = 0\) gives \(\lambda = E_0 \mp \Delta\). Putting each back in, the eigenvectors are

\[
\ket{+} = \tfrac{1}{\sqrt2}(\ket L + \ket R), \qquad \ket{-} = \tfrac{1}{\sqrt2}(\ket L - \ket R),
\]

with energies \(E_0 - \Delta\) and \(E_0 + \Delta\).

The stationary states are spread over both wells, and tunnelling splits their energies by \(2\Delta\).

Now start the particle on the left. In the eigenbasis \(\ket L = (\ket+ + \ket-)/\sqrt2\), and each part turns its own phase:

\[
\ket{\psi(t)} = \tfrac{1}{\sqrt2}\Big(e^{-i(E_0 - \Delta)t/\hbar}\ket+ + e^{-i(E_0 + \Delta)t/\hbar}\ket-\Big).
\]

The amplitude to be found on the right is \(\braket{R}{\psi(t)} = \tfrac12 e^{-iE_0 t/\hbar}\big(e^{i\Delta t/\hbar} - e^{-i\Delta t/\hbar}\big)\), so

\[
P_R(t) = \sin^2(\Delta t/\hbar) .
\]

The particle swings from left to right and back with frequency \(2\Delta/h\), the energy splitting divided by Planck's constant. In the ammonia molecule the nitrogen atom tunnels through the plane of the hydrogens in exactly this way; the splitting corresponds to \(23.87\) GHz, the frequency of the first maser, so the nitrogen crosses from one side to the other in about \(21\) picoseconds.

## Where it leads

The spectral theorem turns this into a statement about every observable: it is a sum of eigenvalues times projectors onto eigenvectors, and measuring it gives an eigenvalue with the probability of the matching projection. When an exact eigenbasis is out of reach, [[perturbation-theory|perturbation theory]] builds one from a nearby problem that is solved. The same splitting into stationary states and phases describes a qubit driven by a field, which the [Rabi Oscillations and Coherent Control](/education/experiments/13-rabi.html) chapter of Quantum Experiments follows in the laboratory.
