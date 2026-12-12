## What is a measurable quantity in quantum mechanics?

Classical mechanics gives every quantity a value at every moment: the particle is somewhere, moving with some momentum, and a measurement reads those values off. Quantum mechanics keeps the quantities, position, momentum, energy, angular momentum, spin, but changes what they are. Each becomes a [[hermitian-operators|Hermitian operator]] \(A\), whose [[spectral-theorem|spectral decomposition]] \(A = \sum_k a_k P_k\) lists the values a measurement can return and the projectors that decide their probabilities. The earlier pages built that dictionary. This one asks what follows from it: how we know which operator belongs to which quantity, what happens when quantities are measured one after another, and whether they had values before anyone looked.

## Which operator is momentum?

An operator is fixed only once we know what it must do. Quantum mechanics answers through symmetry. Moving a system a distance \(a\) along a line changes its wavefunction from \(\psi(x)\) to \(\psi(x - a)\). That family of moves is unitary and composes by adding distances, so by Stone's theorem it has the form \(e^{-iap/\hbar}\) for one Hermitian operator \(p\). Comparing the two sides for small \(a\), \(\psi(x - a) \approx \psi(x) - a\,\psi'(x)\) and \(e^{-iap/\hbar}\psi \approx \psi - \tfrac{ia}{\hbar}\,p\psi\), gives

\[
p = -i\hbar\,\frac{d}{dx} .
\]

Momentum is the generator of translations, and the same reasoning makes angular momentum the generator of rotations and energy, the [[hamiltonian|Hamiltonian]], the generator of time evolution. Their commutators then follow from how the symmetries combine; for instance \([x, p] = i\hbar\) because shifting and then reading the position differs from reading and then shifting. Spin has no classical counterpart, but it is fixed the same way, as the part of [[angular-momentum|angular momentum]] that generates rotations of a particle's internal state.

## Measuring one quantity, then another

A [[stern-gerlach-experiment|Stern–Gerlach]] magnet measures a spin-\(\tfrac12\) particle's spin along its axis, giving \(\pm\tfrac\hbar2\); the observables for the \(z\) and \(x\) axes are \(\tfrac\hbar2 Z\) and \(\tfrac\hbar2 X\). Send atoms through a \(z\) magnet and keep those found up. Measured along \(z\) again, every one is up: the outcome repeats. Now measure them along \(x\) first. Since \(\ket{\uparrow_z} = (\ket{\uparrow_x} + \ket{\downarrow_x})/\sqrt2\), half are found up along \(x\). Keep those, and measure along \(z\) once more: since \(\ket{\uparrow_x} = (\ket{\uparrow_z} + \ket{\downarrow_z})/\sqrt2\), half are now found down.

The \(x\) measurement erased the \(z\) value. This happens because \(X\) and \(Z\) do not commute and share no eigenvector, so no state gives sharp values of both. When two observables do commute they share an eigenbasis, measuring one leaves the other's distribution alone, and they are [[compatible-observables|compatible]]. When they do not, the [[uncertainty-relations|uncertainty relations]] bound how sharply a single state can fix both.

## Did the values exist before the measurement?

Perhaps the incompatibility is only a disturbance, and every observable really has a value, which some measurements reveal and others spoil. That hope can be tested without disturbance at all, using only observables that commute. Kochen and Specker (1967) showed it fails in three or more dimensions; the version below, due to Mermin (1990) and Peres (1990), uses two qubits.

### A worked example

Arrange nine two-qubit observables, each with values \(\pm1\), in a square, writing \(XZ\) for \(X\) on the first qubit and \(Z\) on the second:

\[
\begin{array}{ccc}
XI & IX & XX \\
IZ & ZI & ZZ \\
XZ & ZX & YY
\end{array}
\]

The three observables in any row commute with one another, and so do those in any column, so each line can be measured together. The products of the operators are fixed: each row multiplies to \(+I\), the first two columns multiply to \(+I\), and the last column to \(-I\). Check the last column: for a single qubit the matrix product \(X\cdot Z\cdot Y = -iI\), and the column multiplies each qubit by that product, giving \((-i)^2 I = -I\).

Suppose each observable had a value \(v = \pm1\), the same whichever line it is measured with. Then the values in each line must multiply as the operators do. Multiply all nine values row by row: the result is \((+1)^3 = +1\). Multiply them column by column: \((+1)(+1)(-1) = -1\). Both products contain each value once, so they must be equal, and no assignment exists. Values cannot be assigned to these observables independently of which compatible ones are measured alongside them, the property called [[contextuality|contextuality]].

Turned into a game, two players each fill in one line of the square; a classical strategy wins at most \(8/9 \approx 88.9\%\) of the rounds, and players sharing two entangled pairs can win every time. Google Quantum AI reported a win rate of 98.3% on its Willow processor, one of the [contextuality experiments](/news/articles/google-contextuality-willow-science/index.html) this site has covered.

## Where it leads

The observable's projectors are the outcomes of a [[projective-measurement|projective measurement]], and the Hamiltonian, the observable for energy, sets the dynamics. The [[kochenspecker-theorem|Kochen–Specker theorem]] gives the general form of the argument above, and [[nonlocal-games|nonlocal games]] turn it into tasks between separated players. The [Observables and Uncertainty](/education/foundations/10-observables.html) chapter of Quantum Foundations develops observables from measurements with numerical outcomes.
