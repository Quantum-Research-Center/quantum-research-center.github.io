# Quantum Programming

<!-- Drafted by scripts/course_outline.py from the chapter headings. A {place-id} on a section was matched
     by name; ids on a chapter heading are the places the crosswalk gave the chapter that no heading names yet.
     Check each, move chapter ids onto the sections that teach them, and remove ids from narrative steps. -->

## 1 Introduction {quantum-software-development-kits}
### 1.1 Core Elements of a Programming Language
### 1.2 Contrasting Classical and Quantum Programming {quantum-programming-languages}
### 1.3 Quantum Languages and SDKs {quantum-programming-languages}
### 1.4 A Complete Quantum Program (Hello World) {qiskit}
#### 1.4.1 1. Ideal circuit
#### 1.4.2 2. Hardware-specific transpilation {qubit-routing}
#### 1.4.3 3. Execute on a simulator or quantum processor
#### 1.4.4 4. Analyze the results
#### 1.4.5 Practical problems (NISQ: Noisy Intermediate-Scale Quantum)
### 1.5 A Physical Intuition: Quantum Dice
#### 1.5.1 A Quantum Die
#### 1.5.2 Two Independent Quantum Dice
#### 1.5.3 Connected (Entangled) Dice {entanglement}
### 1.6 The Four Postulates of Quantum Mechanics {quantum-mechanics}
### 1.7 History, Applications, and Course Roadmap

## 2 Statevectors {entanglement-measures}
### 2.1 Qubit
#### 2.1.1 Exercise
### 2.2 Measurement {measurement}
### 2.3 Creating state vectors in qiskit {state-vectors}
#### 2.3.1 Exercise:
### 2.4 States with angles
### 2.5 Normalizing states
### 2.6 Special states
### 2.7 Density operator of a qubit {density-operator}
#### 2.7.1 Exercise
### 2.8 Density operator from statevector {density-operator}
### 2.9 Pauli matrices
#### 2.9.1 Exercise
### 2.10 Bloch sphere {bloch-sphere}
### 2.11 Measurement {measurement}
### 2.12 Two qubits
#### 2.12.1 Random quantum state
#### 2.12.2 Ordering in qiskit
#### 2.12.3 Measurement {measurement}
#### 2.12.4 Entanglement {entanglement}
### 2.13 Density operators {density-operator}
#### 2.13.1 Inner product {inner-product}
#### 2.13.2 Outer product {outer-product}
#### 2.13.3 Partial trace
#### 2.13.4 Visualizing two qubit states
#### 2.13.5 Qsphere
#### 2.13.6 Other Visualization methods
#### 2.13.7 Multi-qubit systems
#### 2.13.8 Entanglement as a resource {entanglement}

## 3 Gates {linear-operators, pauli-gates, hadamard-gate, controlled-unitaries, universal-gate-sets}
### 3.1 Linear transformations
#### 3.1.1 Writing an operator in outer product notation
#### 3.1.2 Adjoint of an operator \(T^\dagger\)
#### 3.1.3 \(TT^\dagger \neq T^\dagger T\)
### 3.2 State evolution
#### 3.2.1 Single qubit Unitary operators {unitary-operators}
#### 3.2.2 Unitary gate decompositions
### 3.3 Multiple qubit gates
#### 3.3.1 CNOT gate {controlled-not-gate}
#### 3.3.2 Controlled Gate
#### 3.3.3 SWAP gate {swap-gate}
### 3.4 Universality {renormalization}
### 3.5 Mapping input to states
### 3.6 Utilizing superposition

## 4 Circuits {bell-states, ghz-states, gate-decomposition}
### 4.1 Quantum Circuits {quantum-circuits}
#### 4.1.1 Creating Quantum circuits in qiskit {quantum-circuits}
### 4.2 Hadamard gate {hadamard-gate}
#### 4.2.1 Exercise
#### 4.2.2 Creating entangled states
#### 4.2.3 Exercise
#### 4.2.4 Creating a swap operation using CNOT gates
#### 4.2.5 Exercise
#### 4.2.6 Constructing single qubit controlled gates
#### 4.2.7 Toffoli gate {toffoli-gate}
#### 4.2.8 Using Toffoli gate for multi-controlled gates {toffoli-gate}

## 5 No-Cloning
### 5.1 Qubit copying gate
### 5.2 No-cloning theorem {no-cloning-theorem}
#### 5.2.1 How close can we come to cloning?
#### 5.2.2 Implication

## 6 Quantum Teleportation {dynamic-circuits}
### 6.1 Quantum teleportation {quantum-teleportation}

## 7 Deutsch's Algorithm
### 7.1 Boolean function \(f:\{0,1\}\to\{0,1\}\)
### 7.2 Deutsch Problem
#### 7.2.1 Classical solution
### 7.3 Oracles for functions
#### 7.3.1 Quantum Parallelism
### 7.4 Deutsch's algorithm {deutschjozsa-algorithm}

## 8 The Deutsch–Jozsa Algorithm {deutsch-jozsa-separation}
### 8.1 Deutsch-Jozsa algorithm {deutschjozsa-algorithm}
#### 8.1.1 Task:
#### 8.1.2 Classical algorithms:
#### 8.1.3 Quantum algorithm:
#### 8.1.4 Quantum strategy
#### 8.1.5 Constructing the Oracle \(U_f\) for constant function
#### 8.1.6 Constructing the Oracle \(U_f\) for balanced function
#### 8.1.7 Deutsch Oracle
#### 8.1.8 Circuit

## 9 Grover's Search {grovers-algorithm}
### 9.1 Grover's Search algorithm
#### 9.1.1 Oracle
#### 9.1.2 Reflection
#### 9.1.3 Initial State
#### 9.1.4 Operations in new 2-dimensional basis
#### 9.1.5 Grover's operator
### 9.2 Grover search in qiskit
### 9.3 Amplitude Amplification {amplitude-amplification}
#### 9.3.1 State preparation {state-preparation}

## 10 Quantum Fourier Transform
### 10.1 Quantum Fourier Transform {quantum-fourier-transform}
#### 10.1.1 Fast Fourier trick
#### 10.1.2 Phase gates
#### 10.1.3 Swap gate {swap-gate}

## 11 Phase Estimation
### 11.1 Phase Estimation {phase-estimation}
### 11.2 Pseudocode
#### 11.2.1 Qiskit implimentation
### 11.3 Controlled \(U^j\) gates

## 12 Order Finding
### 12.1 Order-finding algorithm
#### 12.1.1 Oracle
### 12.2 Algorithm {shors-algorithm}
### 12.3 Continued fractions
### 12.4 Factoring

## 13 Hidden Subgroup Problem
### 13.1 Hidden subgroup problem {hidden-subgroup-problem}
#### 13.1.1 Deutsch Problem
#### 13.1.2 Deutsch-Jozsa Problem
#### 13.1.3 Simon's algorithm {simons-algorithm}
#### 13.1.4 Period-finding {shors-algorithm}
#### 13.1.5 Order-finding {shors-algorithm}

## 14 Transpilation {qubit-routing, circuit-optimization, circuit-synthesis}
### 14.1 Backends (Fake providers)
### 14.2 Backend
### 14.3 Transpilation {gate-decomposition}
#### 14.3.1 Default transpilation
#### 14.3.2 Transpiler stages
### 14.4 Pass Managers
### 14.5 Passes
#### 14.5.1 1. Layout Selection (Placement)
#### 14.5.2 2. Routing
#### 14.5.3 3. Basis Change
#### 14.5.4 4. Optimizations
#### 14.5.5 5. Scheduling & Noise Mitigation
#### 14.5.6 6. Circuit Analysis
### 14.6 generate_preset_pass_manager
#### 14.6.1 Parameters
### 14.7 Custom Pass Managers
### 14.8 Low level details
#### 14.8.1 Target
#### 14.8.2 CouplingMap
### 14.9 Custom passes
### 14.10 Initialization stage
### 14.11 Layout stage
#### 14.11.1 Built-in pluggins for layout
### 14.12 Routing stage
### 14.13 Translation stage
#### 14.13.1 Built-in pluggins for translation
### 14.14 Optimization stage
### 14.15 Scheduling stage
#### 14.15.1 Built-in pluggins for scheduling
### 14.16 Manual Layout

## 15 Primitives {qiskit, variational-quantum-circuits}
### 15.1 Primitive
### 15.2 Core Primitives
#### 15.2.1 Sampler (For bitstrings and distributions)
#### 15.2.2 Estimator (For physical properties/observables)
#### 15.2.3 Implementation Tiers
#### 15.2.4 Local sampler
### 15.3 Local estimator

## 16 Qiskit Aer {decoherence, noise-models-for-error-correction}
### 16.1 Qiskit Aer
#### 16.1.1 Core functionalities
#### 16.1.2 Simulating a Quantum Circuit
#### 16.1.3 Simulation methods
#### 16.1.4 Saving Simulator state
#### 16.1.5 Setting the simulator to a custom state
### 16.2 Backend
#### 16.2.1 Backend simulation
### 16.3 Building noise models
#### 16.3.1 Qiskit Aer Noise module
#### 16.3.2 Quantum errors
#### 16.3.3 Add errors to a noise model

## 17 IBM Runtime {superconducting-qubits, quantum-error-mitigation}
### 17.1 IBM Runtime Service
#### 17.1.1 Credentials
#### 17.1.2 Service
#### 17.1.3 Ideal circuit
#### 17.1.4 Configuration
#### 17.1.5 Live properties (update every 24 hours)

## 18 End-Term Projects {variational-quantum-eigensolver, quantum-approximate-optimization-algorithm}
### 18.1 Problem 1: Simulating Synthetic "Fractional" Matter
#### 18.1.1 1. Context: The Rules of the Universe
#### 18.1.2 2. The Objective
#### 18.1.3 3. Your Tasks
#### 18.1.4 4. Technical Constraints
#### 18.1.5 5. Deliverables
### 18.2 Problem 2: Forensic Fingerprinting of Quantum Hardware
#### 18.2.1 1. Context: The Digital Fingerprint
#### 18.2.2 2. The Objective
#### 18.2.3 3. Your Tasks
#### 18.2.4 4. Technical Constraints
#### 18.2.5 5. Deliverables
### 18.3 Problem 3: Flexible Representation of Quantum Images (FRQI)
#### 18.3.1 1. Context: Pixels vs. Amplitudes
#### 18.3.2 2. The Objective
#### 18.3.3 3. Your Tasks
#### 18.3.4 4. Technical Constraints
#### 18.3.5 5. Deliverables
### 18.4 Problem 4: Portfolio Optimization with Real Market Data
#### 18.4.1 1. Context: The Risk-Reward Balance
#### 18.4.2 2. The Objective
#### 18.4.3 3. Your Tasks
#### 18.4.4 4. Technical Constraints
#### 18.4.5 5. Deliverables
### 18.5 Problem 5: Quantum Nim (The State-Eater Game)
#### 18.5.1 1. Context: The Game of Nim
#### 18.5.2 2. The Objective
#### 18.5.3 3. Your Tasks
#### 18.5.4 4. Technical Constraints
#### 18.5.5 5. Deliverables
### 18.6 Problem 6: Shor's factoring
