## What does one number say about two states?

Prepare a qubit in \(\ket\psi\) and test it for \(\ket\phi\). The chance that it passes depends on both states, and quantum mechanics says it depends on them only through one complex number, their inner product \(\braket{\phi}{\psi}\). That single number has to do several jobs: give every state a length so it can be normalised, make probabilities come out between 0 and 1, and say when two states can be told apart. Each job fixes one of the rules an inner product obeys.

## Three rules, each for a reason

On \(\mathbb C^n\) the inner product is

\[
\braket{\phi}{\psi} = \sum_{i=1}^{n} \overline{\phi_i}\,\psi_i ,
\]

and for wavefunctions on a line the sum becomes an integral, \(\braket{\phi}{\psi} = \int \overline{\phi(x)}\,\psi(x)\,dx\). What matters is not the formula but three properties, which any inner product must have.

- **Linear in the second vector:** \(\braket{\phi}{\alpha\psi_1 + \beta\psi_2} = \alpha\braket{\phi}{\psi_1} + \beta\braket{\phi}{\psi_2}\). A superposition's amplitude for passing a test is the same superposition of the amplitudes of its parts. This is where interference comes from: two contributions can cancel.
- **Conjugate symmetric:** \(\braket{\psi}{\phi} = \overline{\braket{\phi}{\psi}}\). Then \(|\braket{\phi}{\psi}|^2 = |\braket{\psi}{\phi}|^2\), so \(\ket\psi\) passes a test for \(\ket\phi\) exactly as often as \(\ket\phi\) passes a test for \(\ket\psi\), and \(\braket{\psi}{\psi}\) is real.
- **Positive:** \(\braket{\psi}{\psi} > 0\) unless \(\ket\psi = 0\). So \(\|\psi\| = \sqrt{\braket{\psi}{\psi}}\) is a length, and every nonzero vector can be scaled to length one.

Why the bar over \(\phi_i\)? Without it, the vector \((1, i)\) would have \(1^2 + i^2 = 0\) as its squared length, a nonzero state of length zero. Conjugating the first vector repairs this, at the price that the inner product is conjugate-linear, not linear, in its first slot.

## Amplitudes are inner products

Pick an orthonormal basis \(\ket1, \dots, \ket n\): vectors of length one, each orthogonal to the others. The components of a state in that basis are inner products, \(\psi_i = \braket{i}{\psi}\), so

\[
\ket\psi = \sum_i \braket{i}{\psi}\,\ket i, \qquad \sum_i |\braket{i}{\psi}|^2 = \braket{\psi}{\psi} = 1 .
\]

The second identity, Pythagoras in \(n\) complex dimensions, is why the probabilities of a measurement's outcomes add up to one. The components \(\braket{i}{\psi}\) are the [[probability-amplitudes|probability amplitudes]] of the outcomes.

## Why a probability never exceeds one

The Born rule needs \(|\braket{\phi}{\psi}|^2 \le 1\) for unit vectors. Split \(\ket\psi\) into a part along \(\ket\phi\) and a part orthogonal to it:

\[
\ket\psi = \braket{\phi}{\psi}\,\ket\phi + \ket{\psi_\perp}, \qquad \braket{\phi}{\psi_\perp} = 0 .
\]

The two parts are orthogonal, so their squared lengths add: \(1 = |\braket{\phi}{\psi}|^2 + \|\psi_\perp\|^2\). Hence \(|\braket{\phi}{\psi}|^2 \le 1\), with equality only when \(\ket{\psi_\perp} = 0\), that is, when \(\ket\psi\) is \(\ket\phi\) up to a phase. This is the Cauchy–Schwarz inequality, and the same split, the orthogonal projection onto \(\ket\phi\), is how [[projective-measurement|projective measurement]] updates a state.

## Overlap limits what can be distinguished

Orthogonal states pass each other's tests with probability zero, so one measurement tells them apart. What if the overlap is not zero? Then no measurement separates them with certainty. Given one copy of \(\ket\phi\) or \(\ket\psi\), each equally likely, the best probability of naming it correctly is

\[
P_{\text{best}} = \tfrac12\Big(1 + \sqrt{1 - |\braket{\phi}{\psi}|^2}\Big)
\]

(Helstrom 1976). It runs from \(1/2\), a guess, for identical states to \(1\) for orthogonal ones. For \(\ket0\) and \(\ket+ = (\ket0 + \ket1)/\sqrt2\), \(|\braket{0}{+}|^2 = 1/2\) and the best success rate is \(\tfrac12(1 + 1/\sqrt2) \approx 0.854\). [[quantum-state-discrimination|Quantum state discrimination]] develops this, and [[fidelity|fidelity]] extends the overlap to mixed states.

The same number shows up in the lab. Two photons meeting at a balanced beam splitter leave by different ports with probability \(\tfrac12(1 - |\braket{\psi_a}{\psi_b}|^2)\), where \(\ket{\psi_a}\) and \(\ket{\psi_b}\) describe their arrival time, colour and polarisation. Identical photons never leave separately, which is the [[hongoumandel-effect|Hong–Ou–Mandel effect]], and the depth of the dip measures their overlap. The [Two-Photon Interference](/education/experiments/16-two-photon.html) chapter of Quantum Experiments derives the formula.

## A worked example

Take \(\ket\psi = \tfrac15(3\ket0 + 4i\ket1)\), of length one because \(9/25 + 16/25 = 1\). Test it in the basis \(\ket{\pm i} = (\ket0 \pm i\ket1)/\sqrt2\). Conjugating the test vector turns its \(i\) into \(-i\):

\[
\braket{+i}{\psi} = \frac{1}{5\sqrt2}\big(3 + (-i)(4i)\big) = \frac{7}{5\sqrt2}, \qquad
\braket{-i}{\psi} = \frac{1}{5\sqrt2}\big(3 + (i)(4i)\big) = -\frac{1}{5\sqrt2} .
\]

The probabilities are \(49/50\) and \(1/50\), which add to one. Forget the conjugation and the two answers swap: the state would seem almost certain to be found in \(\ket{-i}\), the wrong way round.

In the basis \(\ket\pm\) the same state gives \(\braket{+}{\psi} = (3 + 4i)/(5\sqrt2)\), with probability \(25/50 = 1/2\), and so \(1/2\) for \(\ket-\) as well. In the computational basis it gives \(9/25\) and \(16/25\). One state, three tests, three different splits; the inner product with each test vector decides them all.

## Where it leads

Once states can be compared, so can operations. [[unitary-operators|Unitary operators]] are those that keep every inner product unchanged, which is why they keep probabilities summing to one. The adjoint \(A^\dagger\) is defined by \(\braket{\phi}{A\psi} = \braket{A^\dagger\phi}{\psi}\), and [[hermitian-operators|Hermitian operators]], with \(A = A^\dagger\), have real expectation values \(\braket{\psi}{A\psi}\), as observables must. [[projectors|Projectors]] generalise the split into parallel and orthogonal parts used above. [[dirac-notation|Dirac notation]] turns the first slot into an object of its own, the bra \(\bra\phi\), the linear map that sends \(\ket\psi\) to \(\braket{\phi}{\psi}\).

The [Quantum States and Measurement](/education/computing/04-states-measurement.html) chapter of the Quantum Computing course introduces inner products as transition amplitudes and practises the calculations.
