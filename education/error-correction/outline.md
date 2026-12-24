# Quantum Error Correction

<!-- Drafted by scripts/course_outline.py from the chapter headings. A {place-id} on a section was matched
     by name; ids on a chapter heading are the places the crosswalk gave the chapter that no heading names yet.
     Check each, move chapter ids onto the sections that teach them, and remove ids from narrative steps. -->

## 1 Protecting an Unknown Quantum State {quantum-error-correction}
### 1.1 Why a spare copy does not solve it
#### 1.1.1 Encoding is different from cloning
### 1.2 Learning an error without reading a message
#### 1.2.1 Parity keeps the logical alternatives together
### 1.3 What has actually been protected
#### 1.3.1 A restricted error model and a stronger success test

## 2 Correctable Errors {knill-laflamme-conditions}
### 2.1 Where the environment gets information
#### 2.1.1 Inspect the entire environmental state
### 2.2 Constructing a recovery
#### 2.2.1 Separate error spaces, then reverse their isometries
### 2.3 From discrete errors to continuous noise
#### 2.3.1 Linearity protects an error span

## 3 Stabilizer Codes {stabilizer-codes}
### 3.1 Checks as a definition of a subspace
#### 3.1.1 Counting what commuting constraints leave free
### 3.2 Reading an error through its commutators
#### 3.2.1 Syndromes without state-vector simulation
### 3.3 A code that handles every single-qubit Pauli
#### 3.3.1 The five-qubit construction

## 4 CSS Codes and Classical Coding Theory {css-codes}
### 4.1 Classical parity checks
#### 4.1.1 A syndrome is a linear function of the error
### 4.2 Two kinds of parity
#### 4.2.1 The CSS compatibility condition
### 4.3 Constructing logical states
#### 4.3.1 Superpositions over classical cosets

## 5 Logical Operators and Code Distance {logical-qubits}
### 5.1 Invisible operations
#### 5.1.1 Stabilizers versus logical Paulis
### 5.2 Distance and correctable weight
#### 5.2.1 Why products of two errors appear
### 5.3 Finding a short logical operator
#### 5.3.1 Distance is a lower and upper bound problem

## 6 Syndrome Extraction and Decoding {syndrome-measurement}
### 6.1 Building a parity measurement
#### 6.1.1 An ancilla records only the joint eigenvalue
### 6.2 Decoding a syndrome {decoding}
#### 6.2.1 Choose a logical class, not a microscopic history
### 6.3 When the record is noisy
#### 6.3.1 Changes in time reveal more than one measurement

## 7 Surface Codes {surface-code, toric-code}
### 7.1 A lattice of compatible checks
#### 7.1.1 First remove the complication of boundaries
### 7.2 Errors as paths
#### 7.2.1 Endpoints reveal damage but not the whole history
### 7.3 Opening the surface
#### 7.3.1 Boundaries determine which paths become logical

## 8 Fault-Tolerant Operations {fault-tolerant-gates}
### 8.1 Following a fault through a gate
#### 8.1.1 Propagation depends on both Pauli type and direction
### 8.2 Transversal gates {transversal-gates}
#### 8.2.1 Contain spread without giving up logical action
### 8.3 Making syndrome extraction reliable
#### 8.3.1 A gadget needs a fault argument, not only a circuit

## 9 Universal Logical Computation {magic-state-distillation}
### 9.1 The protected gate set has limits
#### 9.1.1 Clifford operations and transversality
### 9.2 Injecting a gate from a state
#### 9.2.1 Calculate both outcomes before claiming success
### 9.3 Improving and budgeting resource states
#### 9.3.1 Distillation has assumptions and a yield

## 10 Thresholds and Resource Estimates {threshold-theorem, resource-estimation}
### 10.1 Why a threshold can exist
#### 10.1.1 Suppress faults faster than we add locations
### 10.2 Budgeting an entire computation
#### 10.2.1 Invert a scaling model with units attached
### 10.3 A reproducible resource study
#### 10.3.1 Report what the model establishes
