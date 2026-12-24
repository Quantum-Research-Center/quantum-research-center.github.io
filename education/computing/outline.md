# Quantum Computing

<!-- Drafted by scripts/course_outline.py from the chapter headings. A {place-id} on a section was matched
     by name; ids on a chapter heading are the places the crosswalk gave the chapter that no heading names yet.
     Check each, move chapter ids onto the sections that teach them, and remove ids from narrative steps. -->

## 1 Logic and Computability
### 1.1 Formal Reasoning and Decision Problems
#### 1.1.1 Axioms, inference rules, and proofs§
#### 1.1.2 Hilbert’s program and consistency§
#### 1.1.3 Proof checking, proof search, and decision§
### 1.2 Models of Computation
#### 1.2.1 Algorithms and termination§
#### 1.2.2 Configurations and transitions§
#### 1.2.3 Turing machines and universal computation§
### 1.3 Computability and Its Limits
#### 1.3.1 The Church–Turing thesis§
#### 1.3.2 The halting problem§
#### 1.3.3 Undecidability and incompleteness§
### 1.4 From Computability to Reversibility
#### 1.4.1 Deterministic and reversible transitions§
#### 1.4.2 Information loss in computation§

## 2 Boolean and Reversible Computation
### 2.1 Boolean Functions
#### 2.1.1 Binary encodings§
#### 2.1.2 Boolean functions and truth tables§
#### 2.1.3 Polynomial representation over the binary field§
### 2.2 Boolean Circuits
#### 2.2.1 Polynomial evaluation by circuits§
#### 2.2.2 NAND universality§
#### 2.2.3 Irreversible Boolean operations§
### 2.3 Information Erasure
#### 2.3.1 Landauer’s principle§ {landauer-principle}
#### 2.3.2 Logical reversibility and dissipation§
#### 2.3.3 Reversible function embeddings§
### 2.4 Reversible Gates
#### 2.4.1 Controlled reversible operations§
#### 2.4.2 CNOT, Toffoli, and Fredkin gates§
#### 2.4.3 Workspace and uncomputation§

## 3 Probability Amplitudes and Interference
### 3.1 States and Transitions
#### 3.1.1 States§
#### 3.1.2 Transitions§
#### 3.1.3 Deterministic transitions§
#### 3.1.4 Nondeterministic transitions§
#### 3.1.5 Probabilistic transitions§
### 3.2 Sum and Product Rules
#### 3.2.1 The product rule along a path§
#### 3.2.2 The sum rule across paths§
#### 3.2.3 States and steps§
### 3.3 Signed Weights
#### 3.3.1 Negative weights§
#### 3.3.2 Cancellation across paths§
#### 3.3.3 The Hadamard step§
### 3.4 Complex Amplitudes and Interference
#### 3.4.1 Complex weights§
#### 3.4.2 Conservation of probability§
#### 3.4.3 Interference and phase§
#### 3.4.4 Path information§

## 4 Quantum States and Measurement
### 4.1 Vectors and Matrices
#### 4.1.1 State vectors and ket notation§
#### 4.1.2 Inner products and transition amplitudes§
#### 4.1.3 Geometric view§
#### 4.1.4 Transition matrices§
#### 4.1.5 Reversibility of transitions§
### 4.2 Postulates
#### 4.2.1 State and evolution postulates§
#### 4.2.2 The measurement postulate§
#### 4.2.3 The composite-state postulate§

## 5 Quantum Model of Computation
### 5.1 Quantum Model of Computation
#### 5.1.1 Input, evolution, and output§
#### 5.1.2 Composition and interference§
#### 5.1.3 Readout and computational cost§
### 5.2 Single-Qubit Computation
#### 5.2.1 A single-qubit circuit§
#### 5.2.2 A complete one-qubit computation§
#### 5.2.3 Phase and output probabilities§
### 5.3 Pauli Operators
#### 5.3.1 The Pauli operators§
#### 5.3.2 Describing every operator§

## 6 Multi-Qubit Computation
### 6.1 Registers and Operations
#### 6.1.1 Registers and product bases§
#### 6.1.2 Product states§
#### 6.1.3 Counting amplitudes§
#### 6.1.4 Local and controlled gates§
### 6.2 Entangled States
#### 6.2.1 Bell-state preparation§
#### 6.2.2 Nonfactorization of amplitudes§
#### 6.2.3 Joint, marginal, and conditional probabilities§
### 6.3 Quantum Information Constraints
#### 6.3.1 Basis-state copying§
#### 6.3.2 The no-cloning theorem§
#### 6.3.3 Local states and no-signalling§
### 6.4 Quantum Teleportation {quantum-teleportation}
#### 6.4.1 Entanglement resources§
#### 6.4.2 Measurement and conditional corrections§
#### 6.4.3 State transfer and classical communication§
### 6.5 Quantum Parallelism
#### 6.5.1 Evaluation on every input§
#### 6.5.2 What a measurement reveals§

## 7 Quantum Queries and Phase Kickback
### 7.1 Phase Kickback {controlled-unitaries}
#### 7.1.1 Reversible quantum oracles§
#### 7.1.2 Bit-flip eigenstates and phase kickback§
#### 7.1.3 Phase oracles in superposition§
#### 7.1.4 Coherent uncomputation§
### 7.2 Global Properties
#### 7.2.1 Collective features of a function§
#### 7.2.2 Classical query complexity§
#### 7.2.3 Why bit storage blocks interference§
### 7.3 Deutsch’s Algorithm {deutschjozsa-algorithm}
#### 7.3.1 State preparation and phase-oracle query§
#### 7.3.2 Interference and single-shot readout§
#### 7.3.3 Query separation and Deutsch–Jozsa§
#### 7.3.4 Constructing Boolean oracles§

## 8 Quantum Circuits and Universality
### 8.1 Circuit Identities
#### 8.1.1 Rewriting circuits§
#### 8.1.2 Reflections§
#### 8.1.3 Building reflection circuits by conjugation§
### 8.2 Controlled Gates
#### 8.2.1 What is a controlled gate?§
#### 8.2.2 Controlled one-qubit gates from first principles§
#### 8.2.3 Two controls from one§
### 8.3 Universal Gate Sets {universal-gate-sets}
#### 8.3.1 Two-level unitaries§
#### 8.3.2 Universality of CNOT and one-qubit gates§
#### 8.3.3 The cost of a generic unitary§
#### 8.3.4 Finite gate sets and approximation§
### 8.4 Physical Constraints
#### 8.4.1 Connectivity and SWAP§
#### 8.4.2 Correcting bit flips§
### 8.5 Extra Reading
#### 8.5.1 Direct decomposition into multi-controlled gates§

## 9 Quantum Search and Amplitude Amplification
### 9.1 The Search Problem
#### 9.1.1 Unstructured search§ {grovers-algorithm}
#### 9.1.2 The oracle and the reflection§
### 9.2 Grover's Algorithm {grovers-algorithm}
#### 9.2.1 Two reflections in a plane§
#### 9.2.2 The Grover iteration§
#### 9.2.3 When to stop§
### 9.3 Amplitude Amplification {amplitude-amplification}
#### 9.3.1 Amplifying any preparation§
#### 9.3.2 Where amplification is used§

## 10 Computational Complexity and Quantum Advantage
### 10.1 Resource Bounds
#### 10.1.1 Input size and success criteria§
#### 10.1.2 Asymptotic notation§
#### 10.1.3 Query, gate, and space complexity§
### 10.2 Complexity Classes
#### 10.2.1 P, NP, and reductions§
#### 10.2.2 BPP and BQP§
#### 10.2.3 Factoring and search§
### 10.3 Query Lower Bounds
#### 10.3.1 Upper and lower bounds§
#### 10.3.2 Unstructured search optimality§
#### 10.3.3 Acceptance polynomials and approximate degree (optional)§
### 10.4 Quantum Advantage {quantum-advantage}
#### 10.4.1 What the query model proves§
#### 10.4.2 From queries to real problems§
#### 10.4.3 When a speedup pays off§
