# Quantum Information Theory

<!-- Drafted by scripts/course_outline.py from the chapter headings. A {place-id} on a section was matched
     by name; ids on a chapter heading are the places the crosswalk gave the chapter that no heading names yet.
     Check each, move chapter ids onto the sections that teach them, and remove ids from narrative steps. -->

## 1 Distinguishability and Testing {trace-distance, quantum-state-discrimination}
### 1.1 From matrices to decisions
#### 1.1.1 The trace norm as a measurement advantage
#### 1.1.2 Writing down every possible decision
#### 1.1.3 Finding the best measurement
#### 1.1.4 Returning to the qubit
### 1.2 Fidelity and physical processing {fidelity}
#### 1.2.1 Why discarding cannot improve a test
#### 1.2.2 Overlap as a second comparison
#### 1.2.3 Connecting fidelity to distinguishability {fidelity}
### 1.3 Asymmetric tests
#### 1.3.1 Constraints instead of equal costs
#### 1.3.2 Spending a false-alarm budget
#### 1.3.3 From a solved example to a general method

## 2 Quantum Channels and Dilations {stinespring-dilation}
### 2.1 Complete positivity {completely-positive-maps}
#### 2.1.1 An entangled input is a stronger test
### 2.2 Kraus operators and environments {kraus-operators}
#### 2.2.1 Where the missing coherence goes
### 2.3 Comparing devices
#### 2.3.1 A reference can expose hidden errors

## 3 Entropy and Data Processing {von-neumann-entropy, quantum-relative-entropy}
### 3.1 Entropy and relative entropy
#### 3.1.1 Spectra, support, and the reference state
### 3.2 Correlations and conditioning
#### 3.2.1 Negative conditional entropy is consistent
### 3.3 Many-copy testing
#### 3.3.1 Relative entropy as an error exponent

## 4 Entanglement as a Resource {entanglement-distillation, entanglement-dilution, local-operations-and-classical-communication}
### 4.1 The allowed operations
#### 4.1.1 Local control with classical messages
### 4.2 Majorization {majorization}
#### 4.2.1 The direction of deterministic conversion
### 4.3 Many copies and mixed states
#### 4.3.1 What an entanglement rate promises

## 5 Quantum Compression {quantum-compression}
### 5.1 Typical sequences
#### 5.1.1 Probability concentrates, not individual outcomes
### 5.2 Coherent encoding
#### 5.2.1 Preserve the reference, not only the density matrix
### 5.3 The coding theorem and finite blocks
#### 5.3.1 A rate statement needs a source model

## 6 Classical Communication over Quantum Channels {quantum-channel-capacity}
### 6.1 An ensemble is a communication model
#### 6.1.1 The Holevo quantity
### 6.2 Coding over independent uses
#### 6.2.1 Why a capacity may need regularization
### 6.3 The erasure channel
#### 6.3.1 A noise model with a readable flag

## 7 Quantum Communication and Decoupling {state-merging}
### 7.1 Coherent information {coherent-information}
#### 7.1.1 Keep the reference in the calculation
### 7.2 Decoupling
#### 7.2.1 Recovery is possible when the environment forgets
### 7.3 Erasure and assistance
#### 7.3.1 The same channel has different operational capacities

## 8 Recovery and Quantum Error Correction {quantum-error-correction}
### 8.1 Exact correction
#### 8.1.1 The Knill–Laflamme condition
### 8.2 A limited but exact code
#### 8.2.1 Bit flips and phase flips are different
### 8.3 Recovering a family of states
#### 8.3.1 Petz recovery and approximate Markov structure

## 9 Quantum Resource Theories {resource-theories}
### 9.1 Choosing a resource theory
#### 9.1.1 Free states alone are not enough
### 9.2 Relative-entropy monotones
#### 9.2.1 A general proof and a qubit calculation
### 9.3 Conversion bounds and their limits
#### 9.3.1 Monotones constrain protocols

## 10 Research Practicum
### 10.1 Project A: certify a measurement
#### 10.1.1 A spectral benchmark before optimization
### 10.2 Project B: finite-block memory
#### 10.2.1 Compare a bound with an achieved construction
### 10.3 Project C: specify the noise
#### 10.3.1 An honest bridge to a research note
