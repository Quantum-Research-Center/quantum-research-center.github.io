## What kind of object is a quantum state?

A photon meets a half-silvered mirror and leaves in neither the transmitted beam nor the reflected one, but in a combination of both; a second half-silvered mirror can recombine the beams so that one of the two detectors behind it never fires. An electron's spin, measured along one axis, gives one of two answers, yet before the measurement it can point along any direction in between. Whatever we use to describe states has to do three things: combine two states into a new one, assign to any pair of states a probability that one will be found when the other was prepared, and count how many outcomes a system can give. Each demand adds one piece of structure, and together they make a Hilbert space.

## Combining states: a vector space

The recombined photon shows that a combination of two paths is not a coin toss between them: if it were, both detectors would sometimes fire. The weights in the combination must be able to cancel. So we write states as vectors, \(\ket{\psi} = \alpha\ket{0} + \beta\ket{1}\), with numbers \(\alpha\) and \(\beta\) that can be negative or complex, and we allow any such combination. A set closed under adding and rescaling is a vector space, and the combination is a [[superposition|superposition]].

Not every vector is a different state. Multiplying \(\ket\psi\) by a nonzero number changes no prediction, so a state is really a ray, all multiples of one vector. We usually pick the representative of length one and remember that an overall phase \(e^{i\theta}\) means nothing.

## Comparing states: the inner product

How likely is a system prepared in \(\ket\psi\) to pass a test for \(\ket\phi\)? The answer must depend on how much the two vectors overlap, and the inner product measures that:

\[
\braket{\phi}{\psi} = \sum_i \overline{\phi_i}\,\psi_i ,
\]

where the bar is complex conjugation. Conjugating the first vector makes \(\braket{\psi}{\psi} = \sum_i |\psi_i|^2\) a nonnegative real number, the squared length, which is zero only for the zero vector. The [[born-rule|Born rule]] then gives the probability as \(|\braket{\phi}{\psi}|^2\) for vectors of length one. For a qubit, \(\ket{+} = (\ket0 + \ket1)/\sqrt2\) passes a test for \(\ket0\) with probability \(|1/\sqrt2|^2 = 1/2\).

Probability zero means the states never pass each other's tests, so one measurement tells them apart with certainty. Perfectly distinguishable states are orthogonal vectors, and the largest number of mutually orthogonal vectors is the dimension. That is how the dimension becomes a physical quantity: 2 for a spin-\(\tfrac12\) or a qubit, 3 for a spin-1, and, since dimensions multiply when systems are combined through the [[tensor-product|tensor product]], \(2^n\) for \(n\) qubits.

## Why the numbers are complex

Could real weights do? Consider an operation that, done twice, swaps \(\ket0\) and \(\ket1\): half a beam splitter, or half a spin flip. Its matrix \(R\) would satisfy \(R^2 = X\), where \(X\) is the swap. Determinants multiply, so \((\det R)^2 = \det X = -1\), which no real number satisfies. With complex entries it works:

\[
R = \tfrac12\begin{pmatrix} 1+i & 1-i \\ 1-i & 1+i \end{pmatrix}, \qquad R^2 = \begin{pmatrix} 0 & 1 \\ 1 & 0 \end{pmatrix}.
\]

Every operation that can be done continuously can be done halfway, so continuous reversible dynamics pushes the weights to the complex numbers. The [Larger Systems](/education/foundations/08-larger-systems.html) chapter of Quantum Foundations derives the whole structure, complex numbers included, from physical assumptions of this kind.

## Why completeness matters

For a qubit nothing more is needed. But a particle in a box has infinitely many energy levels \(\ket1, \ket2, \ket3, \dots\), and states that use all of them. Is every infinite superposition allowed? Only those with finite length: \(\sum_n c_n\ket n\) is a state when \(\sum_n |c_n|^2\) is finite. These sequences form the space \(\ell^2\).

The finite superpositions alone do not suffice. A sequence of them can draw ever closer together, each new one differing from the last by less and less, while their limit is no finite superposition. If the limit were missing, a state approximated better and better by states we have would not itself be a state. Completeness rules this out: every such sequence converges to a vector in the space. A complete vector space with an inner product is a Hilbert space (von Neumann 1932), and the spaces of quantum mechanics also have a countable orthonormal basis, as \(\ell^2\) does.

### A worked example

Take \(c_n = 1/n\). Since \(\sum_{n\ge1} 1/n^2 = \pi^2/6\), the vector

\[
\ket\psi = \frac{\sqrt6}{\pi}\sum_{n=1}^{\infty}\frac1n\ket n
\]

has length one. The particle is in the lowest level with probability \(6/\pi^2 \approx 0.608\), and in one of the first ten with probability about \(0.942\). Cut the sum off after \(N\) terms to get \(\ket{\psi_N}\), a finite superposition. The distance to \(\ket\psi\) is the length of the tail,

\[
\big\|\ket\psi - \ket{\psi_N}\big\| = \frac{\sqrt6}{\pi}\Big(\sum_{n>N}\frac1{n^2}\Big)^{1/2} \approx \frac{\sqrt6}{\pi}\cdot\frac1{\sqrt N},
\]

about \(0.24\) for \(N = 10\), and it shrinks to zero. The truncations approach \(\ket\psi\), which belongs to the space even though no finite superposition equals it.

Change the coefficients to \(c_n = 1/\sqrt n\) and the squared lengths of the truncations are \(\sum_{n\le N} 1/n\), which grow without bound. Those truncations, once normalised, approach no vector, and no state has these coefficients.

## Where it leads

The rest of the mathematical language is built on this space. [[state-vectors|State vectors]] are its unit vectors, and the [[inner-product|inner product]] supplies probabilities, orthogonality and bases. [[linear-operators|Linear operators]] on it describe measurements and dynamics: Hermitian operators for observables, unitary ones for reversible evolution. The tensor product joins the spaces of separate systems, and entanglement lives in that joint space. Infinite dimensions bring operators such as position and momentum that cannot act on every vector, a complication the [Infinite Dimensions](/education/foundations/16-infinite-dimensions.html) chapter of Quantum Foundations works through.
