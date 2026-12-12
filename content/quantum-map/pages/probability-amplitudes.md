## How do we chain uncertain steps together?

A process goes from a start to a finish through intermediate stages: a photon passes two beam splitters, a qubit goes through two gates, an electron crosses a crystal. In ordinary probability theory, chaining steps is bookkeeping with two rules. The chance of one particular route is the product of the chances of its steps, and the chance of reaching the finish is the sum over the routes that lead there. Quantum mechanics keeps both rules but applies them to different numbers, amplitudes, and only squares at the very end. That one change accounts for interference, and it is the arithmetic every quantum algorithm runs on.

## The two rules

Write \(\braket{f}{i}\) for the amplitude to go from \(\ket i\) to \(\ket f\), a complex number whose squared modulus is the probability, by the [[born-rule|Born rule]]. The Feynman Lectures (1965) state the rules for combining amplitudes as follows.

- **Steps in sequence multiply.** The amplitude to go from \(\ket i\) to \(\ket k\) and then from \(\ket k\) to \(\ket f\) is \(\braket{f}{k}\braket{k}{i}\).
- **Alternatives that leave no record add.** If the process can pass through any of the orthonormal states \(\ket k\) and nothing records which, the amplitude is the sum over routes,

\[
\braket{f}{i} = \sum_k \braket{f}{k}\braket{k}{i} .
\]

The second rule is not an extra assumption once states are vectors: it is the expansion of \(\ket i\) in the basis \(\ket k\), followed by taking the [[inner-product|inner product]] with \(\ket f\). And when a record is left, the routes become distinguishable, and their probabilities, not their amplitudes, add; the [[superposition|superposition]] page shows how the overlap of the records interpolates between the two cases.

Compare probabilities. With transition probabilities \(p(f|k)\) and \(p(k|i)\), the classical rule \(p(f|i) = \sum_k p(f|k)\,p(k|i)\) adds nonnegative numbers, so opening a new route can only make an outcome more likely. Amplitudes can have opposite signs or phases, so a new route can make an outcome less likely, or impossible.

## Why probabilities still add up

Chaining many steps multiplies matrices: if \(U_{ki} = \braket{k}{U i}\) is the amplitude for one step, two steps give the product \(VU\). For the probabilities of all final outcomes to sum to one, whatever the start, each step must preserve the length of the vector of amplitudes. That makes each step a [[unitary-operators|unitary]] matrix, just as conservation of probability makes each step of a classical random process a stochastic matrix, with nonnegative columns summing to one. The two theories share the shape of the rule; they differ in which numbers they multiply and which quantity they conserve.

## A worked example

The Hadamard gate sends \(\ket0\) to \((\ket0 + \ket1)/\sqrt2\) and \(\ket1\) to \((\ket0 - \ket1)/\sqrt2\), so its amplitudes are \(\braket{0}{H0} = \braket{1}{H0} = \braket{0}{H1} = \tfrac{1}{\sqrt2}\) and \(\braket{1}{H1} = -\tfrac{1}{\sqrt2}\). One Hadamard on \(\ket0\) gives each outcome with probability \(1/2\), like a fair coin. What do two in a row give?

Starting from \(\ket0\), there are two routes to each final outcome, through \(\ket0\) or through \(\ket1\):

\[
\begin{aligned}
\text{amplitude to } \ket0 &= \tfrac{1}{\sqrt2}\cdot\tfrac{1}{\sqrt2} + \tfrac{1}{\sqrt2}\cdot\tfrac{1}{\sqrt2} = 1, \\
\text{amplitude to } \ket1 &= \tfrac{1}{\sqrt2}\cdot\tfrac{1}{\sqrt2} + \tfrac{1}{\sqrt2}\cdot\big({-\tfrac{1}{\sqrt2}}\big) = 0 .
\end{aligned}
\]

The qubit returns to \(\ket0\) with certainty. Two fair coin flips in a row would give each outcome half the time; two Hadamards undo each other, because the routes to \(\ket1\) cancel.

The same count scales. Apply a Hadamard to each of \(n\) qubits, twice. One layer takes \(\ket x\) to \(\ket y\) with amplitude \((-1)^{x\cdot y}/2^{n/2}\), where \(x\cdot y\) counts the positions in which both bit strings have a 1. From \(\ket{0\cdots0}\), every intermediate \(\ket x\) is a route, and the amplitude to reach \(\ket y\) is

\[
\sum_{x} \frac{1}{2^{n/2}}\cdot\frac{(-1)^{x\cdot y}}{2^{n/2}} = \frac{1}{2^n}\sum_{x}(-1)^{x\cdot y} =
\begin{cases} 1 & y = 0\cdots0, \\ 0 & \text{otherwise}. \end{cases}
\]

For \(y \ne 0\cdots0\), half of the \(2^n\) routes carry \(+1\) and half \(-1\), and they cancel exactly. An algorithm such as [[deutschjozsa-algorithm|Deutsch–Jozsa]] places an oracle between the two layers, which flips the signs of some routes; whether the cancellation survives then reveals a global property of the oracle in a single query.

## From finitely many routes to all paths

For a particle moving through space, the intermediate states are positions at every moment, and the routes are whole paths. Feynman (1948) showed that the amplitude to travel from one point to another is a sum over all paths, each weighted by \(e^{iS/\hbar}\), where \(S\) is the classical action of the path. For large objects the phase \(S/\hbar\) changes rapidly between neighbouring paths, and they cancel except near the path where \(S\) is stationary, which is the path of classical mechanics. [[path-integrals|Path integrals]] make this precise, and the [[classical-limit|classical limit]] follows from it.

## Where it leads

The amplitudes are where the Born rule turns into numbers for experiments, and [[gleasons-theorem|Gleason's theorem]] explains why the squared modulus is the only rule consistent with the structure of the space, in three or more dimensions. The [[double-slit-experiment|double-slit experiment]] is the two-route sum, seen on a screen. The [Probability Amplitudes and Interference](/education/computing/03-amplitudes-interference.html) chapter of the Quantum Computing course develops the rules from the bookkeeping of classical transitions, from sum and product rules through signed weights to complex amplitudes.
