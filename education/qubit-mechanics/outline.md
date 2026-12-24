# Qubit Mechanics

<!-- Drafted by scripts/course_outline.py from the chapter headings. A {place-id} was matched by name;
     check each, add ids to headings that teach a topic, and remove ids from narrative steps. -->

## 1 Complex Numbers and Vectors
### 1.1 Complex numbers {complex-numbers}
#### 1.1.1 Numbers with a direction
#### 1.1.2 Polar form and multiplication
#### 1.1.3 Phase factors
### 1.2 Vector spaces {vector-spaces}
#### 1.2.1 Column vectors
#### 1.2.2 The rules of a vector space
#### 1.2.3 Linear combinations and span
### 1.3 Bases and dimension {basis-and-dimension}
#### 1.3.1 Linear independence
#### 1.3.2 Bases and coordinates
#### 1.3.3 Dimension

## 2 Inner Products and Dirac Notation
### 2.1 The inner product {inner-product}
#### 2.1.1 Length in a complex space
#### 2.1.2 The axioms of an inner product
#### 2.1.3 The Cauchy–Schwarz inequality {cauchy-schwarz-inequality}
### 2.2 Orthonormal bases {orthonormal-bases}
#### 2.2.1 Orthogonality
#### 2.2.2 Coordinates from inner products
#### 2.2.3 The Gram–Schmidt procedure {gram-schmidt-process}
### 2.3 Dirac notation {dirac-notation}
#### 2.3.1 Kets and bras
#### 2.3.2 Brackets and outer products {outer-product}
#### 2.3.3 Projection onto a vector

## 3 Linear Operators and Matrices
### 3.1 Linear maps {linear-operators}
#### 3.1.1 Maps that preserve combinations
#### 3.1.2 The matrix of an operator {matrix-representation}
#### 3.1.3 Composition is multiplication
### 3.2 The algebra of operators
#### 3.2.1 Outer products and the identity {outer-product}
#### 3.2.2 Kernel, range and invertibility {kernel-and-range}
#### 3.2.3 Commutators {commutators}
### 3.3 Adjoints, change of basis and trace
#### 3.3.1 The adjoint {adjoint-operator}
#### 3.3.2 Change of basis {change-of-basis}
#### 3.3.3 Trace and determinant {trace, determinant}

## 4 Eigenvalues and the Spectral Theorem
### 4.1 Eigenvalues and eigenvectors {eigenvalues-and-eigenvectors}
#### 4.1.1 Directions an operator keeps
#### 4.1.2 The characteristic polynomial
#### 4.1.3 The Pauli matrices
### 4.2 Hermitian, unitary and projection operators
#### 4.2.1 Hermitian operators {hermitian-operators}
#### 4.2.2 Unitary operators {unitary-operators}
#### 4.2.3 Orthogonal projectors {projectors}
### 4.3 The spectral decomposition
#### 4.3.1 The spectral theorem {spectral-theorem}
#### 4.3.2 Functions of an operator
#### 4.3.3 Commuting operators

## 5 Qubit States
### 5.1 States as unit vectors
#### 5.1.1 The state postulate
#### 5.1.2 Superposition {superposition}
#### 5.1.3 Global and relative phase
### 5.2 The Bloch sphere {bloch-sphere}
#### 5.2.1 Two angles describe a qubit
#### 5.2.2 Points on a sphere
#### 5.2.3 Orthogonal states are antipodal
### 5.3 Pauli operators and the three bases
#### 5.3.1 The Pauli algebra
#### 5.3.2 The three Pauli bases
#### 5.3.3 The Bloch vector from the Pauli operators

## 6 Measurement
### 6.1 The Born rule {born-rule}
#### 6.1.1 Probabilities from amplitudes
#### 6.1.2 Measuring in any orthonormal basis
#### 6.1.3 The state after a measurement
### 6.2 Observables {observables}
#### 6.2.1 Observables are Hermitian operators {observables}
#### 6.2.2 Expectation value and variance
#### 6.2.3 Spin along an axis
### 6.3 Incompatible measurements
#### 6.3.1 Commuting and non-commuting observables {observables}
#### 6.3.2 The uncertainty relation
#### 6.3.3 Distinguishing states

## 7 Dynamics
### 7.1 Unitary evolution {time-evolution}
#### 7.1.1 Evolution preserves probabilities
#### 7.1.2 Gates as unitary operators
#### 7.1.3 Rotations of the Bloch sphere
### 7.2 The Schrödinger equation {schrodinger-equation}
#### 7.2.1 Hamiltonians {hamiltonian}
#### 7.2.2 Solving with the spectral theorem
#### 7.2.3 Stationary states and relative phases
### 7.3 Precession and Rabi oscillations
#### 7.3.1 Precession about a field
#### 7.3.2 Rabi’s formula
#### 7.3.3 The Heisenberg picture {heisenberg-picture}

## 8 Composite Systems
### 8.1 Tensor products {tensor-product}
#### 8.1.1 Two systems, one state space
#### 8.1.2 Kronecker products
#### 8.1.3 Operators on each part
### 8.2 Entanglement {entanglement}
#### 8.2.1 Product states {schmidt-rank-and-separability}
#### 8.2.2 The matrix of amplitudes
#### 8.2.3 The Bell states {bell-states}
### 8.3 The Schmidt decomposition
#### 8.3.1 Singular values
#### 8.3.2 The Schmidt decomposition
#### 8.3.3 Measuring one part of an entangled pair

## 9 Density Operators
### 9.1 Ensembles and density operators {density-operator}
#### 9.1.1 Uncertainty about the preparation
#### 9.1.2 Density operators {density-operator}
#### 9.1.3 Different ensembles, one operator
### 9.2 The Bloch ball {bloch-ball-convexity}
#### 9.2.1 Qubit density matrices
#### 9.2.2 Purity {purity}
#### 9.2.3 Eigenvalues as probabilities
### 9.3 States of subsystems
#### 9.3.1 The partial trace
#### 9.3.2 Reduced states of entangled states
#### 9.3.3 Purification {purification}

## 10 Quantum Operations and Generalised Measurements
### 10.1 Generalised measurements
#### 10.1.1 Measurements with more outcomes than dimensions
#### 10.1.2 Naimark’s dilation {naimark-dilation-theorem}
#### 10.1.3 Unambiguous discrimination
### 10.2 Quantum channels {quantum-channels}
#### 10.2.1 What an operation must satisfy
#### 10.2.2 The Kraus representation
#### 10.2.3 Channels from interactions
### 10.3 Noise on a qubit
#### 10.3.1 Dephasing {dephasing}
#### 10.3.2 Depolarising and amplitude damping
#### 10.3.3 Where the other courses begin
