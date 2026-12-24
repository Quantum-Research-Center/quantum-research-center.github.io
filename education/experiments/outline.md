# Quantum Experiments

<!-- Drafted by scripts/course_outline.py from the chapter headings. A {place-id} on a section was matched
     by name; ids on a chapter heading are the places the crosswalk gave the chapter that no heading names yet.
     Check each, move chapter ids onto the sections that teach them, and remove ids from narrative steps. -->

## 1 From Clicks to Evidence
### 1.1 Counting events in a two-outcome apparatus
#### 1.1.1 Defining a valid experimental trial
#### 1.1.2 Preparation, transformation, and measurement
#### 1.1.3 Synthetic sequences versus physical randomness
### 1.2 Binomial fluctuations and detection efficiency
#### 1.2.1 Mean counts and standard error scaling
#### 1.2.2 Interpreting finite-sample fluctuations
#### 1.2.3 Unbalanced detector efficiencies and postselection bias
### 1.3 Protocols, calibration, and the assumption ledger
#### 1.3.1 Independent calibration and out-of-sample predictions
#### 1.3.2 Tracking explicit assumptions across experiments
#### 1.3.3 Limits of simulated frequency convergence

## 2 Energy Comes in Steps {hydrogen-atom, photons}
### 2.1 Photoemission, line spectra, and inelastic collisions
#### 2.1.1 Frequency, flux, and the retarding-potential collector
#### 2.1.2 Atomic line spectra and Franck–Hertz energy loss
#### 2.1.3 Idealized surface barriers versus real cathodes
### 2.2 Linear stopping potentials and level differences
#### 2.2.1 Einstein’s energy balance and the threshold frequency
#### 2.2.2 Electron-volt scaling of stopping voltages
#### 2.2.3 Spectroscopic transitions as energy differences
### 2.3 Energy quantization versus field quantization
#### 2.3.1 What stopping voltages do and do not prove about light
#### 2.3.2 Dark current, contact potentials, and linewidth calibration
#### 2.3.3 Scope of the single-photon threshold model

## 3 Matter Waves and the Double Slit {wavefunction, superposition}
### 3.1 Localized arrivals and two-aperture geometry
#### 3.1.1 Single-particle detections accumulating into fringes
#### 3.1.2 Aperture geometry and open versus monitored slits
#### 3.1.3 Diffraction envelopes and schematic trial markers
### 3.2 Superposing amplitudes and de Broglie wavelength
#### 3.2.1 Cross terms from coherent amplitude addition
#### 3.2.2 Far-field path difference and fringe period
#### 3.2.3 Momentum scaling and the visibility parameter
### 3.3 Disentangling path records from phase drift
#### 3.3.1 Why fringes rule out independent slit probabilities
#### 3.3.2 Mechanical stability, transverse coherence, and contrast loss
#### 3.3.3 Finite-sample histograms versus expected intensity

## 4 Stern–Gerlach and Sequential Measurements
### 4.1 Magnetic gradients and sequential spin analyzers {spin}
#### 4.1.1 Spatial channel separation and state preparation
#### 4.1.2 Noncommuting analyzer sequences and reappearing outcomes
#### 4.1.3 Two-level spin space versus translational beam dynamics {spin}
### 4.2 Half-angle spin projections and cascaded filtering {spin}
#### 4.2.1 Two-component spinors and the half-angle overlap rule {spin}
#### 4.2.2 Physical analyzer directions versus state-space orthogonality
#### 4.2.3 Conditional versus net transmission across three stages
### 4.3 Projective state update and postselection accounting
#### 4.3.1 Distinguishing projective measurement from destructive readout {projective-measurement}
#### 4.3.2 Beam losses, stray fields, and survival normalization
#### 4.3.3 Operational predictions without hidden spin vectors {spin}

## 5 Polarization and Three Filters
### 5.1 Crossed polarizers and intermediate state projection
#### 5.1.1 Restoring transmission with an angled middle polarizer
#### 5.1.2 Classical field components versus single-photon probabilities
#### 5.1.3 Extinction ratios, insertion loss, and optical safety
### 5.2 Malus’s law and noncommuting projections
#### 5.2.1 Linear polarization basis and full-angle projection
#### 5.2.2 Two-stage transmission and the forty-five-degree maximum
#### 5.2.3 Operator ordering of projective filters
### 5.3 Separating wave projection from photon statistics {photons}
#### 5.3.1 What three polarizers show and what requires photon counting
#### 5.3.2 Normalizing against polarized versus unpolarized inputs
#### 5.3.3 Interpreting axis diagrams and sequential stage bars

## 6 Single Photons and Coincidences {single-photon-detectors}
### 6.1 Hanbury Brown–Twiss beam-splitter correlations
#### 6.1.1 Measuring delay-resolved coincidences across two outputs
#### 6.1.2 True single-photon states versus attenuated laser pulses {photons}
#### 6.1.3 Ideal correlation profiles and detector timing artifacts
### 6.2 Second-order correlation and the antibunching dip
#### 6.2.1 Factorial photon-number moments at zero delay
#### 6.2.2 Time-delay recovery for antibunched, coherent, and thermal light
#### 6.2.3 Cauchy–Schwarz inequality for classical intensity fluctuations
### 6.3 Dead time, accidental subtraction, and source claims
#### 6.3.1 Why two detectors are needed to bypass single-channel dead time
#### 6.3.2 Separating photon-number purity from mode indistinguishability
#### 6.3.3 Reporting coincidence windows and background corrections

## 7 Mach–Zehnder: Adding Alternatives {optical-interferometry}
### 7.1 Two-arm recombination in a Mach–Zehnder interferometer
#### 7.1.1 Splitting, phase shifting, and recombining two optical modes
#### 7.1.2 Mode matching as the condition for indistinguishable paths
#### 7.1.3 Amplitude branches versus physical particle trajectories
### 7.2 Beam-splitter matrices and fringe visibility
#### 7.2.1 Hadamard convention for balanced two-port splitters
#### 7.2.2 Phase-dependent output probabilities and dark-port cancellation
#### 7.2.3 Visibility reduction from partial coherence
### 7.3 Phase scans, drift controls, and single-photon fringes
#### 7.3.1 Comparing classical wave interference with single-photon counts
#### 7.3.2 Calibrating detector imbalance and path-length drift
#### 7.3.3 Foundation for delayed-choice, eraser, and bomb-tester protocols

## 8 Einstein’s Recoiling Slit
### 8.1 Coupling path alternatives to a mechanical pointer
#### 8.1.1 Einstein’s momentum-recoil challenge at a movable aperture
#### 8.1.2 Including the support state inside the quantum description
#### 8.1.3 Dimensionless pointer wave packets and overlap
### 8.2 Pointer overlap and the visibility–distinguishability tradeoff
#### 8.2.1 Tracing out the pointer and the off-diagonal overlap factor
#### 8.2.2 Gaussian pointer separation and smooth loss of contrast
#### 8.2.3 Englert–Greenberger duality for pure balanced states
### 8.3 Entanglement with the apparatus versus classical noise
#### 8.3.1 Why an unread apparatus record already suppresses local fringes
#### 8.3.2 Connecting pointer basis choice to quantum erasure
#### 8.3.3 Assumptions behind quantitative complementarity bounds {complementarity}

## 9 Wheeler’s Delayed Choice {complementarity}
### 9.1 Selecting path readout or recombination after entry
#### 9.1.1 Inserting or omitting the second beam splitter on the fly
#### 9.1.2 Causal ordering of preparation, propagation, and measurement choice
#### 9.1.3 Timing markers versus retrocausal narratives
### 9.2 Incompatible observables on a single two-path state
#### 9.2.1 Evaluating open-port and closed-port operators on the same state
#### 9.2.2 Wave-like and particle-like statistics as basis choices
#### 9.2.3 Phase sensitivity without rewriting past records
### 9.3 Spacelike switching and experimental timing audits
#### 9.3.1 Relativistic separation in laboratory delayed-choice tests
#### 9.3.2 Separating empirical probabilities from interpretive histories
#### 9.3.3 Comparing full phase scans across open and closed modes

## 10 Quantum Erasure and Conditional Fringes {complementarity}
### 10.1 Entangled path markers and coincidence sorting
#### 10.1.1 Tagging interferometer arms with orthogonal marker states
#### 10.1.2 Sorting signal arrivals by diagonal marker outcomes
#### 10.1.3 Complementary sub-ensembles versus the flat marginal sum
### 10.2 Basis rotation of the marker and antiphase fringes
#### 10.2.1 Rewriting the path–marker state in the diagonal basis
#### 10.2.2 Opposite-phase conditional fringes and exact marginal cancellation
#### 10.2.3 Commuting local measurements and post-hoc coincidence sorting
### 10.3 No-signalling and coincidence-window discipline
#### 10.3.1 Why quantum erasure cannot transmit a faster-than-light signal
#### 10.3.2 Reporting both conditional subsets and accidental coincidences
#### 10.3.3 Distinguishing coherent basis rotation from deleting classical files

## 11 The Elitzur–Vaidman Bomb Tester {interaction-free-measurement}
### 11.1 Blocking one arm of a dark-port interferometer
#### 11.1.1 Disrupting destructive interference with an opaque obstruction
#### 11.1.2 Accounting for all three outcomes: absorption, bright port, and dark port
#### 11.1.3 Operational meaning of interaction-free certification
### 11.2 Three-outcome branching and certification efficiency
#### 11.2.1 Amplitude survival after the first splitter and arm blockage
#### 11.2.2 Why a dark-port click certifies the obstacle in an ideal setup
#### 11.2.3 Unconditional versus non-absorbed success fractions
### 11.3 Imperfect extinction, false positives, and Zeno extensions
#### 11.3.1 Bayesian updating when the empty dark port has baseline counts
#### 11.3.2 Counterfactual phrasing versus Hamiltonian boundary conditions
#### 11.3.3 Single-pass accounting as the baseline for multi-pass protocols

## 12 Tunnelling Through a Barrier {quantum-tunneling}
### 12.1 Sub-barrier scattering and scanning tunnelling probes
#### 12.1.1 Boundary continuity across a classically forbidden region
#### 12.1.2 Tip–sample gap sensitivity in scanning tunnelling microscopy
#### 12.1.3 Elastic stationary scattering without energy borrowing
### 12.2 Evanescent decay constant and exact rectangular transmission
#### 12.2.1 Imaginary wavevector inside the barrier and exponential scaling
#### 12.2.2 Exact boundary-matching formula and the thin-barrier limit
#### 12.2.3 Probability current conservation across incident, reflected, and transmitted waves
### 12.3 Separating elastic tunnelling from thermal activation
#### 12.3.1 Testing distance and temperature dependence against competing models
#### 12.3.2 Energy conservation and the ambiguity of barrier traversal time
#### 12.3.3 From one-dimensional barrier models to real electrode interfaces

## 13 Rabi Oscillations and Coherent Control {coherent-control}
### 13.1 Resonant driving of a two-level transition
#### 13.1.1 Coherent population cycling versus incoherent rate saturation
#### 13.1.2 Separating state preparation, drive calibration, and readout fidelity
#### 13.1.3 Representing driven rotations on the Bloch sphere
### 13.2 Rotating-frame Hamiltonian, pulse area, and detuning
#### 13.2.1 Resonant Rabi nutation and the pulse-area angle
#### 13.2.2 Inversion and superposition pulses on the Bloch sphere
#### 13.2.3 Generalized Rabi frequency under nonzero detuning
### 13.3 Amplitude scaling, leakage, and control calibration
#### 13.3.1 Verifying linear scaling of Rabi frequency with drive field amplitude
#### 13.3.2 Breakdown of two-level and rotating-wave approximations
#### 13.3.3 Why population scans alone do not certify gate fidelity

## 14 Ramsey, Decoherence, and Echo {dynamical-decoupling}
### 14.1 Separated oscillatory fields and Hahn spin echo
#### 14.1.1 Converting free-evolution phase into population with two pulses
#### 14.1.2 Inhomogeneous frequency spread versus irreversible environment coupling
#### 14.1.3 Refocusing static detuning with a midpoint inversion pulse
### 14.2 Transverse decay envelopes and relaxation bounds
#### 14.2.1 Exponential visibility decay, longitudinal relaxation, and pure dephasing {dephasing}
#### 14.2.2 Gaussian envelopes from static ensemble detuning distributions
#### 14.2.3 Phase reversal under an ideal echo pulse
### 14.3 Noise spectroscopy and reduced-state interpretation
#### 14.3.1 Fitting envelope shapes and non-Markovian revivals
#### 14.3.2 Shrinking Bloch vectors as mixed reduced states
#### 14.3.3 Operational scope of coherence times

## 15 Reconstructing a Quantum State {quantum-state-tomography}
### 15.1 Measuring fresh copies across Pauli bases
#### 15.1.1 Why a single measurement basis leaves relative phases hidden
#### 15.1.2 Consuming identically prepared copies across orthogonal settings
#### 15.1.3 Bloch-plane visualization of purity and orientation
### 15.2 Bloch vector inversion, positivity, and purity
#### 15.2.1 Expanding the qubit density matrix in the Pauli basis
#### 15.2.2 Eigenvalue positivity and purity from Bloch-vector length
#### 15.2.3 Finite-sample overstepping of the Bloch sphere boundary
### 15.3 Detector calibration and ensemble ambiguity
#### 15.3.1 Systematic axis miscalibration and cross-validation
#### 15.3.2 Why identical density matrices hide distinct mixing histories
#### 15.3.3 Reporting raw counts, positivity constraints, and confidence regions

## 16 Two-Photon Interference and Entanglement {hongoumandel-effect, spontaneous-parametric-down-conversion}
### 16.1 Hong–Ou–Mandel coincidence suppression at a beam splitter
#### 16.1.1 Two-photon input modes and output coincidence counting
#### 16.1.2 Temporal, spectral, polarization, and spatial mode overlap
#### 16.1.3 Destructive interference of two-photon coincidence pathways
### 16.2 Bosonic mode algebra and the overlap dip
#### 16.2.1 Unitary transformation of bosonic creation operators
#### 16.2.2 Coincidence probability as a function of mode inner product
#### 16.2.3 Distinguishing two-photon bunching from polarization entanglement
### 16.3 Baseline normalization and entanglement witnesses
#### 16.3.1 Calibrating large-delay baselines and multiphoton contamination
#### 16.3.2 Why mode indistinguishability and entanglement require distinct tests
#### 16.3.3 Bridging two-photon interference to correlation inequalities

## 17 EPR, Bohm, and Bell Tests {epr-paradox, bell-inequalities}
### 17.1 Singlet anticorrelations and switched analyzer settings
#### 17.1.1 From EPR elements of reality to Bohm’s spin-singlet pair
#### 17.1.2 Why single-axis anticorrelation admits prewritten local instructions
#### 17.1.3 Planar spin-analyzer angles versus optical polarizer angles
### 17.2 Local hidden-variable factorization and the CHSH bound
#### 17.2.1 Factorizable conditional probabilities and setting independence
#### 17.2.2 Algebraic derivation of the Clauser–Horne–Shimony–Holt inequality
#### 17.2.3 Singlet cosine correlations and Tsirelson’s two-root-two maximum
### 17.3 Loopholes, no-signalling, and assumption packages
#### 17.3.1 Locality, fair-sampling, and setting-freedom requirements
#### 17.3.2 What a Bell violation refutes and why it cannot transmit signals
#### 17.3.3 Separating model curves from finite-sample hypothesis tests

## 18 GHZ and Contextuality {ghz-states}
### 18.1 Three-party parity products and compatible operator grids
#### 18.1.1 All-versus-nothing parity predictions on a three-qubit GHZ state
#### 18.1.2 Compatible measurement contexts in the Peres–Mermin square
#### 18.1.3 Comparing spatially separated locality tests with noncontextuality tests {contextuality}
### 18.2 Sign parity contradictions in GHZ and Peres–Mermin tables
#### 18.2.1 Multiplying four three-party Pauli expectations on the GHZ state
#### 18.2.2 State-independent row and column operator products in the square
#### 18.2.3 Why noncontextual value assignments fail parity accounting
### 18.3 Mermin inequalities and operational context independence
#### 18.3.1 Converting ideal parity contradictions into noise-tolerant inequalities
#### 18.3.2 Testing compatibility and non-disturbance in sequential measurements
#### 18.3.3 Consistent quantum context predictions versus global value tables

## 19 Teleportation and Entanglement Swapping {quantum-teleportation}
### 19.1 Joint Bell measurement and classical feed-forward
#### 19.1.1 Combining an unknown qubit, a shared Bell pair, and two classical bits
#### 19.1.2 Why teleportation respects both no-cloning and no-signalling
#### 19.1.3 Inspecting conditional branch states before and after correction
### 19.2 Four Pauli-frame branches and entanglement swapping {entanglement-swapping}
#### 19.2.1 Decomposing the three-qubit state into four Bell-measurement branches
#### 19.2.2 Uniform marginal state prior to classical message arrival
#### 19.2.3 Entangling independent pairs via intermediate Bell projection
### 19.3 Classical measure-and-prepare benchmarks and heralding
#### 19.3.1 Comparing average teleportation fidelity against the two-thirds classical bound
#### 19.3.2 Accounting for probabilistic Bell analyzers and postselection rates
#### 19.3.3 Verifying unknown-state transfer across noncommuting bases

## 20 Schrödinger’s Cat and the Measurement Problem {measurement-problem}
### 20.1 Amplifying a microscopic superposition into pointer records
#### 20.1.1 Coupling a two-level trigger to a macroscopic apparatus pointer
#### 20.1.2 Von Neumann premeasurement and linearity of pointer entanglement
#### 20.1.3 Pointer branch weights versus coherent off-diagonal terms
### 20.2 Reduced density matrices and environmental decoherence
#### 20.2.1 Comparing a coherent pointer superposition with an incoherent mixture
#### 20.2.2 Probing off-diagonal coherence in the joint pointer subspace
#### 20.2.3 Suppression of local coherence by orthogonal environment records
### 20.3 Decoherence versus the definite-outcome problem
#### 20.3.1 Why environment-induced decoherence does not by itself select one branch
#### 20.3.2 Evaluating mesoscopic cat-state experiments in cavities and traps
#### 20.3.3 Keeping formal density-matrix predictions distinct from interpretations

## 21 Wigner’s Friend {measurement-problem}
### 21.1 An isolated laboratory inside a superobserver’s apparatus
#### 21.1.1 Internal record formation versus external unitary evolution
#### 21.1.2 Reading the friend’s record versus performing a joint interference test
#### 21.1.3 Modeling the friend as a reversible quantum memory register
### 21.2 Uncomputing a CNOT premeasurement and joint interference
#### 21.2.1 Superobserver basis states and the coherent visibility witness
#### 21.2.2 Reversing the system–memory CNOT to test interference
#### 21.2.3 Conditioned internal states versus unconditioned global states
### 21.3 Environmental record leakage and observer assumptions
#### 21.3.1 How interpretations resolve the friend–superobserver assignment gap
#### 21.3.2 Scope of few-qubit photonic and superconducting friend demonstrations
#### 21.3.3 Why unreversed environmental copies destroy superobserver interference

## 22 Extended Friends and Consistency {wigners-friend}
### 22.1 Two entangled laboratories and superobserver basis choices
#### 22.1.1 Comparing the Frauchiger–Renner protocol with local-friendliness theorems
#### 22.1.2 Internal record basis states across two coupled laboratories
#### 22.1.3 Tracking amplitude interference separately from modal agent reasoning
### 22.2 Three-term amplitude cancellation and the one-twelfth probability
#### 22.2.1 Evaluating the non-maximally entangled two-lab state in the outside basis
#### 22.2.2 Full joint probability table for superobserver outcomes
#### 22.2.3 Where chained certainty inferences cross incompatible contexts
### 22.3 Dissecting no-go assumption packages
#### 22.3.1 Universal unitary validity, single outcomes, and cross-agent consistency
#### 22.3.2 Absoluteness of observed events in local-friendliness inequalities
#### 22.3.3 Why destroying internal records during superobserver readout matters

## 23 Quantum Sensing and Atomic Clocks {quantum-sensing, atomic-clocks}
### 23.1 Ramsey frequency interrogation and clock feedback loops
#### 23.1.1 Mapping a frequency detuning into population via free precession
#### 23.1.2 Biasing to the maximum-slope quadrature point of a fringe
#### 23.1.3 Balancing longer phase accumulation against decoherence decay
### 23.2 Shot-noise error propagation and optimal interrogation time
#### 23.2.1 Slope sensitivity and binomial projection noise at quadrature
#### 23.2.2 Optimal interrogation time under fixed shots versus fixed total time
#### 23.2.3 Fair resource accounting when comparing entangled and unentangled probes
### 23.3 Systematic shifts, dead time, and stability metrics
#### 23.3.1 Technical noise correlations, dead time, and Allan deviation
#### 23.3.2 Why optimal sensing times depend on the noise envelope and cost model
#### 23.3.3 Bridging synthetic sensitivity curves to calibrated clock datasets

## 24 Capstone: Audit an Interference Claim
### 24.1 Provenance and structure of a phase-scan dataset
#### 24.1.1 Inspecting a seeded sixteen-phase binomial interference scan
#### 24.1.2 Preserving raw counts, trial denominators, and generator metadata
#### 24.1.3 Criteria for substituting a published laboratory dataset
### 24.2 Fourier-moment visibility estimation and plug-in variance
#### 24.2.1 Unbiased cosine-moment estimator over a uniform phase grid
#### 24.2.2 Binomial variance propagation and boundary breakdown near unit visibility
#### 24.2.3 Diagnosing unmodeled phase offsets, background, and detector imbalance
### 24.3 Writing a reproducible experimental audit report
#### 24.3.1 Essential components: apparatus model, estimator, residuals, and code
#### 24.3.2 Bounding the claim: why a cosine fit does not certify nonclassicality
#### 24.3.3 Verification checklist for synthetic and physical interference audits
