# Quantum Hardware

<!-- Drafted by scripts/course_outline.py from the chapter headings. A {place-id} on a section was matched
     by name; ids on a chapter heading are the places the crosswalk gave the chapter that no heading names yet.
     Check each, move chapter ids onto the sections that teach them, and remove ids from narrative steps. -->

## 1 Physical Quantum Computation {hardware-platforms}
### 1.1 Physical Requirements
#### 1.1.1 Encoding and initialization
#### 1.1.2 Control and measurement
### 1.2 Computational Resources
#### 1.2.1 Physical and logical qubits
#### 1.2.2 Time, connectivity, and error
### 1.3 Implementation Models
#### 1.3.1 Gate and analog evolution
#### 1.3.2 A device-level specification

## 2 Physical Qubits {qubits}
### 2.1 Energy Levels
#### 2.1.1 Stationary states and frequencies
#### 2.1.2 The two-level approximation
### 2.2 Qubit Encodings
#### 2.2.1 Computational subspaces
#### 2.2.2 Leakage and selection rules
### 2.3 Effective Dynamics
#### 2.3.1 Hamiltonians and rotating frames
#### 2.3.2 Testing the approximation

## 3 Coherent Control {coherent-control}
### 3.1 Driven Transitions
#### 3.1.1 Resonance and Rabi oscillations
#### 3.1.2 Pulse area and phase
### 3.2 Control Errors
#### 3.2.1 Detuning and amplitude error
#### 3.2.2 Pulse shaping and leakage
### 3.3 Gate Calibration
#### 3.3.1 Rotation experiments
#### 3.3.2 Frames and virtual phases

## 4 Qubit Interactions {quantum-gates}
### 4.1 Interaction Models
#### 4.1.1 Conditional energies
#### 4.1.2 Exchange interactions
### 4.2 Entangling Gates
#### 4.2.1 Controlled phases
#### 4.2.2 Mediated interactions
### 4.3 Gate Performance
#### 4.3.1 Residual entanglement
#### 4.3.2 Speed and unwanted coupling

## 5 Initialization and Readout {quantum-nondemolition-measurement}
### 5.1 Initialization {state-preparation}
#### 5.1.1 Thermal preparation
#### 5.1.2 Active reset
### 5.2 Measurement Signals
#### 5.2.1 State-dependent response
#### 5.2.2 Assignment and backaction
### 5.3 Readout Design
#### 5.3.1 Integration and discrimination
#### 5.3.2 Repeated measurement and reuse

## 6 Noise and Decoherence {decoherence}
### 6.1 Relaxation {relaxation}
#### 6.1.1 Energy loss and T1
#### 6.1.2 Thermal excitation
### 6.2 Dephasing {dephasing}
#### 6.2.1 Frequency noise and T2
#### 6.2.2 Echo and noise timescales
### 6.3 Error Models
#### 6.3.1 Leakage and correlated errors
#### 6.3.2 From a model to a prediction

## 7 Calibration and Characterization
### 7.1 Calibration Experiments
#### 7.1.1 Spectroscopy and Rabi scans
#### 7.1.2 Ramsey and echo
### 7.2 Process Characterization
#### 7.2.1 State and process tomography
#### 7.2.2 Randomized benchmarking {randomized-benchmarking}
### 7.3 Measurement Limits
#### 7.3.1 Preparation and measurement errors
#### 7.3.2 Drift and validation

## 8 Superconducting Circuits {superconducting-qubits}
### 8.1 Circuit Qubits
#### 8.1.1 Oscillators and Josephson junctions
#### 8.1.2 The transmon regime
### 8.2 Control and Coupling
#### 8.2.1 Microwave gates
#### 8.2.2 Resonators and entangling gates
### 8.3 Readout and Scaling
#### 8.3.1 Dispersive measurement
#### 8.3.2 Materials, wiring, and crosstalk

## 9 Trapped Ions {trapped-ion-qubits}
### 9.1 Atomic Qubits
#### 9.1.1 Trapping and internal states
#### 9.1.2 Cooling and preparation
### 9.2 Coherent Gates
#### 9.2.1 Carrier and sideband transitions
#### 9.2.2 Motion-mediated entanglement
### 9.3 Measurement and Architecture
#### 9.3.1 Fluorescence detection
#### 9.3.2 Transport and optical connections

## 10 Neutral Atoms {neutral-atom-qubits}
### 10.1 Atom Arrays
#### 10.1.1 Optical traps and loading
#### 10.1.2 Internal-state encoding
### 10.2 Rydberg Gates
#### 10.2.1 Excitation and blockade
#### 10.2.2 Conditional phase accumulation
### 10.3 Readout and Scaling
#### 10.3.1 Detection and atom loss
#### 10.3.2 Gate trade-offs and parallel control

## 11 Semiconductor Spins
### 11.1 Spin Qubits {semiconductor-spin-qubits}
#### 11.1.1 Confinement and Zeeman splitting
#### 11.1.2 Spin encodings
### 11.2 Electrical Control
#### 11.2.1 Spin rotations
#### 11.2.2 Exchange gates
### 11.3 Readout and Integration
#### 11.3.1 Spin-to-charge conversion
#### 11.3.2 Disorder, wiring, and uniformity

## 12 Defect Centers {diamond-nv-centers}
### 12.1 Localized States
#### 12.1.1 Defects and spin levels
#### 12.1.2 Initialization and microwave control
### 12.2 Spin Registers
#### 12.2.1 Nuclear memories
#### 12.2.2 Conditional operations
### 12.3 Optical Interfaces
#### 12.3.1 Readout and heralded entanglement
#### 12.3.2 Collection efficiency and scaling

## 13 Photonic Computation
### 13.1 Optical Qubits {photonic-qubits}
#### 13.1.1 Encoding and sources
#### 13.1.2 Interference and phase control
### 13.2 Photonic Gates
#### 13.2.1 Two-photon interference {hongoumandel-effect}
#### 13.2.2 Measurement-induced operations
### 13.3 Detection and Architecture
#### 13.3.1 Loss and heralding
#### 13.3.2 Resource states and multiplexing

## 14 Bosonic Encodings {bosonic-codes, cat-codes, gkp-codes}
### 14.1 Oscillator States
#### 14.1.1 Number states and coherent states
#### 14.1.2 Encoding within a mode
### 14.2 Protected Information
#### 14.2.1 Cat states and parity
#### 14.2.2 Grid-state encodings
### 14.3 Control and Recovery
#### 14.3.1 Auxiliary-mediated operations
#### 14.3.2 Finite energy and error channels

## 15 Topological Approaches {topological-qubits}
### 15.1 Nonlocal Encoding
#### 15.1.1 Degeneracy and local perturbations
#### 15.1.2 Parity and encoded information
### 15.2 Topological Operations
#### 15.2.1 Exchange and braiding
#### 15.2.2 Readout and universality
### 15.3 Physical Requirements
#### 15.3.1 Gaps, poisoning, and finite size
#### 15.3.2 Evidence and limitations

## 16 Control Infrastructure {quantum-control}
### 16.1 Operating Conditions
#### 16.1.1 Cryogenics and vacuum
#### 16.1.2 Optical and microwave delivery
### 16.2 Classical Control
#### 16.2.1 Waveforms and synchronization
#### 16.2.2 Feedback and decoding
### 16.3 System Budgets
#### 16.3.1 Heat, bandwidth, and wiring
#### 16.3.2 Calibration and stability

## 17 Processor Architecture
### 17.1 Connectivity
#### 17.1.1 Local and nonlocal interactions
#### 17.1.2 Routing and scheduling
### 17.2 Modular Systems
#### 17.2.1 Photonic links
#### 17.2.2 Communication and memory
### 17.3 Scaling Design
#### 17.3.1 Fabrication and yield
#### 17.3.2 Architecture-aware resource counts

## 18 Fault-Tolerant Hardware {fault-tolerance}
### 18.1 Syndrome Extraction {syndrome-measurement}
#### 18.1.1 Physical parity circuits
#### 18.1.2 Measurement faults and repetition
### 18.2 Logical Operations
#### 18.2.1 Code distance and decoding
#### 18.2.2 Gates and auxiliary states
### 18.3 Hardware Requirements
#### 18.3.1 Leakage, correlation, and latency
#### 18.3.2 Thresholds and overhead

## 19 Hardware Evaluation {characterization-and-benchmarking}
### 19.1 Performance Measures
#### 19.1.1 Physical metrics
#### 19.1.2 Logical metrics
### 19.2 Workload Evaluation
#### 19.2.1 Compilation and execution cost
#### 19.2.2 Statistical uncertainty
### 19.3 Comparative Assessment
#### 19.3.1 Matched resource models
#### 19.3.2 A complete implementation study
