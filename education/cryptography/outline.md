# Quantum Cryptography

<!-- Drafted by scripts/course_outline.py from the chapter headings. A {place-id} on a section was matched
     by name; ids on a chapter heading are the places the crosswalk gave the chapter that no heading names yet.
     Check each, move chapter ids onto the sections that teach them, and remove ids from narrative steps. -->

## 1 What Does a Secret Key Promise? {quantum-cryptography}
### 1.1 Keys, messages, and adversaries
#### 1.1.1 Start with the one-time pad
#### 1.1.2 Derive perfect secrecy before invoking quantum mechanics
#### 1.1.3 A public channel can be private without being authentic
### 1.2 Quantum states and copying
#### 1.2.1 Use an inner-product test
#### 1.2.2 Build the density matrices Eve must distinguish
#### 1.2.3 Disturbance comes from correlations with a memory
### 1.3 Authentication and composability
#### 1.3.1 Define the ideal output
#### 1.3.2 Write the real and ideal key states
#### 1.3.3 Test secrecy with an explicit counterexample

## 2 BB84: Preparing and Measuring {bb84-protocol}
### 2.1 Preparation, measurement, and sifting
#### 2.1.1 Trace the protocol
#### 2.1.2 Specify the registers and the order of announcements
#### 2.1.3 Follow one block without confusing its denominators
### 2.2 Intercept and resend
#### 2.2.1 Condition on the sifted positions
#### 2.2.2 Compare three attacks on the same protocol
#### 2.2.3 Derive the measure-and-resend disturbance for a tilted basis
### 2.3 Sampling and aborting
#### 2.3.1 Treat uncertainty as part of the protocol
#### 2.3.2 Invert an exact sampling model
#### 2.3.3 Identify what the sample does and does not certify

## 3 Entanglement and Security Proofs {e91-protocol, device-independent-qkd}
### 3.1 A source shared by Alice and Bob
#### 3.1.1 Calculate Bell-pair correlations
#### 3.1.2 Derive remote preparation as an equality of experiments
#### 3.1.3 A pure shared pair leaves Eve uncorrelated
### 3.2 Bit errors and phase errors
#### 3.2.1 Look in complementary bases
#### 3.2.2 Use Bell labels as an error ledger
#### 3.2.3 Count the information needed to correct a typical error pattern
### 3.3 An asymptotic key fraction
#### 3.3.1 State what the formula assumes
#### 3.3.2 Recover the rate and locate its threshold
#### 3.3.3 Connect complementarity to an entropy proof

## 4 From Raw Bits to a Usable Key {quantum-key-distribution}
### 4.1 Reconciliation and verification
#### 4.1.1 Account for the transcript
#### 4.1.2 Correct a string using a syndrome
#### 4.1.3 Count rank, communication, and verification separately
### 4.2 Min-entropy and hashing
#### 4.2.1 Compress uncertainty into uniformity
#### 4.2.2 Distinguish min-entropy from average uncertainty
#### 4.2.3 Construct a hash and explain why its seed can be public
### 4.3 A finite-block ledger
#### 4.3.1 Keep each deduction visible
#### 4.3.2 Build the length formula from its inputs
#### 4.3.3 Make a failure budget without changing theorem conventions

## 5 Sources, Detectors, and Quantum Links {decoy-state-protocols, single-photon-sources, single-photon-detectors}
### 5.1 Weak pulses and photon number
#### 5.1.1 Distinguish a qubit from a laser pulse
#### 5.1.2 Derive the photon-number mixture
#### 5.1.3 Infer a single-photon yield from decoy intensities
### 5.2 Transmission and observed rates
#### 5.2.1 Keep loss separate from error
#### 5.2.2 Combine loss with background counts
#### 5.2.3 Use the correct rate for a weak-pulse source
### 5.3 Trust in measurement devices
#### 5.3.1 Compare security models
#### 5.3.2 Understand what an untrusted relay measures
#### 5.3.3 Calculate a Bell test before using the word independent

## 6 Beyond Key Distribution {quantum-randomness, quantum-digital-signatures, quantum-secret-sharing, blind-quantum-computing}
### 6.1 Encrypting a quantum message
#### 6.1.1 Average over Pauli keys
#### 6.1.2 Prove the Pauli average for an arbitrary qubit
#### 6.1.3 Show why encryption does not authenticate a quantum state
### 6.2 Commitment and its limitations
#### 6.2.1 Specify the cheating parties
#### 6.2.2 Construct a coherent cheating strategy
#### 6.2.3 Explain the mechanism behind the general obstruction
### 6.3 Protocol audit and final project
#### 6.3.1 Make a reviewable security argument
#### 6.3.2 Run a reproducible experiment and diagnose its limits
#### 6.3.3 Submit a protocol dossier with explicit acceptance criteria
