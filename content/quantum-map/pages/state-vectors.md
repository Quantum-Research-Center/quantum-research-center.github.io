## What does a state vector record?

Suppose someone hands us a qubit prepared in a definite way and asks what we can say about it. Not which outcome it will give, since quantum mechanics usually cannot say that, but the probability of every outcome of every test we might choose. A state vector is the record that holds all of those probabilities at once. A pure state is a unit vector \(\ket\psi\) in the [[hilbert-space|Hilbert space]], and the probability of passing a test for \(\ket\phi\) is \(|\braket{\phi}{\psi}|^2\), the squared [[inner-product|inner product]]. How much information is in such a record, and how much of it can we get back out?

## Counting what a qubit's vector holds

A qubit's vector \(\alpha\ket0 + \beta\ket1\) has two complex numbers, four real ones. Normalisation, \(|\alpha|^2 + |\beta|^2 = 1\), removes one. An overall phase \(e^{i\gamma}\) multiplies every inner product by the same unit complex number and so changes no probability; removing it leaves two. Every pure qubit state can therefore be written

\[
\ket\psi = \cos\tfrac\theta2\,\ket0 + e^{i\varphi}\sin\tfrac\theta2\,\ket1, \qquad 0 \le \theta \le \pi,\ 0 \le \varphi < 2\pi ,
\]

and \(\theta\) and \(\varphi\) are the latitude and longitude of a point on the [[bloch-sphere|Bloch sphere]]. The same count in \(d\) dimensions gives \(2d - 2\) real parameters, and for \(n\) qubits, with \(d = 2^n\), \(2^{n+1} - 2\). The record grows exponentially with the size of the system, which is why classical computers struggle to store it.

## Which phases matter

The overall phase is invisible, but the relative phase \(\varphi\) is not. The states \(\ket\pm = (\ket0 \pm \ket1)/\sqrt2\) give the same probabilities, \(1/2\) each, for a test in the basis \(\ket0, \ket1\). Yet they are orthogonal, \(\braket{+}{-} = 0\), so a test in the basis \(\ket+, \ket-\) tells them apart with certainty. A state vector is only fixed up to an overall phase; everything else in it is physical.

## A state is not a list of probabilities

Could we replace the vector by the probabilities it gives? Compare two preparations: the superposition \(\ket+\), and a fair coin that decides between preparing \(\ket0\) and \(\ket1\). In the basis \(\ket0, \ket1\) both give \(1/2\) and \(1/2\). In the basis \(\ket\pm\), the superposition passes the test for \(\ket+\) every time, while the coin-flip preparation passes it half the time. A vector holds amplitudes, and amplitudes interfere; a list of probabilities for one test cannot. The coin-flip preparation is a [[mixed-states|mixed state]], with no state vector of its own. States that do have one are the [[pure-states|pure states]], those of maximal knowledge.

## A worked example

Take \(\theta = \pi/3\) and \(\varphi = \pi/2\):

\[
\ket\psi = \tfrac{\sqrt3}{2}\ket0 + \tfrac{i}{2}\ket1 .
\]

Three tests give three different splits.

- Basis \(\ket0, \ket1\): probabilities \(3/4\) and \(1/4\).
- Basis \(\ket\pm\): \(\braket{+}{\psi} = \tfrac{1}{\sqrt2}\big(\tfrac{\sqrt3}{2} + \tfrac{i}{2}\big)\), with squared modulus \(\tfrac12\big(\tfrac34 + \tfrac14\big) = \tfrac12\), so the split is even.
- Basis \(\ket{\pm i} = (\ket0 \pm i\ket1)/\sqrt2\): conjugating \(\ket{+i}\) gives \(\braket{+i}{\psi} = \tfrac{1}{\sqrt2}\big(\tfrac{\sqrt3}{2} + \tfrac12\big)\), with probability \(\tfrac12\big(1 + \tfrac{\sqrt3}{2}\big) \approx 0.933\), and so about \(0.067\) for \(\ket{-i}\).

The averages of the three tests, counting the first outcome as \(+1\) and the second as \(-1\), are \(1/2\), \(0\) and \(\sqrt3/2\). These are the coordinates \((\cos\theta,\ \sin\theta\cos\varphi,\ \sin\theta\sin\varphi)\) of the point on the Bloch sphere, so the three averages give back \(\theta\) and \(\varphi\), and with them the vector.

Multiply \(\ket\psi\) by \(i\) and none of these numbers changes. Shift the relative phase to \(\varphi = 3\pi/2\) and the last test reverses, about \(0.067\) for \(\ket{+i}\) and \(0.933\) for \(\ket{-i}\), while the first two are unchanged.

## How much can be read back?

The example recovered the state from averages, and an average needs many copies. One qubit, measured once, gives one outcome and is changed by the measurement; estimating each average to accuracy \(\epsilon\) takes on the order of \(1/\epsilon^2\) identically prepared copies, and reconstructing a state this way is [[quantum-state-tomography|quantum state tomography]]. For \(n\) qubits the record has \(2^{n+1} - 2\) parameters, but a measurement can extract at most \(n\) bits of classical information from them, the [[holevo-bound|Holevo bound]]. The state vector predicts everything, yet most of it can only be sampled.

## Where it leads

Combining state vectors is [[superposition|superposition]], the source of interference. [[dirac-notation|Dirac notation]] gives the vectors and the tests on them a compact form, kets and bras, and the [[schrodinger-equation|Schrödinger equation]] says how a state vector changes in time when the system is left alone. For a particle, the components of the state vector in the position basis form its [[wavefunction|wavefunction]], \(\psi(x) = \braket{x}{\psi}\).

The [Quantum States and Measurement](/education/computing/04-states-measurement.html) chapter of the Quantum Computing course turns amplitudes into state vectors and practises the calculations, and [States as Predictions](/education/foundations/02-states.html) in Quantum Foundations starts from the opposite end, defining a state as a list of predictions and asking what structure that list must have.
