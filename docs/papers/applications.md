<a name="4-applications-and-evaluation"></a>

# 6. Applications and Evaluation

[Home](../../README.md#browse-papers) · [Related Surveys](surveys.md) · [Hard-Constrained Prediction](prediction.md) · [Hard-Constrained Generation](generation.md)

Paper lists follow the companion survey. Papers may appear in multiple categories.

## Contents

- [6.1 AI for Optimization and Control](#61-ai-for-optimization-and-control)
  - [6.1.1 Optimal Power Flow](#611-optimal-power-flow)
  - [6.1.2 Trajectory Planning and Control](#612-trajectory-planning-and-control)
- [6.2 Scientific Computing and Discovery](#62-scientific-computing-and-discovery)
  - [6.2.1 Physics-Informed Learning](#621-physics-informed-learning)
  - [6.2.2 Molecular and Material Design](#622-molecular-and-material-design)
- [6.3 Evaluating Generated Content](#63-evaluating-generated-content)
- [6.4 Cross-Domain Evaluation Guidance](#64-cross-domain-evaluation-guidance)

<a name="41-ai-for-optimization-and-control"></a>

## 6.1 AI for Optimization and Control

<a name="411-optimal-power-flow"></a>

### 6.1.1 Optimal Power Flow

| # | Keywords | Paper | Venue | Year |
|---:|---|---|---|---:|
| 1 | ML-for-OPF survey | [A survey on applications of machine learning for optimal power flow](https://doi.org/10.1109/TPEC48276.2020.9042547) | TPEC | 2020 |
| 2 | fast AC-OPF penalty learning | [Learning optimal solutions for extremely fast AC optimal power flow](https://doi.org/10.1109/SmartGridComm47815.2020.9303008) | SmartGridComm | 2020 |
| 3 | ML for optimal power flows | [Machine learning for optimal power flows](https://doi.org/10.1287/educ.2021.0234) | INFORMS Tutorials | 2021 |
| 4 | projection-aware DC-OPF | [Projection-aware Deep Neural Network for DC Optimal Power Flow Without Constraint Violations](https://doi.org/10.1109/SmartGridComm52983.2022.9961047) | SmartGridComm | 2022 |
| 5 | bounded AC-OPF prediction; power-flow completion | [DeepOPF: A feasibility-optimized deep neural network approach for AC optimal power flow problems](https://doi.org/10.1109/JSYST.2022.3201041) | IEEE Systems Journal | 2023 |
| 6 | generator output bounds and clipped refinement; learned power imbalance score | [Fast optimal power flow with guarantees via an unsupervised generative model](https://doi.org/10.1109/TPWRS.2022.3212925) | IEEE TPS | 2023 |
| 7 | AC-OPF ML critical review | [Advancements and future directions in the application of machine learning to AC optimal power flow: A critical review](https://doi.org/10.3390/en17061381) | Energies | 2024 |
| 8 | dual-feasible SOC-relaxation proxy | [Dual Conic Proxies for AC Optimal Power Flow](https://doi.org/10.1016/j.epsr.2024.110661) | Electric Power Systems Research | 2024 |
| 9 | OPF state-of-the-art review | [Optimal Power Flow: A Review of State-of-the-Art Techniques and Future Perspectives](https://doi.org/10.1109/ACCESS.2025.3556168) | IEEE Access | 2025 |
| 10 | optimization learning survey; OPF repair at inference | [Optimization learning](https://arxiv.org/abs/2501.03443) | arXiv | 2025 |
| 11 | OptNet-embedded OPF proxy | [OptNet-Embedded Data-Driven Approach for Optimal Power Flow Proxy](https://doi.org/10.1109/TIA.2024.3462658) | IEEE TIA | 2025 |
| 12 | control bisection with fresh power-flow scenarios | [Solving Chance-Constrained AC-OPF Problem by Neural Network with Bisection-Based Projection](https://doi.org/10.1145/3679240.3734656) | e-Energy | 2025 |
| 13 | hard-constrained AC-OPF restoration from DC-OPF | [A Hard-Constrained NN Learning Framework for Rapidly Restoring AC-OPF from DC-OPF](https://arxiv.org/abs/2602.06255) | arXiv | 2026 |
| 14 | AC-OPF grid foundation model feasibility benchmark | [Benchmarking a Grid Foundation Model for AC Optimal Power Flow: Feasibility and Warm-Start Results on Synthetic Texas and South Carolina Grids](https://arxiv.org/abs/2611.22181) | arXiv | 2026 |
| 15 | LUMINA cross-topology OPF benchmark | [LUMINA: A Grid Foundation Model for Benchmarking AC Optimal Power Flow Surrogate Learning](https://arxiv.org/abs/2605.02133) | arXiv | 2026 |
| 16 | projection-aware differentiable layer | [MPA-DNN: Projection-Aware Unsupervised Learning for Multi-period DC-OPF](https://doi.org/10.1109/PESIM67009.2026.11438430) | IEEE PES IM | 2026 |
| 17 | post-contingency power balance and cost error | [Physics-Aware Evaluation of GridSFM for Post-Contingency AC Optimal Power Flow](https://arxiv.org/abs/2612.21069) | arXiv | 2026 |

[Back to contents](#contents) · [All categories](../../README.md#browse-papers)

<a name="412-trajectory-optimization"></a>

<a name="412-trajectory-planning-and-control"></a>

<a name="612-trajectory-optimization"></a>

### 6.1.2 Trajectory Planning and Control

| # | Keywords | Paper | Venue | Year |
|---:|---|---|---|---:|
| 1 | training-accounted invariant-set projection | [Approximating Explicit Model Predictive Control Using Constrained Neural Networks](https://erl.ucsd.edu/ref/Chen_DeepMPC_ACC18.pdf) | ACC | 2018 |
| 2 | safe reinforcement learning, shielding, safety games | [Safe Reinforcement Learning via Shielding](https://doi.org/10.1609/aaai.v32i1.11797) | AAAI | 2018 |
| 3 | adaptive CBF-QP safety filter | [Adaptive Safety with Control Barrier Functions](https://arxiv.org/pdf/1910.00555) | ACC | 2020 |
| 4 | predictive safety filter, backup trajectory, terminal set | [A predictive safety filter for learning-based control of constrained nonlinear dynamical systems](https://doi.org/10.1016/j.automatica.2021.109597) | Automatica | 2021 |
| 5 | model predictive shielding, backup control, invariant sets | [Safe Reinforcement Learning with Nonlinear Dynamics via Model Predictive Shielding](https://doi.org/10.23919/ACC50511.2021.9483182) | ACC | 2021 |
| 6 | safe subgraphs for instantaneous transition constraints | [A Near-Optimal Algorithm for Safe Reinforcement Learning Under Instantaneous Hard Constraints](https://proceedings.mlr.press/v202/shi23c.html) | ICML | 2023 |
| 7 | differentiable CBF-QP safety layer | [BarrierNet: Differentiable Control Barrier Functions for Learning of Safe Robot Control](https://doi.org/10.1109/TRO.2023.3249564) | IEEE T-RO | 2023 |
| 8 | soft barrier bound on trajectory safety probability | [Enforcing Hard Constraints with Soft Barriers: Safe Reinforcement Learning in Unknown Stochastic Environments](https://proceedings.mlr.press/v202/wang23as.html) | ICML | 2023 |
| 9 | projected diffusion sampling | [Constrained Synthesis with Projected Diffusion Models](https://openreview.net/forum?id=FsdB3I9Y24) | NeurIPS | 2024 |
| 10 | continuous MAPF projected diffusion | [Multi-Agent Path Finding in Continuous Spaces with Projected Diffusion Models](https://arxiv.org/pdf/2412.17993) | arXiv | 2024 |
| 11 | SCPO weight-space projection | [Constrained Policy Optimization via Sampling-Based Weight-Space Projection](https://arxiv.org/abs/2512.13788) | arXiv | 2025 |
| 12 | ATACOM, constraint manifold, tangent space | [Safe Reinforcement Learning on the Constraint Manifold: Theory and Applications](https://doi.org/10.1109/TRO.2025.3567477) | IEEE T-RO | 2025 |
| 13 | Choquet-IABP, behavior modes, trajectory projection | [Beyond Physical Feasibility: Choquet-Calibrated Behavioral Admissibility for Constrained Diffusion Planning](https://arxiv.org/abs/2612.30418) | arXiv | 2026 |
| 14 | intersample safety, control barrier functions, stochastic policies | [Safe Reinforcement Learning with Hard Constraints: Policy Gradient Methods with Intersample Guarantees](https://arxiv.org/abs/2611.21987) | arXiv | 2026 |

[Back to contents](#contents) · [All categories](../../README.md#browse-papers)

<a name="42-scientific-computing-and-discovery"></a>

## 6.2 Scientific Computing and Discovery

<a name="421-physics-informed-learning"></a>

### 6.2.1 Physics-Informed Learning

| # | Keywords | Paper | Venue | Year |
|---:|---|---|---|---:|
| 1 | linear-operator parameterization | [Linearly Constrained Neural Networks](https://arxiv.org/abs/2002.01600) | arXiv | 2020 |
| 2 | analytic conservation completion layer | [Enforcing Analytic Constraints in Neural Networks Emulating Physical Systems](https://doi.org/10.1103/PhysRevLett.126.098302) | Physical Review Letters | 2021 |
| 3 | physics-informed ML overview | [Physics-informed machine learning](https://doi.org/10.1038/s42254-021-00314-5) | Nat. Rev. Phys. | 2021 |
| 4 | training-side constrained optimization | [Physics-Informed Neural Networks with Hard Constraints for Inverse Design](https://arxiv.org/abs/2102.04626) | arXiv | 2021 |
| 5 | distance-function boundary construction | [Exact imposition of boundary conditions with distance functions in physics-informed deep neural networks](https://doi.org/10.1016/j.cma.2021.114333) | Comput. Methods Appl. Mech. Eng. | 2022 |
| 6 | space-time divergence-free parameterization | [Neural Conservation Laws: A Divergence-Free Perspective](https://arxiv.org/abs/2210.01741) | NeurIPS | 2022 |
| 7 | PIML problems / methods / applications | [Physics-informed machine learning: A survey on problems, methods and applications](https://arxiv.org/pdf/2211.08064) | arXiv | 2022 |
| 8 | hard-constrained neural fields | [Neural Fields with Hard Constraints of Arbitrary Differential Order](https://openreview.net/forum?id=oO1IreC6Sd) | NeurIPS | 2023 |
| 9 | physics-informed computer vision | [Physics-informed computer vision: A review and perspectives](https://dl.acm.org/doi/10.1145/3689037) | ACM CSUR | 2024 |
| 10 | KKT-hPINN closed-form equality projection | [Physics-Informed Neural Networks with Hard Linear Equality Constraints](https://doi.org/10.1016/j.compchemeng.2024.108764) | Computers & Chemical Engineering | 2024 |
| 11 | PINN techniques and trends | [Understanding physics-informed neural networks: techniques, applications, trends, and challenges](https://doi.org/10.3390/ai5030074) | AI | 2024 |
| 12 | physics-informed diffusion training | [Physics-Informed Diffusion Models](https://proceedings.iclr.cc/paper_files/paper/2025/hash/096347b4efc264ae7f07742fea34af1f-Abstract-Conference.html) | ICLR | 2025 |
| 13 | physics-informed ML survey | [When physics meets machine learning: A survey of physics-informed machine learning](https://doi.org/10.1007/s44379-025-00016-0) | ML Comput. Sci. Eng. | 2025 |
| 14 | flux-divergence conservation architecture | [Flux-form Spatiotemporal Neural Operators for Coarse-Grained Dynamics of Multiscale PDEs](https://arxiv.org/abs/2608.18148) | arXiv | 2026 |
| 15 | autoregressive neural operators on solver manifolds | [Learning Autoregressive Neural Operators on Solver-Defined Physical Constraint Manifolds](https://arxiv.org/abs/2611.19753) | arXiv | 2026 |
| 16 | flow fine-tuning with weak-form PDE residuals | [Physics-Constrained Fine-Tuning of Flow-Matching Models for Generation and Inverse Problems](https://proceedings.iclr.cc/paper_files/paper/2026/hash/e8b782d03c623e3e587fdbcc521dd581-Abstract-Conference.html) | ICLR | 2026 |

[Back to contents](#contents) · [All categories](../../README.md#browse-papers)

<a name="422-molecular-and-material-design"></a>

### 6.2.2 Molecular and Material Design

| # | Keywords | Paper | Venue | Year |
|---:|---|---|---|---:|
| 1 | SE(3) protein diffusion | [SE(3) diffusion model with application to protein backbone generation](https://proceedings.mlr.press/v202/yim23a.html) | ICML | 2023 |
| 2 | Riemannian flow matching for materials | [FlowMM: Generating materials with Riemannian flow matching](https://proceedings.mlr.press/v235/miller24a.html) | ICML | 2024 |
| 3 | inorganic material generation | [A generative model for inorganic materials design](https://doi.org/10.1038/s41586-025-08628-5) | Nature | 2025 |
| 4 | defect-structure relaxation | [Constrained Diffusion for Accelerated Structure Relaxation of Inorganic Solids with Point Defects](https://openreview.net/forum?id=L3LYjJJoL5) | NeurIPS AI4Mat Workshop | 2025 |
| 5 | Neural SHAKE manifold projection | [Neural SHAKE: Geometric Constraints in Neural Differential Equations](https://jcheminf.biomedcentral.com/counter/pdf/10.1186/s13321-025-01053-w) | Journal of Cheminformatics | 2025 |
| 6 | stochastic proximal constrained diffusion with consensus ADMM | [Constrained Diffusion for Protein Design with Hard Structural Constraints](https://openreview.net/forum?id=kkvqVRu2Zy) | ICLR | 2026 |
| 7 | Gauss-Seidel biomolecular projection | [Physically Valid Biomolecular Interaction Modeling with Gauss-Seidel Projection](https://openreview.net/forum?id=sJABnBEYeh) | ICLR | 2026 |

[Back to contents](#contents) · [All categories](../../README.md#browse-papers)

<a name="43-evaluating-generated-content"></a>

<a name="43-structured-and-evaluator-guided-generation"></a>

<a name="63-structured-and-evaluator-guided-generation"></a>

## 6.3 Evaluating Generated Content

| # | Keywords | Paper | Venue | Year |
|---:|---|---|---|---:|
| 1 | entropy-regularized diffusion control | [Fine-tuning of continuous-time diffusion models as entropy-regularized control](https://arxiv.org/pdf/2402.15194) | arXiv | 2024 |
| 2 | reward gradients for drift correction | [Adjoint Matching: Fine-tuning Flow and Diffusion Generative Models with Memoryless Stochastic Optimal Control](https://proceedings.iclr.cc/paper_files/paper/2025/hash/852f50969a9e523ec41d26f2f68bd456-Abstract-Conference.html) | ICLR | 2025 |
| 3 | calibration to a target statistic | [Calibrating Generative Models to Distributional Constraints](https://proceedings.mlr.press/v306/smith26a.html) | ICML | 2026 |

[Back to contents](#contents) · [All categories](../../README.md#browse-papers)

<a name="44-cross-domain-evaluation-guidance"></a>

## 6.4 Cross-Domain Evaluation Guidance

| # | Keywords | Paper | Venue | Year |
|---:|---|---|---|---:|
| 1 | shared benchmark for logical label constraints | [ROAD-R: the autonomous driving dataset with logical requirements](https://doi.org/10.1007/s10994-023-06322-z) | Machine Learning | 2023 |
| 2 | DDAT training ablation with fixed denoising projector | [DDAT: Diffusion Policies Enforcing Dynamically Admissible Robot Trajectories](https://www.roboticsproceedings.org/rss21/p078.html) | RSS | 2025 |

[Back to contents](#contents) · [All categories](../../README.md#browse-papers)

[Back to top](#6-applications-and-evaluation) · [All categories](../../README.md#browse-papers)
