## Can a state be sent without sending the system?

Alice holds a qubit in a state \(\ket{\psi} = \alpha\ket{0} + \beta\ket{1}\) that she does not know, and she wants Bob, far away, to hold a qubit in that same state. She cannot simply measure it and tell him the amplitudes: a measurement returns one bit and destroys the rest, and the [[no-cloning-theorem|no-cloning theorem]] forbids making copies to measure many times. Sending the qubit itself may be impossible or too noisy. Teleportation replaces the quantum channel with two resources that are easier to have: a [[bell-states|Bell pair]] shared in advance, and two classical bits sent afterwards.

## The idea

Alice and Bob share \(\ket{\Phi^+} = (\ket{00} + \ket{11})/\sqrt{2}\), Alice holding the first qubit and Bob the second. With Alice's unknown qubit added, the three qubits are in \(\ket{\psi}\ket{\Phi^+}\). Nothing has been done yet, but rewriting Alice's two qubits in the Bell basis gives an exact identity, with Bob's qubit last:

\[
\ket{\psi}\ket{\Phi^+} = \tfrac{1}{2}\Big[\ket{\Phi^+}\ket{\psi} + \ket{\Phi^-}Z\ket{\psi} + \ket{\Psi^+}X\ket{\psi} + \ket{\Psi^-}XZ\ket{\psi}\Big]
\]

Read term by term, it says that whichever Bell state Alice's two qubits are found in, Bob's qubit already carries \(\ket{\psi}\), up to a Pauli operator that depends only on which Bell state it was. So Alice measures her two qubits in the Bell basis (a controlled-NOT and a Hadamard, then both qubits in the computational basis). Each of the four outcomes has probability \(1/4\), whatever \(\alpha\) and \(\beta\) are. She sends Bob the two bits naming the outcome, and he undoes the Pauli: nothing for \(\ket{\Phi^+}\), \(Z\) for \(\ket{\Phi^-}\), \(X\) for \(\ket{\Psi^+}\), and \(X\) followed by \(Z\) for \(\ket{\Psi^-}\).

Two limits follow from the same identity.

- **Nothing travels faster than light.** Until the bits arrive, Bob does not know which correction to apply. Averaged over the four outcomes, his qubit is in the maximally mixed state \(I/2\) for every \(\ket{\psi}\), so he can learn nothing about it, as the [[no-signalling-principle|no-signalling principle]] requires.
- **Nothing is copied.** After the measurement, Alice's qubits are in a Bell state that no longer depends on \(\alpha\) or \(\beta\). The state now exists only at Bob's end.

## A worked example

Let \(\ket{\psi} = \tfrac{\sqrt{3}}{2}\ket{0} + \tfrac{1}{2}\ket{1}\), and suppose Alice finds \(\ket{\Psi^-}\). By the identity, Bob's qubit is

\[
XZ\ket{\psi} = \tfrac{\sqrt{3}}{2}\ket{1} - \tfrac{1}{2}\ket{0}.
\]

He applies \(X\), giving \(\tfrac{\sqrt{3}}{2}\ket{0} - \tfrac{1}{2}\ket{1}\), then \(Z\), which flips the sign of the \(\ket{1}\) amplitude: \(\tfrac{\sqrt{3}}{2}\ket{0} + \tfrac{1}{2}\ket{1} = \ket{\psi}\). Neither of them ever learned the amplitudes \(\sqrt{3}/2\) and \(1/2\).

## Where it leads

Teleportation is the standard way to move quantum information without moving the system that carries it. Teleporting one half of a Bell pair is [[entanglement-swapping|entanglement swapping]], which entangles two parties that never interacted and is how [[quantum-repeaters|quantum repeaters]] stretch entanglement over long distances. Teleporting a state through a gate instead of a wire underlies [[measurement-based-computation|measurement-based computation]], and in error-corrected machines logical qubits are teleported with [[lattice-surgery|lattice surgery]].

The [Entanglement Protocols](/education/information/10-entanglement-protocols.html) chapter of the Quantum Information course works through the circuit step by step, and [Teleportation and Entanglement Swapping](/education/experiments/19-teleportation.html) in Quantum Experiments follows how it was first done with photons.
