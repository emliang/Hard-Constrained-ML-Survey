<a name="2-hard-constrained-prediction"></a>

# 4. Hard-Constrained Prediction

[Home](../../README.md#browse-papers) · [Related Surveys](surveys.md) · [Hard-Constrained Generation](generation.md) · [Applications and Evaluation](applications.md)

Paper lists follow the companion survey. Papers may appear in multiple categories.

## Contents

- [4.1 Training-Based Approaches](#41-training-based-approaches)
  - [4.1.1 Soft-Penalty Training](#411-soft-penalty-training)
  - [4.1.2 Lagrangian-Based Training](#412-lagrangian-based-training)
  - [4.1.3 Verification-Guided Training](#413-verification-guided-training)
- [4.2 Structured NN Layers](#42-structured-nn-layers)
  - [4.2.1 Explicit Feasibility Layers](#421-explicit-feasibility-layers)
  - [4.2.2 Equality Completion Layers](#422-equality-completion-layers)
  - [4.2.3 Optimization-Based Layers](#423-optimization-based-layers)
- [4.3 Constraint Parameterization](#43-constraint-parameterization)
  - [4.3.1 Feasible Combinations](#431-feasible-combinations)
  - [4.3.2 Feasible Distributions](#432-feasible-distributions)
  - [4.3.3 Global Feasible-Set Maps](#433-global-feasible-set-maps)
- [4.4 Post-Processing Approaches](#44-post-processing-approaches)
  - [4.4.1 Warm-Start Methods](#441-warm-start-methods)
  - [4.4.2 Projection-Based Correction](#442-projection-based-correction)
  - [4.4.3 Projection-Analogous Correction](#443-projection-analogous-correction)
- [4.5 Hybrid Pipelines](#45-hybrid-pipelines)

<a name="21-training-based-approaches"></a>

## 4.1 Training-Based Approaches

<a name="211-soft-penalty-training"></a>

### 4.1.1 Soft-Penalty Training

| # | Keywords | Paper | Venue | Year |
|---:|---|---|---|---:|
| 1 | differentiable logical-violation loss | [DL2: Training and Querying Neural Networks with Logic](https://proceedings.mlr.press/v97/fischer19a.html) | ICML | 2019 |
| 2 | constraint-aware iterative target supervision | [Teaching the Old Dog New Tricks: Supervised Learning with Constraints](https://arxiv.org/abs/2002.10766) | arXiv | 2020 |
| 3 | AC-OPF physics-informed residuals | [Physics-Informed Neural Networks for AC Optimal Power Flow](https://arxiv.org/pdf/2110.02672) | arXiv | 2021 |
| 4 | DC-OPF worst-case PINN | [Physics-informed neural networks for minimising worst-case violations in DC optimal power flow](https://doi.org/10.1109/SmartGridComm51999.2021.9632308) | SmartGridComm | 2021 |
| 5 | iterative constrained regression supervision | [Iterative Supervised Learning for Regression with Constraints](https://arxiv.org/abs/2201.06529) | arXiv | 2022 |
| 6 | worst-case violation training | [Minimizing worst-case violations of neural networks](https://arxiv.org/pdf/2212.10930) | arXiv | 2022 |
| 7 | violation-driven data enrichment | [Enriching neural network training dataset to improve worst-case performance guarantees](https://doi.org/10.1109/PowerTech55446.2023.10202770) | PowerTech | 2023 |
| 8 | alpha-CROWN penalty on worst-case violation bounds | [Neural Networks for AC Optimal Power Flow: Improving Worst-Case Guarantees during Training](https://arxiv.org/pdf/2510.23196) | arXiv | 2025 |
| 9 | LibrAx, violation-dependent objective weight, rounded candidates | [Learning to Control Feasibility-Objective Trade-off for Integer Linear Programs](https://arxiv.org/abs/2612.34301) | arXiv | 2026 |

[Back to contents](#contents) · [All categories](../../README.md#browse-papers)

<a name="212-lagrangian-based-training"></a>

### 4.1.2 Lagrangian-Based Training

| # | Keywords | Paper | Venue | Year |
|---:|---|---|---|---:|
| 1 | KKT updates for linearized training equalities | [Imposing Hard Constraints on Deep Networks: Promises and Limitations](https://arxiv.org/abs/1706.02025) | arXiv | 2017 |
| 2 | Lagrangian-dual OPF prediction | [Predicting AC optimal power flows: Combining deep learning and Lagrangian dual methods](https://ojs.aaai.org/index.php/AAAI/article/view/5403) | AAAI | 2020 |
| 3 | stochastic augmented-Lagrangian training | [Training Neural Networks under Physical Constraints Using a Stochastic Augmented Lagrangian Approach](https://arxiv.org/abs/2009.07330) | arXiv | 2020 |
| 4 | log-barrier constrained training | [Constrained deep networks: Lagrangian optimization via log-barrier extensions](https://doi.org/10.23919/EUSIPCO55093.2022.9909927) | EUSIPCO | 2022 |
| 5 | nonconvex constrained learning | [Constrained learning with non-convex losses](https://doi.org/10.1109/TIT.2022.3187948) | IEEE TIT | 2023 |
| 6 | resilient constrained learning | [Resilient constrained learning](https://openreview.net/forum?id=h0RVoZuUl6) | NeurIPS | 2023 |
| 7 | self-supervised primal-dual learning | [Self-supervised primal-dual learning for constrained optimization](https://ojs.aaai.org/index.php/AAAI/article/view/25520) | AAAI | 2023 |
| 8 | dual Lagrangian conic optimization | [Dual Lagrangian learning for conic optimization](https://openreview.net/forum?id=gN1iKwxlL5) | NeurIPS | 2024 |
| 9 | near-optimal constrained learning | [Near-Optimal Solutions of Constrained Learning Problems](https://openreview.net/forum?id=fDaLmkdSKU) | ICLR | 2024 |
| 10 | functional risk-constrained duality | [Strong Duality Relations in Nonconvex Risk-Constrained Learning](https://arxiv.org/pdf/2312.01110) | arXiv | 2024 |
| 11 | augmented-Lagrangian constrained learning | [AL-CoLe: Augmented Lagrangian for Constrained Learning](https://arxiv.org/pdf/2510.20995) | arXiv | 2025 |
| 12 | pointwise-constrained OPF learning | [Learning Optimal Power Flow with Pointwise Constraints](https://arxiv.org/pdf/2510.20777) | arXiv | 2025 |
| 13 | statistical equality constraints | [Learning with Statistical Equality Constraints](https://arxiv.org/pdf/2511.14320) | arXiv | 2025 |
| 14 | Lagrangian-augmented neural network | [Enforcing Domain Constraints Through Lagrangian Primal-Dual Learning](https://link.springer.com/content/pdf/10.1007/s00521-026-11880-z.pdf) | Neural Comput. Appl. | 2026 |

[Back to contents](#contents) · [All categories](../../README.md#browse-papers)

<a name="213-verification-guided-training"></a>

### 4.1.3 Verification-Guided Training

| # | Keywords | Paper | Venue | Year |
|---:|---|---|---|---:|
| 1 | MIP neural verification | [Evaluating robustness of neural networks with mixed integer programming](https://arxiv.org/pdf/1711.07356) | arXiv | 2017 |
| 2 | ReLU stability for verification | [Training for faster adversarial robustness verification via inducing ReLU stability](https://arxiv.org/pdf/1809.03008) | arXiv | 2018 |
| 3 | nonlinear-spec verification | [Verification of non-linear specifications for neural networks](https://arxiv.org/pdf/1902.09592) | arXiv | 2019 |
| 4 | constraint-limit calibration | [DeepOPF+: A deep neural network approach for DC optimal power flow for ensuring feasibility](https://doi.org/10.1109/SmartGridComm47815.2020.9303017) | SmartGridComm | 2020 |
| 5 | regional derivative certificates via second-order cones | [Hard Shape-Constrained Kernel Machines](https://proceedings.neurips.cc/paper/2020/hash/03fa2f7502f5f6b9169e67d17cbf51bb-Abstract.html) | NeurIPS | 2020 |
| 6 | OPF worst-case certificates | [Learning optimal power flow: Worst-case guarantees for neural networks](https://doi.org/10.1109/SmartGridComm47815.2020.9302963) | SmartGridComm | 2020 |
| 7 | Beta-CROWN bound propagation | [Beta-CROWN: Efficient bound propagation with per-neuron split constraints for complete and incomplete neural network verification](https://proceedings.neurips.cc/paper/2021/hash/fac7fead96dafceaf80c1daffeae82a4-Abstract.html) | NeurIPS | 2021 |
| 8 | offline parameter repair | [Provable repair of deep neural networks](https://dl.acm.org/doi/10.1145/3453483.3454064) | PLDI | 2021 |
| 9 | power-system NN verification | [Verification of neural network behaviour: Formal guarantees for power system applications](https://doi.org/10.1109/TSG.2020.3009401) | IEEE TSG | 2021 |
| 10 | input-output specification training | [Learning neural networks under input-output specifications](https://doi.org/10.23919/ACC53348.2022.9867571) | ACC | 2022 |
| 11 | parameter-level SDP certificate | [Neural Network Training under Semidefinite Constraints](https://arxiv.org/abs/2201.00632) | arXiv | 2022 |
| 12 | SDP robustness certificate | [Safety verification and robustness analysis of neural networks via quadratic constraints and semidefinite programming](https://doi.org/10.1109/TAC.2020.3046193) | IEEE TAC | 2022 |
| 13 | REASSURE localized patch networks | [Sound and Complete Neural Network Repair with Minimality and Locality Guarantees](https://openreview.net/forum?id=xS8AMYiEav3) | ICLR | 2022 |
| 14 | counterexample-guided network repair | [A Robust Optimisation Perspective on Counterexample-Guided Repair of Neural Networks](https://proceedings.mlr.press/v202/boetius23a.html) | ICML | 2023 |
| 15 | architecture-preserving repair | [Architecture-preserving provable repair of deep neural networks](https://dl.acm.org/doi/10.1145/3591238) | POPL | 2023 |
| 16 | verified preventive constraint tightening | [Ensuring DNN Solution Feasibility for Optimization Problems with Linear Constraints](https://openreview.net/forum?id=QVcDQJdFTG) | ICLR | 2023 |
| 17 | POLICE linear enforcement | [POLICE: Provably optimal linear constraint enforcement for deep neural networks](https://doi.org/10.1109/ICASSP49357.2023.10096520) | ICASSP | 2023 |
| 18 | provable parameter editing | [Provable Editing of Deep Neural Networks using Parametric Linear Relaxation](https://openreview.net/forum?id=IGhpUd496D) | NeurIPS | 2024 |
| 19 | multi-region affine enforcement | [mPOLICE: Provable Enforcement of Multi-Region Affine Constraints in Deep Neural Networks](https://arxiv.org/pdf/2502.02434) | arXiv | 2025 |
| 20 | provable input-output specification repair | [Provable Repair of Deep Neural Network Defects by Preimage Synthesis and Property Refinement](https://arxiv.org/abs/2511.07741) | CCS | 2025 |
| 21 | hybrid-zonotope safe training | [Provably-safe neural network training using hybrid zonotope reachability analysis](https://doi.org/10.1109/CDC57313.2025.11312423) | CDC | 2025 |
| 22 | localized safety certificate repair | [Ensuring Deployment-Time Safety of Neural Network Controlled Systems via Localized Certificate Repair](https://arxiv.org/abs/2611.33813) | NeurIPS | 2026 |
| 23 | enumeration-guided Hamilton-Jacobi certificates | [Enumeration-Guided Training of Neural Hamilton-Jacobi Safety Certificates](https://arxiv.org/abs/2610.27870) | arXiv | 2026 |
| 24 | PSPO, shield-certified greedy actions, policy updates | [Provably Safe Policy Optimisation: Formal Safety Guarantees for Greedy Policy Deployment without Test-Time Shielding](https://arxiv.org/abs/2612.38014) | arXiv | 2026 |

[Back to contents](#contents) · [All categories](../../README.md#browse-papers)

<a name="22-structured-nn-layers"></a>

## 4.2 Structured NN Layers

<a name="221-explicit-feasibility-layers"></a>

### 4.2.1 Explicit Feasibility Layers

| # | Keywords | Paper | Venue | Year |
|---:|---|---|---|---:|
| 1 | safe reinforcement learning, safety layer, affine action constraints | [Safe Exploration in Continuous Action Spaces](https://arxiv.org/abs/1801.08757) | arXiv | 2018 |
| 2 | safe predictor mixture | [Safe predictors for enforcing input-output specifications](https://arxiv.org/abs/2001.11062) | arXiv | 2020 |
| 3 | hierarchical label consistency | [Multi-Label Classification Neural Networks with Hard Logical Constraints](https://doi.org/10.1613/jair.1.12850) | JAIR | 2021 |
| 4 | forward-pass theory-guided projection | [Theory-Guided Hard Constraint Projection (HCP): A Knowledge-Based Data-Driven Scientific Machine Learning Method](https://doi.org/10.1016/j.jcp.2021.110624) | J. Comput. Phys. | 2021 |
| 5 | convex ray-and-scale feasibility layer | [A new computationally simple approach for implementing neural networks with output hard constraints](https://doi.org/10.1134/S1064562423701077) | Doklady Mathematics | 2023 |
| 6 | action constraints, radial squashing, actor-critic methods | [Benchmarking Actor-Critic Deep Reinforcement Learning Algorithms for Robotics Control With Action Constraints](https://doi.org/10.1109/LRA.2023.3284378) | IEEE RA-L | 2023 |
| 7 | renormalizing constraint layer | [Hard-constrained deep learning for climate downscaling](https://jmlr.org/papers/v24/23-0158.html) | JMLR | 2023 |
| 8 | CCN+ ordered resolution for propositional label rules | [CCN+: A neuro-symbolic framework for deep learning with requirements](https://doi.org/10.1016/j.ijar.2024.109124) | Int. J. Approx. Reason. | 2024 |
| 9 | power-balance and reserve repair layers | [End-to-end feasible optimization proxies for large-scale economic dispatch](https://doi.org/10.1109/TPWRS.2023.3317352) | IEEE TPS | 2024 |
| 10 | compiled linear-constraint correction | [How Realistic Is Your Synthetic Data? Constraining Deep Generative Models for Tabular Data](https://proceedings.iclr.cc/paper_files/paper/2024/file/887932131fddf943e8fe3310b62c0147-Paper-Conference.pdf) | ICLR | 2024 |
| 11 | star-shaped ray-and-scale feasibility layer | [Imposing Star-Shaped Hard Constraints on the Neural Network Output](https://doi.org/10.3390/math12233788) | Mathematics | 2024 |
| 12 | integer rounding and continuous correction | [Learning to optimize for mixed-integer non-linear programming with feasibility guarantees](https://arxiv.org/pdf/2410.11061) | arXiv | 2024 |
| 13 | KKT-hPINN closed-form equality projection | [Physics-Informed Neural Networks with Hard Linear Equality Constraints](https://doi.org/10.1016/j.compchemeng.2024.108764) | Computers & Chemical Engineering | 2024 |
| 14 | LOOP-LC 2.0 radial clipping in reduced coordinates | [Toward Rapid, Optimal, and Feasible Power Dispatch through Generalized Neural Mapping](https://doi.org/10.1109/PESGM51994.2024.10688869) | IEEE PESGM | 2024 |
| 15 | adaptive constraint correction | [Adaptive Correction for Ensuring Conservation Laws in Neural Operators](https://arxiv.org/abs/2505.24579v2) | arXiv | 2025 |
| 16 | compiled disjunctive-constraint correction | [Beyond the Convexity Assumption: Realistic Tabular Data Generation under Quantifier-Free Real Linear Constraints](https://proceedings.iclr.cc/paper_files/paper/2025/hash/47360925c45a166c96f652589265dee9-Abstract-Conference.html) | ICLR | 2025 |
| 17 | safe-network decision rules | [Enforcing Hard Linear Constraints in Deep Learning Models with Decision Rules](https://papers.neurips.cc/paper_files/paper/2025/hash/975a1a8e86e72c148aa2152243953064-Abstract-Conference.html) | NeurIPS | 2025 |
| 18 | CAffNet pseudoinverse candidates and nullspace adjustment | [CAffNet: Hard Constraint-Affine Neural Networks](https://arxiv.org/pdf/2605.24437) | arXiv | 2026 |
| 19 | Casper signed resolution and categorical score correction | [Casper: A Projection-Based Neurosymbolic Layer for Scalable & Guaranteed Constraint Satisfaction](https://arxiv.org/abs/2611.33527) | NeurIPS | 2026 |
| 20 | Hard affine enforcement layer | [HardNet: Hard-Constrained Neural Networks with Universal Approximation Guarantees](https://www.jmlr.org/papers/v27/25-2409.html) | JMLR | 2026 |
| 21 | autoencoder-based projection | [Improving Feasibility via Fast Autoencoder-Based Projections](https://openreview.net/forum?id=dVlkUtsyg7) | ICLR | 2026 |
| 22 | CAffNet-Lite CBF-by-construction controller | [Learning Safe-by-Design Neural Network Controllers](https://arxiv.org/abs/2605.26534) | arXiv | 2026 |
| 23 | hard convex constraint imposition | [RAYEN: Imposition of Hard Convex Constraints on Neural Networks](https://arxiv.org/abs/2307.08336v3) | IJRR (accepted) | 2026 |
| 24 | second-order-cone explicit lift layer | [SOC-Net: Second-Order-Cone-Constrained Neural Networks](https://arxiv.org/abs/2611.34136) | arXiv | 2026 |
| 25 | soft-radial candidate transformation | [Soft-Radial Projection for Constrained End-to-End Learning](https://arxiv.org/pdf/2602.03461) | NeurIPS | 2026 |
| 26 | feasibility-preserving Max-Cut GNN | [Solving Max-Cut to Global Optimality via Feasibility-Preserving Graph Neural Networks](https://arxiv.org/abs/2605.07113) | NeurIPS | 2026 |

[Back to contents](#contents) · [All categories](../../README.md#browse-papers)

<a name="222-equality-completion-layers"></a>

### 4.2.2 Equality Completion Layers

| # | Keywords | Paper | Venue | Year |
|---:|---|---|---|---:|
| 1 | DC-OPF equality reconstruction; optional LP repair | [DeepOPF: Deep neural network for DC optimal power flow](https://doi.org/10.1109/SmartGridComm.2019.8909795) | SmartGridComm | 2019 |
| 2 | DC3 completion-correction | [DC3: A learning method for optimization with hard constraints](https://openreview.net/forum?id=V1ZHVxJ6dSS) | ICLR | 2021 |
| 3 | bounded AC-OPF prediction; power-flow completion | [DeepOPF: A feasibility-optimized deep neural network approach for AC optimal power flow problems](https://doi.org/10.1109/JSYST.2022.3201041) | IEEE Systems Journal | 2023 |
| 4 | actor actions completed for equality constraints | [Reduced Policy Optimization for Continuous Control with Hard Constraints](https://arxiv.org/abs/2310.09574) | NeurIPS | 2023 |
| 5 | equality-embedded dual OPF | [Self-supervised equality embedded deep Lagrange dual for approximate constrained optimization](https://arxiv.org/pdf/2306.06674) | arXiv | 2023 |
| 6 | equality-embedded AL OPF | [Equality-embedded Augmented Lagrangian Neural Network for DC Optimal Power Flow](https://doi.org/10.1049/rpg2.13048) | IET RPG | 2024 |

[Back to contents](#contents) · [All categories](../../README.md#browse-papers)

<a name="223-optimization-based-layers"></a>

### 4.2.3 Optimization-Based Layers

| # | Keywords | Paper | Venue | Year |
|---:|---|---|---|---:|
| 1 | differentiable QP layer | [OptNet: Differentiable optimization as a layer in neural networks](https://proceedings.mlr.press/v70/amos17a.html) | ICML | 2017 |
| 2 | OptLayer, quadratic programming, action projection | [OptLayer - Practical Constrained Optimization for Deep Reinforcement Learning in the Real World](https://doi.org/10.1109/ICRA.2018.8460547) | ICRA | 2018 |
| 3 | differentiable convex layers | [Differentiable convex optimization layers](https://proceedings.neurips.cc/paper/2019/hash/9ce3c52fc54362e22053399d3181c638-Abstract.html) | NeurIPS | 2019 |
| 4 | differentiable SAT-relaxation layer | [SATNet: Bridging deep learning and logical reasoning using a differentiable satisfiability solver](https://proceedings.mlr.press/v97/wang19e.html) | ICML | 2019 |
| 5 | MIP-as-layer | [MIPaaL: Mixed Integer Program as a Layer](https://doi.org/10.1609/aaai.v34i02.5509) | AAAI | 2020 |
| 6 | surrogate gradients for learned integer constraints | [CombOptNet: Fit the Right NP-Hard Problem by Learning Integer Programming Constraints](https://proceedings.mlr.press/v139/paulus21a.html) | ICML | 2021 |
| 7 | DC3 completion-correction | [DC3: A learning method for optimization with hard constraints](https://openreview.net/forum?id=V1ZHVxJ6dSS) | ICLR | 2021 |
| 8 | forward-pass differentiable projection | [Differentiable Projection for Constrained Deep Learning](https://arxiv.org/abs/2111.10785) | arXiv | 2021 |
| 9 | PROF differentiable projection | [Enforcing policy feasibility constraints through differentiable projection for energy optimization](https://dl.acm.org/doi/10.1145/3447555.3464874) | e-Energy | 2021 |
| 10 | F-FPN implicit fixed-point layer | [Feasibility-based fixed point networks](https://doi.org/10.1186/s13663-021-00706-3) | Fixed Point Theory Algorithms | 2021 |
| 11 | alternating differentiation | [Alternating differentiation for optimization layers](https://arxiv.org/pdf/2210.01802) | arXiv | 2022 |
| 12 | declarative optimization layer | [Deep Declarative Networks](https://doi.org/10.1109/TPAMI.2021.3059462) | IEEE TPAMI | 2022 |
| 13 | modular implicit differentiation | [Efficient and modular implicit differentiation](https://proceedings.neurips.cc/paper_files/paper/2022/hash/228b9279ecf9bbafe582406850c57115-Abstract-Conference.html) | NeurIPS | 2022 |
| 14 | ProjectNet learned updates with finite Dykstra projection | [End-to-End Learning for Optimization via Constraint-Enforcing Approximators](https://ojs.aaai.org/index.php/AAAI/article/view/25884) | AAAI | 2023 |
| 15 | QP warm-start learning | [End-to-end learning to warm-start for real-time quadratic optimization](https://proceedings.mlr.press/v211/sambharya23a.html) | L4DC | 2023 |
| 16 | PDE-CL basis fitting at selected points | [Learning Differentiable Solvers for Systems with Hard Constraints](https://arxiv.org/abs/2207.08675) | ICLR | 2023 |
| 17 | LinSATNet extended Sinkhorn scaling | [LinSATNet: The Positive Linear Satisfiability Neural Networks](https://proceedings.mlr.press/v202/wang23at.html) | ICML | 2023 |
| 18 | one-step differentiation | [One-step differentiation of iterative algorithms](https://proceedings.neurips.cc/paper_files/paper/2023/hash/f3716db40060004d0629d4051b2c57ab-Abstract-Conference.html) | NeurIPS | 2023 |
| 19 | differentiable Frank-Wolfe layer | [DFWLayer: Differentiable Frank-Wolfe Optimization Layer](https://arxiv.org/abs/2308.10806) | ICLR | 2024 |
| 20 | GLinSAT signed coefficients; unrolled or implicit dual gradients | [GLinSAT: The general linear satisfiability neural network layer by accelerated gradient descent](https://proceedings.neurips.cc/paper_files/paper/2024/file/dd73f39426a03131c38c8d943153d44b-Paper-Conference.pdf) | NeurIPS | 2024 |
| 21 | learned fixed-point warm start and unrolled rollout | [Learning to warm-start fixed-point optimization algorithms](https://jmlr.org/papers/v25/23-1174.html) | JMLR | 2024 |
| 22 | PI-HC-MoE local hard constraints | [Scaling physics-informed hard constraints with mixture-of-experts](https://openreview.net/forum?id=u3dX2CEIZb) | ICLR | 2024 |
| 23 | constraint boundary wandering | [Constraint boundary wandering framework: Enhancing constrained optimization with deep neural networks](https://doi.org/10.1109/TPAMI.2025.3560762) | IEEE TPAMI | 2025 |
| 24 | DAE-HardNet algebraized constraint projection | [DAE-HardNet: A Physics Constrained Neural Network Enforcing Differential-Algebraic Hard Constraints](https://arxiv.org/abs/2512.05881) | arXiv | 2025 |
| 25 | active-set black-box QP differentiation | [Differentiation Through Black-Box Quadratic Programming Solvers](https://doi.org/10.52202/085713-3617) | NeurIPS | 2025 |
| 26 | ENFORCE AdaNP projection | [ENFORCE: Nonlinear constrained learning with adaptive-depth neural projection](https://arxiv.org/abs/2502.06774) | arXiv | 2025 |
| 27 | ProjNet encapsulated CAD projection with surrogate gradient | [Enforcing convex constraints in Graph Neural Networks](https://doi.org/10.52202/085713-5749) | NeurIPS | 2025 |
| 28 | feasibility-aware decision-focused learning | [Feasibility-Aware Decision-Focused Learning for Predicting Parameters in the Constraints](https://openreview.net/forum?id=eTmvwxohRx) | NeurIPS | 2025 |
| 29 | feasibility-seeking step | [FSNet: Feasibility-Seeking Neural Network for Constrained Optimization with Guarantees](https://openreview.net/forum?id=oum1txoy1D) | NeurIPS | 2025 |
| 30 | first-order optimization-layer training | [A Fully First-Order Layer for Differentiable Optimization](https://arxiv.org/abs/2512.02494v2) | ICML | 2026 |
| 31 | smooth-penalty black-box QP differentiation | [A Penalty Approach for Differentiation Through Black-Box Quadratic Programming Solvers](https://proceedings.mlr.press/v306/linghu26b.html) | ICML | 2026 |
| 32 | accelerated trainable SKM on dynamic graphs | [AT-SKM-Net: An Accelerated Trainable Sampling Kaczmarz-Motzkin Framework for Linear Hard-Constraint Feasibility on Dynamic Graphs](https://neurips.cc/virtual/2026/poster/149152) | NeurIPS | 2026 |
| 33 | Convex-SKM-Net block of largest normalized violations | [Convex-SKM-Net: Low-Latency Block Halfspace Corrections for Neural Convex Constraint Satisfaction](https://arxiv.org/abs/2610.38197) | arXiv | 2026 |
| 34 | Deep FlexQP unfolded quadratic subproblems | [Deep FlexQP: Accelerated Nonlinear Programming via Deep Unfolding](https://openreview.net/forum?id=HL3TvE4Afm) | ICLR | 2026 |
| 35 | DiffSlack learned slack initialization and Gauss–Newton correction | [DiffSlack: Learning under Nonlinear Inequality Constraints via Learnable Slack Variables](https://arxiv.org/abs/2606.05247) | arXiv | 2026 |
| 36 | DisjunctiveNet DNF projection | [DisjunctiveNet: Neural Symbolic Learning via Differentiable Convexified Optimization Layers](https://arxiv.org/abs/2605.30456) | ICML | 2026 |
| 37 | geometric-reduction conic differentiation | [dOPT: Differentiating Conic Optimization via Geometric Reduction](https://arxiv.org/abs/2609.33828) | arXiv | 2026 |
| 38 | HS-Jacobian projection training | [Efficient and Provably Convergent End-to-End Training of Deep Neural Networks with Linear Constraints](https://arxiv.org/abs/2605.11526) | arXiv | 2026 |
| 39 | feasibility-preserving ellipsoidal safety layer | [Enforcing Ellipsoidal Constraints in Neural Networks with a Polynomial Safety Layer](https://arxiv.org/abs/2611.19366) | arXiv | 2026 |
| 40 | HardNet++ local-linearization correction | [HardNet++: Nonlinear Constraint Enforcement in Neural Networks](https://arxiv.org/pdf/2604.19669) | arXiv | 2026 |
| 41 | LMI-Net differentiable matrix-inequality projection | [LMI-Net: Linear Matrix Inequality-Constrained Neural Networks via Differentiable Projection Layers](https://arxiv.org/pdf/2604.05374) | arXiv | 2026 |
| 42 | KKT-Hardnet projection with stationarity | [Physics-Informed Neural Networks with Hard Nonlinear Equality and Inequality Constraints](https://doi.org/10.1016/j.compchemeng.2025.109418) | Comput. Chem. Eng. | 2026 |
| 43 | PiNet implicit projection layer | [Pinet: Optimizing hard-constrained neural networks with orthogonal projection layers](https://openreview.net/forum?id=EJ680UQeZG) | ICLR | 2026 |
| 44 | policy gradients through an action projection | [Safe Reinforcement Learning using Action Projection: Safeguard the Policy or the Environment?](https://openreview.net/forum?id=DDrGSEYxGU) | TMLR | 2026 |
| 45 | adaptive constraint screening for HardNet++ | [Scaling Up Nonlinear Constraint Enforcement in Neural Networks via Adaptive Screening](https://arxiv.org/abs/2611.41793) | arXiv | 2026 |
| 46 | ShardNet branch selection and QP projection | [ShardNet: Training Neural Controllers with Hard, Non-Convex Constraints](https://arxiv.org/abs/2606.30935) | arXiv | 2026 |
| 47 | SnareNet repair layer | [SnareNet: Flexible Repair Layers for Neural Networks with Hard Constraints](https://arxiv.org/pdf/2602.09317) | arXiv | 2026 |
| 48 | T-SKM-Net most violated row in a random subset | [T-SKM-Net: Trainable Neural Network Framework for Linear Constraint Satisfaction via Sampling Kaczmarz-Motzkin Method](https://arxiv.org/pdf/2512.10461) | AAAI | 2026 |
| 49 | unrolled constrained optimization | [Unrolled Neural Networks for Constrained Optimization](https://arxiv.org/pdf/2601.17274) | arXiv | 2026 |

[Back to contents](#contents) · [All categories](../../README.md#browse-papers)

<a name="23-constraint-parameterization"></a>

## 4.3 Constraint Parameterization

<a name="231-feasible-combinations"></a>

### 4.3.1 Feasible Combinations

| # | Keywords | Paper | Venue | Year |
|---:|---|---|---|---:|
| 1 | activation-space parameterization | [Homogeneous linear inequality constraints for neural network activations](https://openaccess.thecvf.com/content_CVPRW_2020/html/w45/Frerix_Homogeneous_Linear_Inequality_Constraints_for_Neural_Network_Activations_CVPRW_2020_paper.html) | CVPRW | 2020 |
| 2 | sample-specific barycentric-coordinate parameterization | [Sample-Specific Output Constraints for Neural Networks](https://arxiv.org/abs/2003.10258) | arXiv | 2020 |
| 3 | Vertex Network | [Safe reinforcement learning of control-affine systems with vertex networks](https://proceedings.mlr.press/v144/zheng21a.html) | L4DC | 2021 |

[Back to contents](#contents) · [All categories](../../README.md#browse-papers)

<a name="232-feasible-distributions"></a>

### 4.3.2 Feasible Distributions

| # | Keywords | Paper | Venue | Year |
|---:|---|---|---|---:|
| 1 | probability-support parameterization | [Semantic Probabilistic Layers for Neuro-Symbolic Learning](https://proceedings.neurips.cc/paper_files/paper/2022/hash/c182ec594f38926b7fcb827635b9a8f4-Abstract-Conference.html) | NeurIPS | 2022 |
| 2 | distributions over feasible particles | [Universal Approximation Under Constraints is Possible with Transformers](https://openreview.net/forum?id=JGO8CvG5S9) | ICLR | 2022 |
| 3 | PAL piecewise polynomial densities on polyhedral regions | [A Probabilistic Neuro-symbolic Layer for Algebraic Constraint Satisfaction](https://proceedings.mlr.press/v286/kurscheidt25a.html) | UAI | 2025 |
| 4 | constrained tensor-network distributions | [Cons-training Tensor Networks: Embedding and Optimization Over Discrete Linear Constraints](https://doi.org/10.21468/SciPostPhys.18.6.192) | SciPost Physics | 2025 |
| 5 | algebraic-constraint probabilistic circuits | [CiPAL: Scaling Probabilistic Learning Under Algebraic Constraints](https://arxiv.org/abs/2611.37861) | arXiv | 2026 |
| 6 | Frank-Wolfe self-supervised combinatorial optimization | [Self-Supervised Combinatorial Optimization with Constraints via Frank-Wolfe](https://arxiv.org/abs/2609.25728) | arXiv | 2026 |
| 7 | nonconvex-constrained probabilistic MAP inference | [The Theory and Practice of MAP Inference over Non-Convex Constraints](https://proceedings.mlr.press/v306/kurscheidt26a.html) | ICML | 2026 |

[Back to contents](#contents) · [All categories](../../README.md#browse-papers)

<a name="233-global-feasible-set-maps"></a>

### 4.3.3 Global Feasible-Set Maps

| # | Keywords | Paper | Venue | Year |
|---:|---|---|---|---:|
| 1 | gauge map from virtual action to safe action | [Computationally efficient safe reinforcement learning for power systems](https://doi.org/10.23919/ACC53348.2022.9867652) | ACC | 2022 |
| 2 | Gauge NN / interior-point gauge map | [Safe and efficient model predictive control using neural networks: An interior point approach](https://ieeexplore.ieee.org/document/9992871) | CDC | 2022 |
| 3 | gauge map from unit ball | [Learning to solve optimization problems with hard linear constraints](https://doi.org/10.1109/ACCESS.2023.3285199) | IEEE Access | 2023 |
| 4 | continuous action masking, zonotopes, radial mapping | [Excluding the Irrelevant: Focusing Reinforcement Learning through Continuous Action Masking](https://proceedings.neurips.cc/paper_files/paper/2024/hash/acf4a08f67724e9d2de34099f57a9c25-Abstract-Conference.html) | NeurIPS | 2024 |
| 5 | HoP polar homeomorphism | [HoP: Homeomorphic Polar Learning for Hard Constrained Optimization](https://arxiv.org/pdf/2502.00304) | arXiv | 2025 |
| 6 | expressivity under hard-constraint enforcement | [When Does Constraint Enforcement Preserve Expressivity?](https://arxiv.org/abs/2612.03017) | arXiv | 2026 |

[Back to contents](#contents) · [All categories](../../README.md#browse-papers)

<a name="24-post-processing-approaches"></a>

## 4.4 Post-Processing Approaches

<a name="241-warm-start-methods"></a>

### 4.4.1 Warm-Start Methods

| # | Keywords | Paper | Venue | Year |
|---:|---|---|---|---:|
| 1 | AC-OPF warm start | [Learning warm-start points for AC optimal power flow](https://doi.org/10.1109/MLSP.2019.8918690) | MLSP | 2019 |
| 2 | learning-to-warm-start | [Warm-starting AC optimal power flow with graph neural networks](https://www.climatechange.ai/papers/neurips2019/1) | NeurIPS Climate Workshop | 2019 |
| 3 | AC-OPF Lagrangian learning | [Learning to solve the AC optimal power flow via a Lagrangian approach](https://arxiv.org/pdf/2110.01653) | NAPS | 2022 |
| 4 | QP warm-start learning | [End-to-end learning to warm-start for real-time quadratic optimization](https://proceedings.mlr.press/v211/sambharya23a.html) | L4DC | 2023 |
| 5 | learned fixed-point warm start and unrolled rollout | [Learning to warm-start fixed-point optimization algorithms](https://jmlr.org/papers/v25/23-1174.html) | JMLR | 2024 |
| 6 | dual-feasible neural warm start | [Learning-Augmented Scalable Linear Assignment Problem Optimization via Neural Dual Warm-Starts](https://arxiv.org/abs/2605.09382) | ICML | 2026 |
| 7 | iteration-count-aware warm-start fine-tuning | [Newton's Lantern: A Reinforcement Learning Framework for Finetuning AC Power Flow Warm Start Models](https://arxiv.org/abs/2605.11102) | arXiv | 2026 |
| 8 | GNN active-set solver warm-starting | [Warm-starting Active-set Solvers Using Graph Neural Networks](https://proceedings.mlr.press/v331/schmidtobreick26a.html) | L4DC | 2026 |

[Back to contents](#contents) · [All categories](../../README.md#browse-papers)

<a name="242-projection-based-correction"></a>

### 4.4.2 Projection-Based Correction

| # | Keywords | Paper | Venue | Year |
|---:|---|---|---|---:|
| 1 | RL-CBF action filtering | [End-to-end safe reinforcement learning through barrier functions for safety-critical continuous control tasks](https://ojs.aaai.org/index.php/AAAI/article/view/4213) | AAAI | 2019 |
| 2 | equality reconstruction and LP recovery | [DeepOPF: A deep neural network approach for security-constrained DC optimal power flow](https://doi.org/10.1109/TPWRS.2020.3026379) | IEEE TPS | 2021 |
| 3 | action projection, policy gradient, safety filters | [Safe Reinforcement Learning using Action Projection: Safeguard the Policy or the Environment?](https://openreview.net/forum?id=DDrGSEYxGU) | TMLR | 2026 |

[Back to contents](#contents) · [All categories](../../README.md#browse-papers)

<a name="243-projection-analogous-correction"></a>

### 4.4.3 Projection-Analogous Correction

| # | Keywords | Paper | Venue | Year |
|---:|---|---|---|---:|
| 1 | gradient-based constrained output inference | [Gradient-Based Inference for Networks with Output Constraints](https://arxiv.org/abs/1707.08608) | AAAI | 2019 |
| 2 | Wasserstein-based projection | [Wasserstein-Based Projections with Applications to Inverse Problems](https://doi.org/10.1137/20M1376790) | SIAM J. Math. Data Sci. | 2022 |
| 3 | homeomorphic projection | [Low complexity homeomorphic projection to ensure neural-network Solution feasibility for optimization over (non-) convex set](https://proceedings.mlr.press/v202/liang23a.html) | ICML | 2023 |
| 4 | INN-based homeomorphic projection | [Homeomorphic projection to ensure neural-network solution feasibility for constrained optimization](https://jmlr.org/papers/v25/23-1577.html) | JMLR | 2024 |
| 5 | bisection projection | [Efficient Bisection Projection to Ensure Neural-Network Solution Feasibility for Optimization over General Set](https://openreview.net/forum?id=HWN9CAfcav) | ICML | 2025 |
| 6 | ISSA, safety index, black-box dynamics | [Implicit Safe Set Algorithm for Provably Safe Reinforcement Learning](https://jair.org/index.php/jair/article/view/17286) | JAIR | 2025 |
| 7 | control bisection with fresh power-flow scenarios | [Solving Chance-Constrained AC-OPF Problem by Neural Network with Bisection-Based Projection](https://doi.org/10.1145/3679240.3734656) | e-Energy | 2025 |

[Back to contents](#contents) · [All categories](../../README.md#browse-papers)

<a name="25-hybrid-pipelines"></a>

## 4.5 Hybrid Pipelines

| # | Keywords | Paper | Venue | Year |
|---:|---|---|---|---:|
| 1 | DC3 completion-correction | [DC3: A learning method for optimization with hard constraints](https://openreview.net/forum?id=V1ZHVxJ6dSS) | ICLR | 2021 |
| 2 | equality reconstruction and LP recovery | [DeepOPF: A deep neural network approach for security-constrained DC optimal power flow](https://doi.org/10.1109/TPWRS.2020.3026379) | IEEE TPS | 2021 |
| 3 | NFWPO, action projection, Frank-Wolfe policy optimization | [Escaping from Zero Gradient: Revisiting Action-Constrained Reinforcement Learning via Frank-Wolfe Policy Optimization](https://proceedings.mlr.press/v161/lin21b.html) | UAI | 2021 |
| 4 | inactive-constraint filtering for AC-OPF | [Hybrid learning aided inactive constraints filtering algorithm to enhance AC OPF solution time](https://doi.org/10.1109/TIA.2021.3053516) | IEEE TIA | 2021 |
| 5 | convex NN DC-OPF with generalization bounds | [A convex neural network solver for DCOPF with generalization guarantees](https://doi.org/10.1109/TCNS.2021.3124283) | IEEE TCNS | 2022 |
| 6 | Lagrangian dual learning for scheduling | [Fast Approximations for Job Shop Scheduling: A Lagrangian Dual Deep Learning Method](https://ojs.aaai.org/index.php/AAAI/article/download/20685/20444) | AAAI | 2022 |
| 7 | optimal active-set prediction and solve | [Learning for constrained optimization: Identifying optimal active constraint sets](https://pubsonline.informs.org/doi/10.1287/ijoc.2020.1037) | INFORMS JOC | 2022 |
| 8 | reduced-gradient action correction in training and deployment | [Reduced Policy Optimization for Continuous Control with Hard Constraints](https://arxiv.org/abs/2310.09574) | NeurIPS | 2023 |
| 9 | logical-requirement training and MaxSAT repair | [ROAD-R: the autonomous driving dataset with logical requirements](https://doi.org/10.1007/s10994-023-06322-z) | Machine Learning | 2023 |
| 10 | safeguarded learned convex optimization | [Safeguarded Learned Convex Optimization](https://ojs.aaai.org/index.php/AAAI/article/view/25950) | AAAI | 2023 |
| 11 | equality-embedded dual OPF | [Self-supervised equality embedded deep Lagrange dual for approximate constrained optimization](https://arxiv.org/pdf/2306.06674) | arXiv | 2023 |
| 12 | equality-embedded AL OPF | [Equality-embedded Augmented Lagrangian Neural Network for DC Optimal Power Flow](https://doi.org/10.1049/rpg2.13048) | IET RPG | 2024 |
| 13 | AC-OPF feasibility restoration map | [FRMNet: A Feasibility Restoration Mapping Deep Neural Network for AC Optimal Power Flow](https://doi.org/10.1109/TPWRS.2024.3354733) | IEEE TPS | 2024 |
| 14 | deep augmented Lagrangian constrained optimization | [Learning constrained optimization with deep augmented Lagrangian methods](https://arxiv.org/abs/2403.03454) | arXiv | 2024 |
| 15 | learned fixed-point warm start and unrolled rollout | [Learning to warm-start fixed-point optimization algorithms](https://jmlr.org/papers/v25/23-1174.html) | JMLR | 2024 |
| 16 | conformal mixed-integer constraint learning | [Conformal Mixed-Integer Constraint Learning with Feasibility Guarantees](https://openreview.net/forum?id=ZvUZvT8tgg) | NeurIPS | 2025 |
| 17 | ProbHardE2E parameter projection in training; sample projection at inference | [End-to-end probabilistic framework for learning with hard constraints](https://arxiv.org/pdf/2506.07003) | arXiv | 2025 |
| 18 | Caratheodory-style feasible decomposition | [Geometric Algorithms for Neural Combinatorial Optimization with Constraints](https://openreview.net/forum?id=EPDLFWyNnF) | NeurIPS | 2025 |
| 19 | self-supervised preventive SC-DCOPF pipeline | [Self-supervised learning for large-scale preventive security constrained DC optimal power flow](https://doi.org/10.1109/TPWRS.2024.3498705) | IEEE TPS | 2025 |
| 20 | APSNet, learned barrier gains, risk-ordered half-space projections | [APSNet: Adaptive Priority Safety Network for Safety-Critical Control with Multiple Constraints](https://arxiv.org/abs/2612.26229) | arXiv | 2026 |
| 21 | optimization-compatible energy GNN for CO | [EnerGNN: Learning Optimization-Compatible Energy Functions for Exact Constrained Combinatorial Inference](https://arxiv.org/abs/2610.33930) | NeurIPS | 2026 |
| 22 | differentiable projection for inventory policies | [Hard Constraints, Smooth Gradients: Learning Feasible Inventory Policies via Differentiable Projection](https://arxiv.org/abs/2608.02343) | arXiv | 2026 |
| 23 | relaxation projection and Hamming-distance search | [OPAQUE-Nets: Optimizing Prescriptive Analytics Queries with Constrained Neural Networks](https://arxiv.org/abs/2612.26405) | arXiv | 2026 |

[Back to contents](#contents) · [All categories](../../README.md#browse-papers)

[Back to top](#4-hard-constrained-prediction) · [All categories](../../README.md#browse-papers)
