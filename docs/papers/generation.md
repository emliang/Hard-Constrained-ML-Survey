<a name="3-hard-constrained-generation"></a>

# 5. Hard-Constrained Generation

[Home](../../README.md#browse-papers) · [Related Surveys](surveys.md) · [Hard-Constrained Prediction](prediction.md) · [Applications and Evaluation](applications.md)

Paper lists follow the companion survey. Papers may appear in multiple categories. In Direct Generation, **Background** marks general one-step models included for context.

## Contents

- [5.1 Direct Generation](#51-direct-generation)
- [5.2 Autoregressive Generation](#52-autoregressive-generation)
- [5.3 Diffusion and Flow-Based Generation](#53-diffusion-and-flow-based-generation)
  - [5.3.1 Training-Based Methods](#531-training-based-methods)
  - [5.3.2 Geometry-Aware Sampling](#532-geometry-aware-sampling)
    - [Reflected Sampling](#reflected-sampling)
    - [Manifold Sampling](#manifold-sampling)
  - [5.3.3 Constraint Parameterization](#533-constraint-parameterization)
  - [5.3.4 Guidance, Correction, and Search](#534-guidance-correction-and-search)
    - [Guidance and Control](#guidance-and-control)
    - [Proposal Restriction and Correction](#proposal-restriction-and-correction)
    - [Candidate Search and Particle Sampling](#candidate-search-and-particle-sampling)
- [5.4 Hybrid Generation Pipelines](#54-hybrid-generation-pipelines)

<a name="31-direct-generation"></a>

## 5.1 Direct Generation

| # | Keywords | Paper | Venue | Year |
|---:|---|---|---|---:|
| 1 | Background · one-step consistency map | [Consistency Models](https://proceedings.mlr.press/v202/song23a.html) | ICML | 2023 |
| 2 | FlowPG feasible-action normalizing flows | [FlowPG: Action-Constrained Policy Gradient with Normalizing Flows](https://openreview.net/forum?id=p1gzxzJ4Y5) | NeurIPS | 2023 |
| 3 | distributional masking of continuous actions | [Excluding the Irrelevant: Focusing Reinforcement Learning through Continuous Action Masking](https://proceedings.neurips.cc/paper_files/paper/2024/hash/acf4a08f67724e9d2de34099f57a9c25-Abstract-Conference.html) | NeurIPS | 2024 |
| 4 | multi-valued nonconvex solution generation | [Generative Learning for Solving Non-Convex Problem with Multi-Valued Input-Solution Mapping](https://openreview.net/forum?id=8mMqlab1pn) | ICLR | 2024 |
| 5 | ARAM, rejection sampling for convex or nonconvex action sets | [Efficient Action-Constrained Reinforcement Learning via Acceptance-Rejection Method and Augmented MDPs](https://proceedings.iclr.cc/paper_files/paper/2025/hash/34b70ece5f8d273fd670a17e2248d034-Abstract-Conference.html) | ICLR | 2025 |
| 6 | CV-Flows, normalizing flows, action constraints | [Leveraging Constraint Violation Signals for Action Constrained Reinforcement Learning](https://doi.org/10.1609/aaai.v39i15.33714) | AAAI | 2025 |
| 7 | Background · mean-flow one-step generator | [Mean Flows for One-step Generative Modeling](https://openreview.net/forum?id=uWj4s7rMnR) | NeurIPS | 2025 |
| 8 | Background · shortcut one-step diffusion | [One Step Diffusion via Shortcut Models](https://openreview.net/forum?id=OlzB6LnXcS) | ICLR | 2025 |
| 9 | truncated distributions, hit-and-run, stochastic policies | [Improving Stochastic Action-Constrained Reinforcement Learning via Truncated Distributions](https://doi.org/10.1609/aaai.v40i30.39758) | AAAI | 2026 |
| 10 | physics-aligned finite maps, learned recovery after each step | [Physics-Aligned Finite Maps: Recasting Physics-Constrained Generation as Next-State Prediction](https://arxiv.org/abs/2612.29840) | arXiv | 2026 |
| 11 | physics-informed diffusion distillation | [Physics-Informed Distillation of Diffusion Models for PDE-Constrained Generation](https://proceedings.mlr.press/v306/zhang26gl.html) | ICML | 2026 |
| 12 | PMosFM one-step feasible-coordinate transport | [PMosFM: Preconditioned Manifold Matching for One-Step Physics-Constrained Generation](https://arxiv.org/abs/2609.40287) | arXiv | 2026 |
| 13 | physics-informed generator distillation | [Ultra Fast PDE Solving via Physics Guided Few-step Diffusion](https://arxiv.org/abs/2602.03627) | NeurIPS | 2026 |

[Back to contents](#contents) · [All categories](../../README.md#browse-papers)

<a name="32-autoregressive-generation"></a>

## 5.2 Autoregressive Generation

| # | Keywords | Paper | Venue | Year |
|---:|---|---|---|---:|
| 1 | constrained beam search | [Guided open vocabulary image captioning with constrained beam search](https://aclanthology.org/D17-1098/) | EMNLP | 2017 |
| 2 | grid beam search, lexical coverage | [Lexically Constrained Decoding for Sequence Generation Using Grid Beam Search](https://doi.org/10.18653/v1/P17-1141) | ACL | 2017 |
| 3 | lexically constrained decoding | [Fast lexically constrained decoding with dynamic beam allocation for neural machine translation](https://aclanthology.org/N18-1119/) | NAACL | 2018 |
| 4 | Metropolis-Hastings constrained text sampling | [CGMH: Constrained Sentence Generation by Metropolis-Hastings Sampling](https://arxiv.org/abs/1811.10996) | AAAI | 2019 |
| 5 | gradient-guided language generation | [Plug and play language models: A simple approach to controlled text generation](https://openreview.net/forum?id=H1edEyBKDS) | ICLR | 2020 |
| 6 | predicate-logic constrained decoding | [NeuroLogic Decoding: (Un)supervised Neural Text Generation with Predicate Logic Constraints](https://doi.org/10.18653/v1/2021.naacl-main.339) | NAACL | 2021 |
| 7 | gradient-based constrained LM sampling | [Gradient-Based Constrained Sampling from Language Models](https://arxiv.org/abs/2205.12558) | EMNLP | 2022 |
| 8 | grammar-constrained decoding | [Grammar-Constrained Decoding for Structured NLP Tasks without Finetuning](https://doi.org/10.18653/v1/2023.emnlp-main.674) | EMNLP | 2023 |
| 9 | Ctrl-G completion probabilities under a distilled model | [Adaptable Logical Control for Large Language Models](https://proceedings.neurips.cc/paper_files/paper/2024/hash/d15c16cf5619a2b1606da5fc88e3f1a9-Abstract-Conference.html) | NeurIPS | 2024 |
| 10 | grammar-aligned unbiased LLM decoding | [Grammar-Aligned Decoding](https://proceedings.neurips.cc/paper_files/paper/2024/hash/2bdc2267c3d7d01523e2e17ac0a754f3-Abstract-Conference.html) | NeurIPS | 2024 |
| 11 | MCMC constrained LM sampling | [Constrained Sampling for Language Models Should Be Easy: An MCMC Perspective](https://proceedings.neurips.cc/paper_files/paper/2025/hash/5681251fa039cf49d6d11b906eded1b3-Abstract-Conference.html) | NeurIPS | 2025 |
| 12 | logical-circuit constrained resampling | [Controllable Generation via Locally Constrained Resampling](https://proceedings.iclr.cc/paper_files/paper/2025/hash/d98ce7a82af78cd02968e79ea3fe89e8-Abstract-Conference.html) | ICLR | 2025 |
| 13 | correctness-guaranteed code constrained decoding | [Correctness-Guaranteed Code Generation via Constrained Decoding](https://proceedings.colm.cc/paper_files/paper/2025/hash/a63ce8e6867a1bf4b4ca62e5077814d9-Abstract-Conference.html) | COLM | 2025 |
| 14 | weighted rejection and sequential Monte Carlo | [Fast Controlled Generation from Language Models with Adaptive Weighted Rejection Sampling](https://openreview.net/forum?id=3BmPSFAdq3) | COLM | 2025 |
| 15 | flexible efficient grammar-constrained decoding | [Flexible and Efficient Grammar-Constrained Decoding](https://proceedings.mlr.press/v267/park25l.html) | ICML | 2025 |
| 16 | ChopChop semantic prefix pruning | [ChopChop: A Programmable Framework for Semantically Constraining the Output of Language Models](https://doi.org/10.1145/3776708) | POPL | 2026 |
| 17 | CARS invalid-prefix adaptive rejection | [Constrained Adaptive Rejection Sampling](https://proceedings.mlr.press/v306/parys26a.html) | ICML | 2026 |
| 18 | substring copying, byte-level suffix automata, token boundaries | [Copying Verbatim Is Not Trivial: Token Misalignment in Substring-Constrained Decoding](https://arxiv.org/abs/2612.28536) | arXiv | 2026 |
| 19 | decode-time grammar fragment refinement | [Decode-Time Grammars: Constrained LLM Generation over a Refinement Order of Grammar Fragments](https://arxiv.org/abs/2607.18357) | arXiv | 2026 |
| 20 | exact context–automaton backward recursion | [Exact Regular-Constrained Sampling for Variable-Order Markov Generation](https://arxiv.org/abs/2605.07839) | NeurIPS | 2026 |
| 21 | relational-constraint speculative drafting | [FactorSpec: Serving Exact Relational Constraints as Speculative Drafts](https://arxiv.org/abs/2611.02297) | arXiv | 2026 |
| 22 | formally verified grammar-constrained decoding | [Machine-Checked Grammar-Constrained Decoding](https://arxiv.org/abs/2611.38514) | arXiv | 2026 |
| 23 | global decoding with completion probabilities | [Mitigating Bias in Locally Constrained Decoding via Tractable Proposals](https://proceedings.mlr.press/v306/dang26c.html) | ICML | 2026 |
| 24 | NFA-LM weighted suffix sampling with canonical paths | [Provably Tractable NFA-Constrained Language Generation via HMMs](https://arxiv.org/abs/2609.40185) | arXiv | 2026 |

[Back to contents](#contents) · [All categories](../../README.md#browse-papers)

<a name="33-diffusion-and-flow-based-generation"></a>

## 5.3 Diffusion and Flow-Based Generation

<a name="331-training-based-methods"></a>

### 5.3.1 Training-Based Methods

| # | Keywords | Paper | Venue | Year |
|---:|---|---|---|---:|
| 1 | denoising targets from optimization trajectories | [Aligning Optimization Trajectories with Diffusion Models for Constrained Design Generation](https://doi.org/10.52202/075280-2258) | NeurIPS | 2023 |
| 2 | shortcut DDPM fine-tuning | [Optimizing DDPM Sampling with Shortcut Fine-Tuning](https://proceedings.mlr.press/v202/fan23b.html) | ICML | 2023 |
| 3 | dual constrained training | [Constrained diffusion models via dual training](https://openreview.net/forum?id=Es2Ey2tGmM) | NeurIPS | 2024 |
| 4 | entropy-regularized diffusion control | [Fine-tuning of continuous-time diffusion models as entropy-regularized control](https://arxiv.org/pdf/2402.15194) | arXiv | 2024 |
| 5 | reward gradients for drift correction | [Adjoint Matching: Fine-tuning Flow and Diffusion Generative Models with Memoryless Stochastic Optimal Control](https://proceedings.iclr.cc/paper_files/paper/2025/hash/852f50969a9e523ec41d26f2f68bd456-Abstract-Conference.html) | ICLR | 2025 |
| 6 | constrained diffusion composition | [Composition and alignment of diffusion models using constrained learning](https://proceedings.neurips.cc/paper_files/paper/2025/file/1af991de2d4c4e679bcc5d9e23ac6bae-Paper-Conference.pdf) | NeurIPS | 2025 |
| 7 | DDAT denoising projection with optional training projection | [DDAT: Diffusion Policies Enforcing Dynamically Admissible Robot Trajectories](https://www.roboticsproceedings.org/rss21/p078.html) | RSS | 2025 |
| 8 | physics-informed diffusion training | [Physics-Informed Diffusion Models](https://proceedings.iclr.cc/paper_files/paper/2025/hash/096347b4efc264ae7f07742fea34af1f-Abstract-Conference.html) | ICLR | 2025 |
| 9 | softly constrained denoiser | [Softly Constrained Denoisers for Diffusion Models](https://arxiv.org/pdf/2512.14980) | arXiv | 2025 |
| 10 | diffusion bridge with a quadratic terminal penalty | [UniDB: A Unified Diffusion Bridge Framework via Stochastic Optimal Control](https://proceedings.mlr.press/v267/zhu25o.html) | ICML | 2025 |
| 11 | calibration to a target statistic | [Calibrating Generative Models to Distributional Constraints](https://proceedings.mlr.press/v306/smith26a.html) | ICML | 2026 |
| 12 | chance-constrained flow optimization | [Chance-Constrained Flow Optimization](https://arxiv.org/abs/2612.05770) | arXiv | 2026 |
| 13 | dual-conditioned score model; ensemble inference | [Constrained Diffusion Models with Primal-Dual Inference](https://arxiv.org/abs/2606.17192) | arXiv | 2026 |
| 14 | sequential augmented-Lagrangian flow fine-tuning | [Constrained Flow Optimization via Sequential Fine-Tuning for Molecular Design](https://proceedings.mlr.press/v306/gutjahr26a.html) | ICML | 2026 |
| 15 | FM-DD endpoint distance; FM-RE membership queries | [Constraint-Aware Flow Matching via Randomized Exploration](https://openreview.net/forum?id=OR4h9WPJhV) | TMLR | 2026 |
| 16 | decision-aligned flow training | [Constraint-Aware Flow Matching: Decision Aligned End-to-End Training for Constrained Sampling](https://arxiv.org/pdf/2605.12754) | arXiv | 2026 |
| 17 | neuro-symbolic constraints-guided diffusion | [Constraints-Guided Diffusion Reasoner for Neuro-Symbolic Learning](https://ojs.aaai.org/index.php/AAAI/article/view/40074) | AAAI | 2026 |
| 18 | MBM++ gradient-conditioned residual updates | [Improved Constrained Generation by Bridging Pretrained Generative Models](https://arxiv.org/abs/2603.06742) | arXiv | 2026 |
| 19 | rollout-trained sampling guidance | [Integration Matters: Rollout-Based Training for Constrained Diffusion Models](https://arxiv.org/abs/2607.14398) | arXiv | 2026 |
| 20 | REPA-P physical supervision of latent features | [Learning to Think in Physics: Breaking Shortcut Learning in Scientific Diffusion via Representation Alignment](https://proceedings.mlr.press/v306/jia26j.html) | ICML | 2026 |
| 21 | normal perturbations and final manifold projection | [Manifold-Aware Perturbations for Constrained Generative Modeling](https://proceedings.mlr.press/v306/keegan26a.html) | ICML | 2026 |
| 22 | endpoint physics residuals; conflict-free gradients | [Physics vs Distributions: Pareto Optimal Flow Matching with Physics Constraints](https://proceedings.iclr.cc/paper_files/paper/2026/hash/a57483b394a3654f4317051e4ce3b2b8-Abstract-Conference.html) | ICLR | 2026 |
| 23 | flow fine-tuning with weak-form PDE residuals | [Physics-Constrained Fine-Tuning of Flow-Matching Models for Generation and Inverse Problems](https://proceedings.iclr.cc/paper_files/paper/2026/hash/e8b782d03c623e3e587fdbcc521dd581-Abstract-Conference.html) | ICLR | 2026 |
| 24 | physics-informed diffusion distillation | [Physics-Informed Distillation of Diffusion Models for PDE-Constrained Generation](https://proceedings.mlr.press/v306/zhang26gl.html) | ICML | 2026 |
| 25 | primal-dual sample-wise constrained flow matching | [Primal-Dual Flow Matching for Sample-Wise Constrained Generation](https://arxiv.org/abs/2610.12699) | NeurIPS | 2026 |
| 26 | sCM-PINN structure-preserving decoder tuning | [Stabilizing Physics-Informed Consistency Models via Structure-Preserving Training](https://doi.org/10.1145/3770855.3819059) | KDD | 2026 |
| 27 | physics-informed generator distillation | [Ultra Fast PDE Solving via Physics Guided Few-step Diffusion](https://arxiv.org/abs/2602.03627) | NeurIPS | 2026 |
| 28 | Flow Expander entropy and verifier fine-tuning | [Verifier-Constrained Flow Expansion for Discovery Beyond the Data](https://proceedings.iclr.cc/paper_files/paper/2026/hash/3317577a5bc887afa8bab810bdf31635-Abstract-Conference.html) | ICLR | 2026 |

[Back to contents](#contents) · [All categories](../../README.md#browse-papers)

<a name="332-geometry-aware-sampling"></a>

### 5.3.2 Geometry-Aware Sampling

<a name="3321-reflected-sampling"></a>

#### Reflected Sampling

| # | Keywords | Paper | Venue | Year |
|---:|---|---|---|---:|
| 1 | barrier/reflected diffusion | [Diffusion Models for Constrained Domains](https://arxiv.org/pdf/2304.05364) | TMLR | 2023 |
| 2 | Metropolis constrained sampling | [Metropolis Sampling for Constrained Diffusion Models](https://openreview.net/forum?id=jzseUq55eP) | NeurIPS | 2023 |
| 3 | reflection-based diffusion | [Reflected diffusion models](https://proceedings.mlr.press/v202/lou23a.html) | ICML | 2023 |
| 4 | Reflected flow matching | [Reflected Flow Matching](https://arxiv.org/pdf/2405.16577) | ICML | 2024 |
| 5 | reflected Schrodinger bridge | [Reflected Schrödinger Bridge for Constrained Generative Modeling](https://arxiv.org/pdf/2401.03228) | UAI | 2024 |
| 6 | specular reflected Langevin | [Score-based constrained generative modeling via Langevin diffusions with boundary conditions](https://arxiv.org/pdf/2510.23985) | arXiv | 2025 |
| 7 | intrinsic-dimension adaptation in reflected diffusion | [Reflected diffusion models adapt to low-dimensional data](https://arxiv.org/abs/2603.24495) | arXiv | 2026 |
| 8 | confined probability-flow ODEs | [Reflected diffusion, no-flux continuity equations and confined Lagrangian flows in bounded domains](https://arxiv.org/abs/2607.28344) | arXiv | 2026 |
| 9 | statistical analysis of reflected diffusion | [Statistical guarantees for denoising reflected diffusion models](https://jmlr.org/papers/v27/25-1588.html) | JMLR | 2026 |

[Back to contents](#contents) · [All categories](../../README.md#browse-papers)

<a name="3322-manifold-sampling"></a>

#### Manifold Sampling

| # | Keywords | Paper | Venue | Year |
|---:|---|---|---|---:|
| 1 | Riemannian diffusion | [Riemannian diffusion models](https://proceedings.neurips.cc/paper_files/paper/2022/hash/123d3e814e257e0781e5d328232ead9b-Abstract-Conference.html) | NeurIPS | 2022 |
| 2 | Riemannian Schrodinger bridge | [Riemannian Diffusion Schrödinger Bridge](https://arxiv.org/pdf/2207.03024) | arXiv | 2022 |
| 3 | manifold score model | [Riemannian score-based generative modelling](https://proceedings.neurips.cc/paper_files/paper/2022/hash/105112d52254f86d5854f3da734a52b4-Abstract-Conference.html) | NeurIPS | 2022 |
| 4 | scalable Riemannian diffusion | [Scaling riemannian diffusion models](https://openreview.net/forum?id=FLTg8uA5xI) | NeurIPS | 2023 |
| 5 | SE(3) protein diffusion | [SE(3) diffusion model with application to protein backbone generation](https://proceedings.mlr.press/v202/yim23a.html) | ICML | 2023 |
| 6 | categorical statistical-manifold flow | [Categorical flow matching on statistical manifolds](https://openreview.net/forum?id=5fybcQZ0g4) | NeurIPS | 2024 |
| 7 | Fisher-geometric flow matching | [Fisher flow matching for generative modeling over discrete data](https://arxiv.org/pdf/2405.14664) | arXiv | 2024 |
| 8 | Riemannian / general-geometry flow matching | [Flow Matching on General Geometries](https://openreview.net/forum?id=g7ohDlTITL) | ICLR | 2024 |
| 9 | Riemannian flow matching for materials | [FlowMM: Generating materials with Riemannian flow matching](https://proceedings.mlr.press/v235/miller24a.html) | ICML | 2024 |
| 10 | Metric / geodesic flow matching | [Metric flow matching for smooth interpolations on the data manifold](https://openreview.net/forum?id=fE3RqiF4Nx) | NeurIPS | 2024 |
| 11 | manifold diffusion and flow framework | [Unified Framework for Diffusion Generative Models in SO(3): Applications in Computer Vision and Astrophysics](https://ojs.aaai.org/index.php/AAAI/article/download/29171/30215) | AAAI | 2024 |
| 12 | OLLA constrained Langevin | [Fast Non-Log-Concave Sampling under Nonconvex Equality and Inequality Constraints with Landing](https://arxiv.org/pdf/2510.22044) | arXiv | 2025 |
| 13 | Riemannian consistency model | [Riemannian Consistency Model](https://proceedings.neurips.cc/paper_files/paper/2025/file/7422317f84e8c83e4c1ad2ff87e1e88e-Paper-Conference.pdf) | NeurIPS | 2025 |
| 14 | Stiefel flow matching for moment constraints | [Stiefel Flow Matching for Moment-Constrained Structure Elucidation](https://proceedings.iclr.cc/paper_files/paper/2025/file/35fdecdf8861bc15110d48fbec3193cf-Paper-Conference.pdf) | ICLR | 2025 |
| 15 | masked velocity preserves observed traces | [An Observation-Constrained Flow-Matching Solver for 3D Seismic Data Reconstruction](https://arxiv.org/abs/2612.28541) | arXiv | 2026 |
| 16 | landing mechanism | [Efficient Diffusion Models under Nonconvex Equality and Inequality Constraints via Landing](https://arxiv.org/pdf/2604.17838) | ICML | 2026 |
| 17 | momentum-splitting manifold score matching | [Enabling Denoising Score Matching Type Training for Manifold Diffusion Model via Momentum and Splitting](https://arxiv.org/abs/2612.02640) | NeurIPS | 2026 |
| 18 | embedded-manifold adjoint Schrödinger bridges | [Hard-Constrained Sampling on Embedded Riemannian Manifolds via Adjoint Schrödinger Bridges](https://arxiv.org/abs/2608.25838) | arXiv | 2026 |
| 19 | physics-embedded rectified flow | [PerFlow: Physics-Embedded Rectified Flow for Efficient Reconstruction and Uncertainty Quantification of Spatiotemporal Dynamics](https://ijcai.org/proceedings/2026/630) | IJCAI | 2026 |
| 20 | polynomial convergence of Riemannian diffusion | [Polynomial Convergence of Riemannian Diffusion Models](https://openreview.net/forum?id=lL0FR3UPhZ) | ICLR | 2026 |
| 21 | hierarchical forecasts, coherent initialization, velocity projection | [Probabilistic End-to-End Hierarchical Forecasting with Conditional Flow Matching](https://arxiv.org/abs/2612.35874) | arXiv | 2026 |
| 22 | SSR-FM Gaussian bridge approximation in local coordinates | [Simulation-Free Schrödinger Bridges on Riemannian Manifolds](https://arxiv.org/abs/2612.17103) | arXiv | 2026 |
| 23 | co-area measure correction for PDE inverse problems | [The Right Measure for Physics-Constrained Generation: A Co-Area Correction for Posterior-Consistent PDE Inverse Problems](https://arxiv.org/abs/2606.04804v4) | arXiv | 2026 |
| 24 | total-variation bounds for Riemannian flow matching | [Total Variation Rates for Riemannian Flow Matching](https://arxiv.org/abs/2602.05174) | NeurIPS | 2026 |

[Back to contents](#contents) · [All categories](../../README.md#browse-papers)

<a name="333-constraint-parameterization"></a>

### 5.3.3 Constraint Parameterization

| # | Keywords | Paper | Venue | Year |
|---:|---|---|---|---:|
| 1 | mirror diffusion | [Mirror Diffusion Models for Constrained and Watermarked Generation](https://openreview.net/forum?id=XPWEtXzlLy) | NeurIPS | 2023 |
| 2 | Variational flow matching for graphs | [Variational flow matching for graph generation](https://proceedings.neurips.cc/paper_files/paper/2024/hash/15b780350b302a1bf9a3bd273f5c15a4-Abstract-Conference.html) | NeurIPS | 2024 |
| 3 | polytope flow via ball homeomorphism | [Flows on convex polytopes](https://arxiv.org/pdf/2503.10232) | arXiv | 2025 |
| 4 | NAMM learned mirror map | [Neural Approximate Mirror Maps for Constrained Diffusion Models](https://proceedings.iclr.cc/paper_files/paper/2025/hash/89b0e466b46292ce0bfe53618aadd3de-Abstract-Conference.html) | ICLR | 2025 |
| 5 | DiffeoCFM pullback-metric coordinate transport | [Riemannian Flow Matching for Brain Connectivity Matrices via Pullback Geometry](https://proceedings.neurips.cc/paper_files/paper/2025/file/5616112a0120c15bf7d47a6bccc21bc3-Paper-Conference.pdf) | NeurIPS | 2025 |
| 6 | categorical endpoint flow maps | [Categorical Flow Maps](https://arxiv.org/pdf/2602.12233) | arXiv | 2026 |
| 7 | DeConFlow, circulation coordinates, leak-preserving mass balance | [Decoupled Conservation Flow Matching for Ambiguous Inverse Problems on Physical Networks](https://arxiv.org/abs/2612.27854) | arXiv | 2026 |
| 8 | gauge flow matching | [Gauge Flow Matching: Efficient Constrained Generative Modeling over General Convex Set and Beyond](https://openreview.net/forum?id=vxq1OnaAMq) | ICLR | 2026 |
| 9 | heavy-tailed mirror flow | [Mirror flow matching with heavy-tailed priors for generative modeling on convex domains](https://proceedings.iclr.cc/paper_files/paper/2026/hash/d33a2d61ff49d6156e0abfd906b23cf1-Abstract-Conference.html) | ICLR | 2026 |
| 10 | PolyFlow feasible convex-combination updates | [PolyFlow: Safe and Efficient Polytope-Constrained Flow Matching with Constraint Embedding and Projection-free Update](https://proceedings.mlr.press/v306/ma26ar.html) | ICML | 2026 |
| 11 | simplex-to-Euclidean map | [Simplex-to-Euclidean Bijections for Categorical Flow Matching](https://arxiv.org/pdf/2510.27480) | AISTATS | 2026 |

[Back to contents](#contents) · [All categories](../../README.md#browse-papers)

<a name="334-guidance-correction-and-search"></a>

<a name="3343-discrete-guidance-decoding-and-repair"></a>

### 5.3.4 Guidance, Correction, and Search

<a name="3341-continuous-guidance"></a>

<a name="3345-bridge-based-sampling"></a>

#### Guidance and Control

| # | Keywords | Paper | Venue | Year |
|---:|---|---|---|---:|
| 1 | first-hitting feasible-set absorption | [First Hitting Diffusion Models for Generating Manifold, Graph and Categorical Data](https://proceedings.neurips.cc/paper_files/paper/2022/file/ae87d80f5a0f3ee5c5643448f9599d1b-Paper-Conference.pdf) | NeurIPS | 2022 |
| 2 | MCG manifold-constraint gradient guidance | [Improving diffusion models for inverse problems using manifold constraints](https://proceedings.neurips.cc/paper_files/paper/2022/hash/a48e5877c7bf86a513950ab23b360498-Abstract-Conference.html) | NeurIPS | 2022 |
| 3 | FlowGrad generative-ODE gradient control | [FlowGrad: Controlling the Output of Generative ODEs with Gradients](https://openaccess.thecvf.com/content/CVPR2023/html/Liu_FlowGrad_Controlling_the_Output_of_Generative_ODEs_With_Gradients_CVPR_2023_paper.html) | CVPR | 2023 |
| 4 | FreeDoM energy-guided conditional sampling | [FreeDoM: Training-Free Energy-Guided Conditional Diffusion Model](https://arxiv.org/abs/2303.09833) | ICCV | 2023 |
| 5 | constrained diffusion bridge | [Learning Diffusion Bridges on Constrained Domains](https://openreview.net/forum?id=WH1yCa0TbB) | ICLR | 2023 |
| 6 | SE(3)-DiffusionFields learned pose costs | [Se (3)-diffusionfields: Learning smooth cost functions for joint grasp and motion optimization through diffusion](https://doi.org/10.1109/ICRA48891.2023.10161569) | ICRA | 2023 |
| 7 | trust sampling | [Constrained Diffusion with Trust Sampling](https://openreview.net/forum?id=dJUb9XRoZI) | NeurIPS | 2024 |
| 8 | D-Flow differentiation through sampling flows | [D-Flow: Differentiating through Flows for Controlled Generation](https://arxiv.org/abs/2402.14017) | ICML | 2024 |
| 9 | universal guidance | [Universal Guidance for Diffusion Models](https://arxiv.org/abs/2302.07121) | ICLR | 2024 |
| 10 | gradient guidance for chance-constrained programming | [A Gradient Guided Diffusion Framework for Chance Constrained Programming](https://openreview.net/forum?id=Flntl1YwZg) | NeurIPS | 2025 |
| 11 | manually bridged diffusion | [Constrained generative modeling with manually bridged diffusion models](https://ojs.aaai.org/index.php/AAAI/article/view/34159) | AAAI | 2025 |
| 12 | discrete diffusion guidance | [Simple Guidance Mechanisms for Discrete Diffusion Models](https://arxiv.org/abs/2412.10193) | ICLR | 2025 |
| 13 | TFG-Flow coordinate gradients / categorical Monte Carlo | [TFG-Flow: Training-free Guidance in Multimodal Generative Flow](https://proceedings.iclr.cc/paper_files/paper/2025/file/aca042ae71283d25b3d063fc011db9e8-Paper-Conference.pdf) | ICLR | 2025 |
| 14 | likelihood-ratio discrete jump-rate guidance | [Unlocking Guidance for Discrete State-Space Diffusion and Flow Models](https://proceedings.iclr.cc/paper_files/paper/2025/file/597254dc45be8c166d3ccf0ba2d56325-Paper-Conference.pdf) | ICLR | 2025 |
| 15 | adaptive dual guidance for discrete diffusion | [AdaDual: Adaptive Dual Guidance for Constrained Discrete Diffusion](https://arxiv.org/abs/2612.00816) | arXiv | 2026 |
| 16 | stochastic-analysis hard-constrained diffusion bridge | [Conditional Diffusion Guidance under Hard Constraint: A Stochastic Analysis Approach](https://arxiv.org/abs/2602.05533) | arXiv | 2026 |
| 17 | conic inference-time flow optimal control | [ConicFlow: Constrained Inference-Time Optimal Control for Flow Matching Models](https://arxiv.org/abs/2610.14307) | arXiv | 2026 |
| 18 | binary-evaluation learned Doob h-function diffusion | [Constrained Diffusion from Binary Evaluations via Learned Doob h-Functions](https://arxiv.org/abs/2611.29779) | arXiv | 2026 |
| 19 | Lagrangian dual flows for residual correction | [Constrained Flow Matching via Lagrangian Dual Flows](https://arxiv.org/abs/2607.04513) | arXiv | 2026 |
| 20 | formal-syntax constrained continuous diffusion | [Continuous Diffusion Models Can Obey Formal Syntax](https://proceedings.mlr.press/v306/kim26b.html) | ICML | 2026 |
| 21 | structural-statistic multiplier guidance | [Feasible Flow Matching for Graph Reconstruction via Within-Sampling Primal-Dual Guidance](https://arxiv.org/abs/2609.32980) | arXiv | 2026 |
| 22 | flow-map terminal reward guidance | [How to Guide Your Flow: Few-Step Alignment via Flow Map Reward Guidance](https://proceedings.mlr.press/v306/huang26ae.html) | ICML | 2026 |
| 23 | LOGDIFF Boolean-circuit score composition | [Logical Guidance for the Exact Composition of Diffusion Models](https://proceedings.mlr.press/v306/alesiani26a.html) | ICML | 2026 |
| 24 | primal-dual expected token-budget guidance | [Primal-Dual Guided Decoding for Constrained Discrete Diffusion](https://arxiv.org/abs/2605.09749) | NeurIPS | 2026 |
| 25 | TOCFlow terminal optimal control | [Terminally constrained flow-based generative models from an optimal control perspective](https://arxiv.org/pdf/2601.09474) | arXiv | 2026 |
| 26 | analysis of guidance in masked discrete diffusion | [What Exactly Does Guidance Do in Masked Discrete Diffusion Models](https://proceedings.iclr.cc/paper_files/paper/2026/hash/a14193e9d9fb0b03af0b717de1cac8ac-Abstract-Conference.html) | ICLR | 2026 |

[Back to contents](#contents) · [All categories](../../README.md#browse-papers)

<a name="3342-continuous-correction"></a>

#### Proposal Restriction and Correction

| # | Keywords | Paper | Venue | Year |
|---:|---|---|---|---:|
| 1 | graph diffusion solvers for combinatorial optimization | [DIFUSCO: Graph-based Diffusion Solvers for Combinatorial Optimization](https://proceedings.neurips.cc/paper_files/paper/2023/hash/0ba520d93c3df592c83a611961314c98-Abstract-Conference.html) | NeurIPS | 2023 |
| 2 | projected diffusion sampling | [Constrained Synthesis with Projected Diffusion Models](https://openreview.net/forum?id=FsdB3I9Y24) | NeurIPS | 2024 |
| 3 | structurally constrained discrete graph diffusion | [Generative Modelling of Structurally Constrained Graphs](https://proceedings.neurips.cc/paper_files/paper/2024/hash/f82385b8804009f9a81e1a30f1ff14e3-Abstract-Conference.html) | NeurIPS | 2024 |
| 4 | continuous MAPF projected diffusion | [Multi-Agent Path Finding in Continuous Spaces with Projected Diffusion Models](https://arxiv.org/pdf/2412.17993) | arXiv | 2024 |
| 5 | CoCoGen physical-residual gradient correction | [CoCoGen: Physically Consistent and Conditioned Score-Based Generative Models for Forward and Inverse Problems](https://doi.org/10.1137/24m1636071) | SIAM J. Sci. Comput. | 2025 |
| 6 | Constrained Diffusers, projection and primal-dual corrections | [Constrained Diffusers for Safe Planning and Control](https://doi.org/10.52202/085713-1174) | NeurIPS | 2025 |
| 7 | CDD constrained discrete sampling | [Constrained Discrete Diffusion](https://arxiv.org/pdf/2503.09790) | NeurIPS | 2025 |
| 8 | CPS time-weighted posterior-mean penalty | [Constrained Posterior Sampling: Time Series Generation with Hard Constraints](https://proceedings.neurips.cc/paper_files/paper/2025/file/9b01c4a7d3fc49875dad3c13848bcd9e-Paper-Conference.pdf) | NeurIPS | 2025 |
| 9 | CTDF mixed-type constraint correction | [Constrained Tabular Diffusion for Finance](https://doi.org/10.1145/3768292.3770358) | ICAIF | 2025 |
| 10 | DDAT denoising projection with optional training projection | [DDAT: Diffusion Policies Enforcing Dynamically Admissible Robot Trajectories](https://www.roboticsproceedings.org/rss21/p078.html) | RSS | 2025 |
| 11 | DPCC, trajectory projection, tightened state constraints | [Diffusion Predictive Control with Constraints](https://proceedings.mlr.press/v283/romer25a.html) | L4DC | 2025 |
| 12 | DP constrained inference for diffusion LLMs | [DINGO: Constrained Inference for Diffusion LLMs](https://proceedings.neurips.cc/paper_files/paper/2025/hash/eb17a2030d1bd4a1bd29531bcd626705-Abstract-Conference.html) | NeurIPS | 2025 |
| 13 | fast constrained sampling | [Fast constrained sampling in pre-trained diffusion models](https://openreview.net/forum?id=3kVM0m60Q5) | NeurIPS | 2025 |
| 14 | ECI extrapolation-correction-interpolation | [Gradient-Free Generation for Hard-Constrained Systems](https://arxiv.org/pdf/2412.01786) | ICLR | 2025 |
| 15 | LLE inverse-algorithm extrapolation | [Improving Diffusion-based Inverse Algorithms under Few-Step Constraint via Linear Extrapolation](https://openreview.net/forum?id=EGYwfs4XhI) | NeurIPS | 2025 |
| 16 | CDIM constrained update | [Linearly Constrained Diffusion Implicit Models](https://openreview.net/forum?id=TYGDG9zEML) | NeurIPS | 2025 |
| 17 | LoMAP local projection | [Local Manifold Approximation and Projection for Manifold-Aware Diffusion Planning](https://openreview.net/forum?id=EHG5Iv1mmb) | ICML | 2025 |
| 18 | Neural SHAKE manifold projection | [Neural SHAKE: Geometric Constraints in Neural Differential Equations](https://jcheminf.biomedcentral.com/counter/pdf/10.1186/s13321-025-01053-w) | Journal of Cheminformatics | 2025 |
| 19 | Euclidean / KL neuro-symbolic correction | [Neuro-Symbolic Generative Diffusion Models for Physically Grounded, Robust, and Safe Generation](https://proceedings.mlr.press/v288/christopher25a.html) | NeuS | 2025 |
| 20 | PCFM physics correction | [Physics-Constrained Flow Matching: Sampling Generative Models with Hard Constraints](https://openreview.net/forum?id=cf4etwjY7n) | NeurIPS | 2025 |
| 21 | SafeDiffuser barrier constraints during sampling | [SafeDiffuser: Safe Planning with Diffusion Probabilistic Models](https://proceedings.iclr.cc/paper_files/paper/2025/file/f95606d8e870020085990d9650b4f2a1-Paper-Conference.pdf) | ICLR | 2025 |
| 22 | projected multi-robot diffusion | [Simultaneous Multi-Robot Motion Planning with Projected Diffusion Models](https://proceedings.mlr.press/v267/liang25e.html) | ICML | 2025 |
| 23 | latent proximal correction | [Training-Free Constrained Generation With Stable Diffusion Models](https://openreview.net/forum?id=TrNB08KuHK) | NeurIPS | 2025 |
| 24 | training-aligned flow-matching safety enforcement | [ActSafeGuard: Differentiable and Training-Aligned Constraint Enforcement for Flow-Matching Policies](https://arxiv.org/abs/2609.11697) | arXiv | 2026 |
| 25 | MeanFlow arbitrary-step CBF safe planning | [ASAP: Arbitrary-Step Safe Planning with MeanFlow and Control Barrier Functions](https://arxiv.org/abs/2611.41794) | arXiv | 2026 |
| 26 | collision correction with noise interpolation | [CCFM: Collision-Constrained Flow Matching for Safety-Critical Scenario Generation](https://eccv.ecva.net/virtual/2026/poster/5969) | ECCV | 2026 |
| 27 | masked discrete diffusion for integer programming | [CGMD-IP: Masked Discrete Diffusion over Partial Assignments for Integer Programming](https://arxiv.org/abs/2612.04722) | arXiv | 2026 |
| 28 | CCFM probabilistic noisy-state correction | [Chance-constrained Flow Matching for High-Fidelity Constraint-aware Generation](https://arxiv.org/pdf/2509.25157) | NeurIPS | 2026 |
| 29 | localized feedback for diffusion code repair | [Constrained Code Generation with Diffusion Language Models](https://arxiv.org/abs/2605.16829) | NeurIPS | 2026 |
| 30 | finite-automata constrained diffusion LM decoding | [Constrained Decoding for Diffusion Language Models via Efficient Inference over Finite Automata](https://arxiv.org/abs/2607.07026) | NeurIPS | 2026 |
| 31 | grammar-constrained masked diffusion decoding | [Constrained Decoding of Diffusion LLMs with Context-Free Grammars](https://proceedings.iclr.cc/paper_files/paper/2026/hash/a1622fc2f8e37ea5fc696d1c13861c36-Abstract-Conference.html) | ICLR | 2026 |
| 32 | stochastic proximal constrained diffusion with consensus ADMM | [Constrained Diffusion for Protein Design with Hard Structural Constraints](https://openreview.net/forum?id=kkvqVRu2Zy) | ICLR | 2026 |
| 33 | factor-graph exact decoding for diffusion LLMs | [Constraints Are Graphs, Not Chains: Exact Decoding for Diffusion Language Models](https://arxiv.org/abs/2609.32900) | arXiv | 2026 |
| 34 | compiled context-parameterized DLM decoding | [DConstrain: Compiling Context-Parameterized Transitions for Diffusion Language Model Constrained Decoding](https://arxiv.org/abs/2610.30920) | arXiv | 2026 |
| 35 | efficient grammar-constrained DLM decoding | [Dgrammar: Efficient Constrained Decoding for DLMs](https://doi.org/10.18653/2026.aacl-long.225) | IJCNLP-AACL | 2026 |
| 36 | DiRecT constrained clean-endpoint solves | [DiRecT: Safe Diffusion-Based Planning via Receding-Horizon Denoising](https://arxiv.org/abs/2606.15359) | NeurIPS | 2026 |
| 37 | adaptive projection-budget scheduling | [Enforcing Constraints in Generative Sampling via Adaptive Correction Scheduling](https://arxiv.org/abs/2605.11214) | arXiv | 2026 |
| 38 | EPIC memoized grammar completion checks | [EPIC: Efficient and Parallel Inference under CFG Constraints for Diffusion Language Models](https://arxiv.org/abs/2606.00722) | arXiv | 2026 |
| 39 | FAST-DIPS measurement correction | [FAST-DIPS: Adjoint-Free Analytic Steps and Hard-Constrained Likelihood Correction for Diffusion-Prior Inverse Problems](https://openreview.net/forum?id=voMeZVAkKL) | ICLR | 2026 |
| 40 | structural-statistic multiplier guidance | [Feasible Flow Matching for Graph Reconstruction via Within-Sampling Primal-Dual Guidance](https://arxiv.org/abs/2609.32980) | arXiv | 2026 |
| 41 | future-aware discrete diffusion compiled guidance | [Grab a Coffee: Future-Aware Guidance for Discrete Diffusion with Compiled Objectives](https://arxiv.org/abs/2609.35924) | arXiv | 2026 |
| 42 | MaxSMT graph correction | [Hard-Constrained Graph Generation with Discrete-Projection Diffusion](https://proceedings.mlr.press/v306/zhang26fh.html) | ICML | 2026 |
| 43 | HardFlow constrained endpoint solve with a scaled flow update | [HardFlow: Hard-Constrained Sampling for Flow-Matching Models via Trajectory Optimization](https://arxiv.org/pdf/2511.08425) | IEEE TPAMI | 2026 |
| 44 | Gaussian conditioning of the final transition on linear equalities | [Learning Deep Generative Models under Hard Linear Equality Constraints](https://starai.cs.ucla.edu/papers/LiNeSy26.pdf) | NeSy | 2026 |
| 45 | safe flow-matching robot policies from binary oracles | [Learning Safe Flow Matching Robot Policies from Binary Feasibility Oracles](https://arxiv.org/abs/2610.40075) | arXiv | 2026 |
| 46 | lookahead-then-verify CFG diffusion LLM decoding | [Lookahead-then-Verify: Reliable Constrained Decoding for Diffusion LLMs under Context-Free Grammars](https://doi.org/10.1145/3832146) | PACMSE | 2026 |
| 47 | minimal trajectory intervention for flow matching | [MintFlow: Minimal Trajectory Intervention for Constrained Flow Matching](https://arxiv.org/abs/2610.02260v2) | arXiv | 2026 |
| 48 | DeGG-Flow agent-wise velocity constraints for a shared bound | [Multi-Agent Flow Matching with Decoupled Generative Guidance](https://arxiv.org/abs/2609.38133) | arXiv | 2026 |
| 49 | predict-project-renoise sampling | [Predict-Project-Renoise: Sampling Diffusion Models under Hard Constraints](https://arxiv.org/abs/2601.21033) | NeurIPS | 2026 |
| 50 | ProjFlow kinematics-aware endpoint projection | [ProjFlow: Projection Sampling with Flow Matching for Zero-Shot Exact Spatial Motion Control](https://arxiv.org/abs/2602.22742) | CVPR | 2026 |
| 51 | constricting barrier-function control | [Provably Safe Generative Sampling with Constricting Barrier Functions](https://arxiv.org/abs/2602.21429) | arXiv | 2026 |
| 52 | SAD-Flower delayed virtual control in continuous flow | [SAD-Flower: Flow Matching for Safe, Admissible, and Dynamically Consistent Planning](https://proceedings.mlr.press/v306/huang26t.html) | ICML | 2026 |
| 53 | SafeFlowMatcher CBF correction | [SafeFlowMatcher: Safe and Fast Planning Using Flow Matching with Control Barrier Functions](https://openreview.net/forum?id=refcXHU1Nh) | ICLR | 2026 |
| 54 | SearchDiff candidate selection and token edits | [Search-Augmented Masked Diffusion Models for Constrained Generation](https://arxiv.org/abs/2602.02727) | NeurIPS | 2026 |
| 55 | split augmented Langevin projection | [Strictly Constrained Generative Modeling via Split Augmented Langevin Sampling](https://openreview.net/forum?id=aDJcWNmfce) | ICLR | 2026 |
| 56 | trajectory-exact twisted masked diffusion decoding | [Twist, Don't Tilt: Trajectory-Exact Constrained Decoding for Masked Diffusion Models](https://arxiv.org/abs/2609.35609) | arXiv | 2026 |

[Back to contents](#contents) · [All categories](../../README.md#browse-papers)

<a name="3344-candidate-and-path-search"></a>

#### Candidate Search and Particle Sampling

| # | Keywords | Paper | Venue | Year |
|---:|---|---|---|---:|
| 1 | twisted SMC conditional diffusion sampling | [Practical and Asymptotically Exact Conditional Sampling in Diffusion Models](https://proceedings.neurips.cc/paper_files/paper/2023/file/63e8bc7bbf1cfea36d1d1b6538aecce5-Paper-Conference.pdf) | NeurIPS | 2023 |
| 2 | SCG rule-loss candidate selection | [Symbolic Music Generation with Non-Differentiable Rule Guided Diffusion](https://proceedings.mlr.press/v235/huang24g.html) | ICML | 2024 |
| 3 | Feynman-Kac inference-time diffusion steering | [A General Framework for Inference-time Scaling and Steering of Diffusion Models](https://proceedings.mlr.press/v267/singhal25b.html) | ICML | 2025 |
| 4 | SVDD soft value-weighted candidate decoding | [Derivative-Free Guidance in Continuous and Discrete Diffusion Models with Soft Value-based Decoding](https://proceedings.neurips.cc/paper_files/paper/2025/file/899af0d66d8850318a20781484416152-Paper-Conference.pdf) | NeurIPS | 2025 |
| 5 | TreeG derivative-free sampling-path search | [Training-Free Guidance Beyond Differentiability: Scalable Path Steering with Tree Search in Diffusion and Flow Models](https://proceedings.neurips.cc/paper_files/paper/2025/file/6a14c7f9fb3f42645cfa6bd5aa446819-Paper-Conference.pdf) | NeurIPS | 2025 |
| 6 | PU-learned asymptotically exact negative guidance | [Asymptotically Exact Negative Guidance of Diffusion Models via Positive-Unlabeled Learning](https://arxiv.org/abs/2610.19802v2) | NeurIPS | 2026 |
| 7 | SearchDiff candidate selection and token edits | [Search-Augmented Masked Diffusion Models for Constrained Generation](https://arxiv.org/abs/2602.02727) | NeurIPS | 2026 |
| 8 | theoretical guarantees for SMC diffusion guidance | [Theoretical Guarantees for SMC-Guided Diffusion Sampling](https://arxiv.org/abs/2607.04780v2) | arXiv | 2026 |
| 9 | trajectory-exact twisted masked diffusion decoding | [Twist, Don't Tilt: Trajectory-Exact Constrained Decoding for Masked Diffusion Models](https://arxiv.org/abs/2609.35609) | arXiv | 2026 |
| 10 | UA-SMC, uncertainty-dependent particle weights, terminal indicator | [Uncertainty-Aware Sequential Monte Carlo for Hard-Constrained Diffusion](https://arxiv.org/abs/2612.29660) | arXiv | 2026 |

[Back to contents](#contents) · [All categories](../../README.md#browse-papers)

<a name="34-hybrid-generation-pipelines"></a>

## 5.4 Hybrid Generation Pipelines

| # | Keywords | Paper | Venue | Year |
|---:|---|---|---|---:|
| 1 | diffusion warm starts for nonlinear trajectory optimization | [DiffuSolve: Diffusion-based Solver for Non-convex Trajectory Optimization](https://proceedings.mlr.press/v283/li25a.html) | L4DC | 2025 |
| 2 | endpoint-conditioned GP source; guided flow targets | [ConFlow: Constraints-Guided Learning with Flow Matching for Motion Generation](https://arxiv.org/abs/2607.14424) | arXiv | 2026 |
| 3 | decision-aligned flow training | [Constraint-Aware Flow Matching: Decision Aligned End-to-End Training for Constrained Sampling](https://arxiv.org/pdf/2605.12754) | arXiv | 2026 |
| 4 | continuous-latent diffusion for contextual CO | [Diffusion on a Continuous Latent Space for Contextual Combinatorial Optimization](https://arxiv.org/abs/2612.03562) | arXiv | 2026 |
| 5 | valence generation; charge filter; crystal diffusion | [Enhancing materials discovery with valence-constrained design in generative modeling](https://www.nature.com/articles/s43588-026-01037-2) | Nat. Comput. Sci. | 2026 |
| 6 | flow-proposed flyby legs; residual screening and tour verification | [Flow Matching-Based Surrogate Model for Solar-Perturbed Lunar Flyby Tours](https://arxiv.org/abs/2612.03631) | arXiv | 2026 |
| 7 | latent spherical flow policy for combinatorial RL | [Latent Spherical Flow Policy for Reinforcement Learning with Combinatorial Actions](https://proceedings.mlr.press/v306/kong26e.html) | ICML | 2026 |
| 8 | coupled projection for joint diffusion generation | [Projected Coupled Diffusion for Test-Time Constrained Joint Generation](https://proceedings.iclr.cc/paper_files/paper/2026/hash/d3831fa12e608fc9f7690e05b599e69e-Abstract-Conference.html) | ICLR | 2026 |
| 9 | retrieval-guided diffusion noise optimization | [Towards Highly-Constrained Human Motion Generation with Retrieval-Guided Diffusion Noise Optimization](https://openaccess.thecvf.com/content/CVPR2026/html/Liu_Towards_Highly-Constrained_Human_Motion_Generation_with_Retrieval-Guided_Diffusion_Noise_Optimization_CVPR_2026_paper.html) | CVPR | 2026 |

[Back to contents](#contents) · [All categories](../../README.md#browse-papers)

[Back to top](#5-hard-constrained-generation) · [All categories](../../README.md#browse-papers)
