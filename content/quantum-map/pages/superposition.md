## Does the photon take both paths?

Send single photons into an interferometer: a beam splitter divides the beam into two arms, and a second beam splitter recombines them in front of two detectors. With the arms balanced, every photon reaches the same detector. Block either arm and the photons split evenly between the detectors. Opening a second route for the photon makes one detector go silent. No story in which each photon takes one arm or the other, at random, can produce that, because adding a possibility can only add to a probability. Quantum mechanics accounts for it with the superposition principle: if \(\ket a\) and \(\ket b\) are possible states, so is

\[
\ket\psi = \alpha\ket a + \beta\ket b, \qquad |\alpha|^2 + |\beta|^2 = 1
\]

for orthogonal \(\ket a\) and \(\ket b\). A superposition is one state with its own predictions, as the [[state-vectors|state vectors]] page showed by setting it against a coin-flip mixture. The question here is where its predictions differ from both of its parts, and what makes the difference disappear.

## Amplitudes add, then square

Each path from preparation to outcome \(k\) contributes an amplitude, a complex number: \(A_a\) through arm \(a\), \(A_b\) through arm \(b\). For the superposition, the amplitude of outcome \(k\) is \(\alpha A_a + \beta A_b\), and its probability is

\[
|\alpha A_a + \beta A_b|^2 = |\alpha A_a|^2 + |\beta A_b|^2 + 2\,\mathrm{Re}\big(\overline{\alpha A_a}\,\beta A_b\big).
\]

The first two terms are what a photon taking one arm or the other would give. The third, the interference term, can be positive or negative, and it depends on the relative phase of the two contributions. When it is negative enough, as at the silent detector, a possibility that has two routes is less likely than either route alone. This is the rule that [[probability-amplitudes|probability amplitudes]] formalise: amplitudes of indistinguishable alternatives add before squaring.

## What switches interference off

Suppose each arm leaves a trace, a slightly disturbed mirror or a photon scattered into the room, so that the state becomes \(\alpha\ket a\ket{m_a} + \beta\ket b\ket{m_b}\), where \(\ket{m_a}\) and \(\ket{m_b}\) are states of the environment. The probability of outcome \(k\) is now the squared length of \(\alpha A_a\ket{m_a} + \beta A_b\ket{m_b}\):

\[
|\alpha A_a|^2 + |\beta A_b|^2 + 2\,\mathrm{Re}\big(\overline{\alpha A_a}\,\beta A_b\,\braket{m_a}{m_b}\big).
\]

The interference term is multiplied by the overlap of the two traces. Identical traces leave interference untouched. Orthogonal traces, from which the arm could in principle be read, remove it completely, whether or not anyone reads them. In between, interference is partial. This is [[complementarity|complementarity]] made quantitative, and when the traces are spread through an uncontrolled environment it is [[decoherence|decoherence]].

## A worked example

In the interferometer, let the first beam splitter send the photon into arm \(a\) with amplitude \(1/\sqrt2\) and arm \(b\) with amplitude \(i/\sqrt2\), and let arm \(b\) be longer by a phase \(\varphi\). With the beam splitter matrix from the [[linear-operators|linear operators]] page, the two routes to detector 0 have amplitudes \(\tfrac12\) and \(-\tfrac12 e^{i\varphi}\), and the two routes to detector 1 have \(\tfrac i2\) and \(\tfrac i2 e^{i\varphi}\). Including a trace overlap \(c = \braket{m_a}{m_b}\), taken real,

\[
P_0 = \tfrac12\big(1 - c\cos\varphi\big), \qquad P_1 = \tfrac12\big(1 + c\cos\varphi\big).
\]

- With no trace (\(c = 1\)) and balanced arms (\(\varphi = 0\)), \(P_0 = 0\): the silent detector.
- With \(\varphi = \pi/3\), \(\cos\varphi = 1/2\) and \(P_0 = 1/4\). Varying \(\varphi\) sweeps \(P_0\) between 0 and 1: a fringe.
- With a partial trace, \(c = 0.6\), the same phase gives \(P_0 = \tfrac12(1 - 0.3) = 0.35\), and the fringe swings only between 0.2 and 0.8. Its visibility, \((P_{\max} - P_{\min})/(P_{\max} + P_{\min})\), is \(0.6/1 = c\).
- With a full record, \(c = 0\), \(P_0 = P_1 = 1/2\) for every \(\varphi\), exactly as if the photon had taken one arm at random.

The [Ramsey, Decoherence, and Echo](/education/experiments/14-ramsey.html) chapter of Quantum Experiments runs the same argument for an atom whose two "arms" are two energy levels, the scheme behind atomic clocks.

## Superposition is relative to a basis

The state \(\ket+ = (\ket0 + \ket1)/\sqrt2\) is a superposition of \(\ket0\) and \(\ket1\), but it is the definite outcome of a test in the basis \(\ket+, \ket-\); and \(\ket0 = (\ket+ + \ket-)/\sqrt2\) is a superposition in that basis. Every pure state is a superposition with respect to some basis and definite with respect to another. Calling a state a superposition is a statement about which tests have uncertain outcomes, not a property of the state alone.

## How large can a superposition be?

Nothing in the principle limits size. Schrödinger (1935) pushed it to a cat whose life depends on a decaying atom, to argue that something was missing. Experiments have since shown interference of C\(_{60}\) fullerene molecules (Arndt et al. 1999) and of molecules heavier than 25,000 atomic mass units (Fein et al. 2019), and superpositions of opposite currents of a few microamperes in a superconducting loop (Friedman et al. 2000). What makes large superpositions hard to see is the trace overlap above: a large object leaves traces in its surroundings almost immediately, and \(c\) falls to zero. The [Schrödinger's Cat and the Measurement Problem](/education/experiments/20-schrodinger-cat.html) chapter follows the experiments.

## Where it leads

Superposition of states of two systems that cannot be written as a single product is [[bipartite-entanglement|entanglement]], and the photon together with its traces above is an example of it whenever the two traces differ. For [[identical-particles|identical particles]], the two ways of assigning particles to states are amplitudes that must be added, with a sign fixed by whether the particles are bosons or fermions. Quantum algorithms are arranged so that the interference term cancels the amplitudes of wrong answers and reinforces right ones.
