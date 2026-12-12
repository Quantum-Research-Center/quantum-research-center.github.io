## Where do the numbers meet the experiment?

Everything on the pages before this one is mathematics: vectors, inner products, operators, amplitudes. An experiment produces something else, a list of outcomes, a click in this detector, then that one. The Born rule is the single bridge between the two. It says which probabilities the vectors predict, and therefore what an experiment can test. Born (1926) proposed it while analysing collisions, writing at first that the wavefunction itself gives the probability and correcting it in a note added in proof: the probability is proportional to its square.

## The rule in its general forms

For a system in a pure state \(\ket\psi\) and a measurement whose outcomes correspond to an orthonormal basis \(\ket i\), outcome \(i\) occurs with probability

\[
p(i) = |\braket{i}{\psi}|^2 .
\]

When an outcome corresponds to a whole subspace, as for a degenerate eigenvalue, the amplitude is replaced by the projection onto that subspace: \(p(i) = \bra\psi P_i\ket\psi = \|P_i\ket\psi\|^2\). When the state is itself uncertain and described by a [[density-operator|density operator]] \(\rho\), \(p(i) = \tr(\rho P_i)\). And for the most general measurements, the [[povms|POVMs]], whose outcomes are positive operators \(E_i\) summing to the identity, \(p(i) = \tr(\rho E_i)\). Each form reduces to the one before it in the simpler case.

## What a probability here means

The rule predicts frequencies, not individual outcomes. Prepare many systems the same way, measure each once, and the fraction giving outcome \(i\) approaches \(p(i)\); a single run gives one outcome, and nothing in the state says which. Whether that randomness is fundamental or reflects something the state omits is a question the Born rule does not settle, though Bell tests rule out the simplest ways of making it reflect hidden local facts; [[quantum-randomness|quantum randomness]] takes it up. In practice the rule is checked like any statistical prediction: with \(N\) runs, an observed frequency should differ from \(p\) by about \(\sqrt{p(1-p)/N}\), or \(0.0043\) for \(p = 1/4\) and \(N = 10{,}000\).

## Why the square?

Could some other function of the amplitude give probabilities? Suppose the probability of outcome \(i\) were \(|c_i|^q\) for some power \(q\), where \(c_i = \braket{i}{\psi}\). The probabilities of a complete set of outcomes must add to one, in every basis and for every state. For the state \(\ket+ = (\ket0 + \ket1)/\sqrt2\) measured in the basis \(\ket0, \ket1\), the sum is \(2\cdot 2^{-q/2}\), which is one only for \(q = 2\). The deeper reason is that the physical changes of state, [[unitary-operators|unitary operators]], preserve the sum of squared moduli and nothing else of this kind; only the square makes probability conservation in one basis the same as in all.

Gleason (1957) proved a far stronger statement. Assign a probability to every projector, requiring only that the probabilities of orthogonal outcomes add up. In three or more dimensions, every such assignment has the form \(\tr(\rho P)\) for some density operator \(\rho\). The Born rule, and the density operator with it, follow from the structure of the measurements; [[gleasons-theorem|Gleason's theorem]] works this out, and Busch (2003) extended it to two dimensions by allowing POVMs. What Gleason's theorem does not explain is why outcomes happen at all. In the [[many-worlds-interpretation|many-worlds interpretation]], where every outcome occurs, deriving the rule from decision theory (Deutsch 1999; Wallace 2012) or from symmetry (Zurek 2005) remains debated.

## A worked example

The rule can also be tested for its form, not only for its numbers. Take a screen behind three slits, and at one point on it let \(a\), \(b\), \(c\) be the amplitudes contributed through each slit. With only slit A open, the probability is \(P_A = |a|^2\); with A and B open, \(P_{AB} = |a + b|^2\); and so on. Sorkin (1994) noticed that a square of a sum has only pairwise cross terms, so the alternating combination

\[
I_3 = P_{ABC} - P_{AB} - P_{AC} - P_{BC} + P_A + P_B + P_C
\]

must vanish for any amplitudes. Take \(a = b = 1\) and \(c = -1\), in units where these are the amplitudes at that point:

- one slit: \(P_A = P_B = P_C = 1\);
- two slits: \(P_{AB} = |2|^2 = 4\), \(P_{AC} = |0|^2 = 0\), \(P_{BC} = 0\);
- three slits: \(P_{ABC} = |1|^2 = 1\).

Then \(I_3 = 1 - 4 - 0 - 0 + 1 + 1 + 1 = 0\), while the two-slit interference \(P_{AB} - P_A - P_B = 2\) does not vanish. Interference stops at second order because probability is a square. Experiments with photons have found \(I_3\) consistent with zero, below about one percent of the two-slit interference (Sinha et al. 2010). A paper this site reviewed asks the converse question, whether quantum behaviour for every pair of paths forces \(I_3 = 0\), and builds models in which it does not.

## Where it leads

The rule turns each mathematical object into a prediction. Applied to the outcomes of an observable it gives [[projective-measurement|projective measurement]], and averaged over outcomes it gives expectation values, whose spreads obey the [[uncertainty-relations|uncertainty relations]]. Applied to mixtures it makes the [[density-operator|density operator]] the complete description of what can be predicted. Minimising the average energy it predicts is the [[variational-principle|variational principle]]. In Quantum Foundations, [The Qubit](/education/foundations/07-the-qubit.html) derives the rule for a qubit from the geometry of the Bloch ball.
