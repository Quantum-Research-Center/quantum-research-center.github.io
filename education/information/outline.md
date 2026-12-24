# Quantum Information

<!-- Drafted by scripts/course_outline.py from the chapter headings. A {place-id} on a section was matched
     by name; ids on a chapter heading are the places the crosswalk gave the chapter that no heading names yet.
     Check each, move chapter ids onto the sections that teach them, and remove ids from narrative steps. -->

## 1 Information and Distinguishability
### 1.1 Messages and Encodings
#### 1.1.1 Physical carriers and distinguishable alternatives§
#### 1.1.2 States and knowledge about states§
### 1.2 Uncertainty
#### 1.2.1 Possible messages and prior knowledge§
#### 1.2.2 Observations and inference§
### 1.3 Information Tasks
#### 1.3.1 Learning, preserving, and transmitting§
#### 1.3.2 Resources and criteria for success§

## 2 Classical Information {information-measures}
### 2.1 Probability and Correlation
#### 2.1.1 Joint and conditional probabilities§
#### 2.1.2 Independent and correlated messages§
### 2.2 Entropy and Compression
#### 2.2.1 Information content and average length§
#### 2.2.2 Repeated sources and compression limits§
### 2.3 Noisy Communication
#### 2.3.1 Channels and decoding§
#### 2.3.2 Reliable transmission and rate§

## 3 Quantum States {quantum-states}
### 3.1 Amplitudes {probability-amplitudes}
#### 3.1.1 Interference and the probability rule§
#### 3.1.2 Complex numbers and relative phase§
### 3.2 State Representations
#### 3.2.1 Vectors, kets, and inner products§
#### 3.2.2 Normalization and distinguishability§
### 3.3 Evolution and Readout
#### 3.3.1 Unitary transitions§
#### 3.3.2 Projective measurements and conditional states§

## 4 Composite Systems
### 4.1 Joint States
#### 4.1.1 Product configurations and amplitudes§
#### 4.1.2 Tensor products and local operations§ {tensor-product}
### 4.2 Entanglement {entanglement}
#### 4.2.1 Bell-state construction§
#### 4.2.2 Failure of product descriptions§
### 4.3 Joint Measurement
#### 4.3.1 Marginal and conditional probabilities§
#### 4.3.2 Correlations and classical comparison§

## 5 Mixed States {mixed-states}
### 5.1 Uncertain Preparations
#### 5.1.1 Pure states and ensembles§
#### 5.1.2 Constructing density operators§ {density-operator}
### 5.2 Subsystems
#### 5.2.1 Reduced states and partial traces§
#### 5.2.2 Entanglement and local uncertainty§
### 5.3 Equivalent Descriptions
#### 5.3.1 Different ensembles for the same state§
#### 5.3.2 Purification and inaccessible records§

## 6 Quantum Operations {completely-positive-maps}
### 6.1 Physical Constructions
#### 6.1.1 Ancillas, interaction, and discarding§
#### 6.1.2 Reversible and irreversible descriptions§
### 6.2 Quantum Channels {quantum-channels}
#### 6.2.1 Operator-sum representations§
#### 6.2.2 Trace preservation and complete positivity§
### 6.3 Noise and Composition
#### 6.3.1 Simple qubit channels§
#### 6.3.2 Channel composition and accessible information§

## 7 Quantum Measurement
### 7.1 Measurement Procedures
#### 7.1.1 Coupling to an auxiliary system§
#### 7.1.2 Outcomes and conditional operations§
### 7.2 General Measurements
#### 7.2.1 Measurement effects and probabilities§
#### 7.2.2 POVMs and physical implementations§ {povms}
### 7.3 Information and Disturbance
#### 7.3.1 Outcome statistics versus state updates§
#### 7.3.2 Sequential measurement and retained records§

## 8 State Discrimination {quantum-state-discrimination}
### 8.1 Discrimination Tasks
#### 8.1.1 Priors, decisions, and error§
#### 8.1.2 Orthogonal and nonorthogonal alternatives§
### 8.2 Optimal Strategies
#### 8.2.1 Minimum-error discrimination§ {minimum-error-discrimination}
#### 8.2.2 Unambiguous discrimination and inconclusive results§
### 8.3 Accessible Information
#### 8.3.1 Measurements on encoded messages§
#### 8.3.2 Bounds on classical information extraction§

## 9 Information Constraints
### 9.1 Copying Restrictions
#### 9.1.1 No-cloning§ {no-cloning-theorem}
#### 9.1.2 No-broadcasting and mixed states§
### 9.2 Locality Constraints
#### 9.2.1 Local operations and remote statistics§
#### 9.2.2 No-signalling and conditional predictions§
### 9.3 Scope of Impossibility
#### 9.3.1 Restricted input sets§
#### 9.3.2 Approximate and probabilistic alternatives§

## 10 Entanglement Protocols
### 10.1 Teleportation {quantum-teleportation}
#### 10.1.1 Joint measurements and outcome branches§
#### 10.1.2 Conditional corrections and resource consumption§
### 10.2 Dense Coding {superdense-coding}
#### 10.2.1 Encoding classical messages in a shared pair§
#### 10.2.2 Joint decoding and transmitted systems§
### 10.3 Entanglement Swapping {entanglement-swapping}
#### 10.3.1 Connecting separated pairs§
#### 10.3.2 Classical records and protocol accounting§

## 11 Quantum Entropy
### 11.1 State Entropy
#### 11.1.1 Eigenvalues as probabilities§
#### 11.1.2 Von Neumann entropy and pure states§ {von-neumann-entropy}
### 11.2 Correlation Measures
#### 11.2.1 Mutual information§
#### 11.2.2 Conditional entropy and negative values§
### 11.3 Information Inequalities
#### 11.3.1 Relative entropy and distinguishability§
#### 11.3.2 Data processing and operational meaning§

## 12 Quantum Compression
### 12.1 Quantum Sources
#### 12.1.1 Source ensembles and average states§
#### 12.1.2 Faithful recovery and fidelity§
### 12.2 Typical Subspaces
#### 12.2.1 Repeated sources and typicality§
#### 12.2.2 Encoding and decoding§
### 12.3 Compression Limits
#### 12.3.1 Schumacher compression§ {quantum-compression}
#### 12.3.2 Rates, errors, and assumptions§

## 13 Entanglement Transformations {entanglement-distillation}
### 13.1 Allowed Operations
#### 13.1.1 Local operations and classical communication§ {local-operations-and-classical-communication}
#### 13.1.2 Schmidt coefficients and conversion criteria§
### 13.2 Pure-State Resources
#### 13.2.1 Concentration§
#### 13.2.2 Dilution and asymptotic rates§
### 13.3 Mixed-State Resources
#### 13.3.1 Distillation and formation§
#### 13.3.2 Irreversibility and limitations§

## 14 Quantum Error Correction {stabilizer-codes}
### 14.1 Encoding
#### 14.1.1 Redundancy without cloning§
#### 14.1.2 Errors on joint states§
### 14.2 Detection and Recovery
#### 14.2.1 Syndromes without logical readout§
#### 14.2.2 Conditional recovery§
### 14.3 Correction Conditions
#### 14.3.1 Correctable error sets§
#### 14.3.2 Code capabilities and limitations§

## 15 Quantum Communication {quantum-channel-capacity}
### 15.1 Communication Tasks
#### 15.1.1 Classical and quantum messages§
#### 15.1.2 Assistance and resource models§
### 15.2 Coding and Rates
#### 15.2.1 Achievability and converse statements§
#### 15.2.2 Classical and entanglement-assisted capacities§
### 15.3 Quantum Transmission
#### 15.3.1 Coherent information and quantum capacity§
#### 15.3.2 Regularization and finite-resource limitations§

## 16 Quantum Cryptography
### 16.1 Key Distribution {quantum-key-distribution}
#### 16.1.1 Preparation and basis choices§
#### 16.1.2 Entanglement-based descriptions§
### 16.2 From Data to a Key
#### 16.2.1 Parameter estimation and error correction§
#### 16.2.2 Privacy amplification§
### 16.3 Security Assumptions
#### 16.3.1 Eavesdropping models and authentication§
#### 16.3.2 Finite data and composable security goals§
