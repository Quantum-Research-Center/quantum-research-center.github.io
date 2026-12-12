## What can be done to a state?

A half-silvered mirror takes a photon arriving along one path and sends it out along both. A magnetic field turns a spin. A laser pulse flips a trapped ion from one level to another. Each is a rule that takes a state vector in and gives a state vector out, a map on the [[hilbert-space|Hilbert space]]. Which maps are allowed? The answer quantum mechanics gives is: linear ones, with a few further conditions that pick out unitary evolution, observables and yes–no questions.

## Why linear?

Suppose we know what a mirror does to a photon arriving along path \(\ket0\) and to one arriving along path \(\ket1\). What does it do to \(\alpha\ket0 + \beta\ket1\)? The mirror acts on each path where the photon could be, with no way to sense the weights \(\alpha\) and \(\beta\), so the natural answer is the same combination of the two results:

\[
A\big(\alpha\ket0 + \beta\ket1\big) = \alpha\,A\ket0 + \beta\,A\ket1 .
\]

A map with this property for all vectors and all complex weights is a linear operator. Quantum mechanics takes linearity as a postulate, and the [[schrodinger-equation|Schrödinger equation]] is linear in the state. Weinberg (1989) proposed small nonlinear corrections as a test of the postulate, and Gisin (1990) and Polchinski (1991) showed that they would let one party send signals faster than light by acting on half of an entangled pair, which the [[no-signalling-principle|no-signalling principle]] forbids.

Linearity has a famous consequence. A machine that copied every state would map \(\ket0\ket{\text{blank}}\) to \(\ket0\ket0\) and \(\ket1\ket{\text{blank}}\) to \(\ket1\ket1\). Being linear, it would then send \(\tfrac1{\sqrt2}(\ket0 + \ket1)\ket{\text{blank}}\) to \(\tfrac1{\sqrt2}(\ket0\ket0 + \ket1\ket1)\), an entangled pair rather than two copies of the input. No such machine exists: this is the [[no-cloning-theorem|no-cloning theorem]].

## Operators as matrices

Linearity means an operator is fixed by what it does to a basis. If \(\ket1, \dots, \ket n\) is an orthonormal basis, the numbers

\[
A_{ij} = \bra i A \ket j
\]

form a matrix whose \(j\)th column lists the components of \(A\ket j\). Acting on a state is then multiplying its column of components by this matrix, and doing \(B\) after \(A\) is the matrix product \(BA\).

The order of a product matters. For the bit flip \(X\) and the phase flip \(Z\) of a qubit,

\[
XZ = \begin{pmatrix} 0 & -1 \\ 1 & 0 \end{pmatrix}, \qquad ZX = \begin{pmatrix} 0 & 1 \\ -1 & 0 \end{pmatrix} = -XZ ,
\]

so flipping then phasing differs from phasing then flipping by a sign. How far two operators fail to commute is measured by their [[commutators|commutator]], \(AB - BA\), and it is behind the uncertainty relations.

A convenient building block is the outer product \(\ket\psi\bra\phi\), the operator that sends \(\ket\chi\) to \(\braket{\phi}{\chi}\,\ket\psi\). Every operator is a sum of them, \(A = \sum_{ij} A_{ij}\,\ket i\bra j\).

## The adjoint

The [[inner-product|inner product]] lets us move an operator from one side to the other. The adjoint \(A^\dagger\) is the operator with

\[
\braket{\phi}{A\psi} = \braket{A^\dagger\phi}{\psi} \quad\text{for all } \ket\phi, \ket\psi .
\]

Taking \(\ket\phi = \ket i\) and \(\ket\psi = \ket j\) shows \((A^\dagger)_{ij} = \overline{A_{ji}}\): the adjoint's matrix is the conjugate transpose. The special operators of quantum mechanics are defined by how they relate to their adjoints.

- **Unitary,** \(U^\dagger U = I\). Then \(\braket{U\phi}{U\psi} = \braket{\phi}{\psi}\), so every overlap and probability is kept. These describe reversible evolution and quantum gates.
- **Hermitian,** \(A = A^\dagger\). Then \(\bra\psi A\ket\psi\) is real for every state, as an average of measured values must be. These describe observables.
- **Projectors,** \(P^2 = P = P^\dagger\). These describe yes–no tests, answered yes with probability \(\bra\psi P\ket\psi\).

## A worked example

A balanced beam splitter sends a photon on path \(\ket0\) to \((\ket0 + i\ket1)/\sqrt2\) and a photon on path \(\ket1\) to \((i\ket0 + \ket1)/\sqrt2\); the factor \(i\) is the phase picked up on reflection. Those two images are the columns of its matrix:

\[
B = \frac{1}{\sqrt2}\begin{pmatrix} 1 & i \\ i & 1 \end{pmatrix}, \qquad
B^\dagger = \frac{1}{\sqrt2}\begin{pmatrix} 1 & -i \\ -i & 1 \end{pmatrix}.
\]

Multiplying, \(B^\dagger B = \tfrac12\begin{pmatrix} 1 + 1 & i - i \\ -i + i & 1 + 1 \end{pmatrix} = I\), so \(B\) is unitary and conserves probability. It is not Hermitian, since \(B^\dagger \ne B\): it is something done to a photon, not a quantity measured on it.

Now send the photon through two beam splitters, as in a Mach–Zehnder interferometer:

\[
B^2 = \frac12\begin{pmatrix} 1 + i^2 & 2i \\ 2i & i^2 + 1 \end{pmatrix} = \begin{pmatrix} 0 & i \\ i & 0 \end{pmatrix}, \qquad B^2\ket0 = i\ket1 .
\]

A photon that enters on path \(\ket0\) always leaves on path \(\ket1\). The two routes to \(\ket0\) carry amplitudes \(\tfrac12\) and \(\tfrac12 i^2 = -\tfrac12\), and they cancel; the detector on that port never fires. Up to the phase \(i\), \(B\) is a square root of the swap \(X\), the operation that the [[hilbert-space|Hilbert space]] page showed needs complex numbers.

## Where it leads

The special kinds of operator each get their own place: [[unitary-operators|unitary operators]] for dynamics and gates, [[hermitian-operators|Hermitian operators]] for observables, and [[projectors|projectors]] for measurement outcomes. What an operator does is clearest in a basis of vectors it only rescales, its [[eigenvalues-and-eigenvectors|eigenvectors]], and commutators say when two operators can share such a basis. Operators also describe states themselves once the state is uncertain: a [[density-operator|density operator]] is a positive operator of trace one.

In infinite dimensions, operators such as position and momentum cannot act on every vector, so each comes with a domain; the [Infinite Dimensions](/education/foundations/16-infinite-dimensions.html) chapter of Quantum Foundations explains why this matters. The [States and Operators](/education/programming/04-states-and-operators.html) chapter of Quantum Programming builds these matrices in code.
