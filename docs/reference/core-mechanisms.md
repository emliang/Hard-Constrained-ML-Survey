# Core Mechanism Formulas

[Home](../../README.md) · [Documentation Index](../index.md) · [Prediction Papers](../papers/prediction.md) · [Generation Papers](../papers/generation.md)

Two methods can satisfy the same constraint and return different outputs or sampling distributions. This reference collects selected updates from Appendices A–C. Compare related methods side by side for [prediction](https://emliang.github.io/Hard-Constrained-ML-Survey/formulas/#compare-prediction), [continuous sampling](https://emliang.github.io/Hard-Constrained-ML-Survey/formulas/#compare-continuous) and [discrete generation](https://emliang.github.io/Hard-Constrained-ML-Survey/formulas/#compare-discrete).

## 1. Predictive Feasibility Layers

For a fixed task input $\mathbf{x}$, each layer maps scores or candidate coordinates $\mathbf{u}$ (or free coordinates $\mathbf{z}$ for DC3) to a feasible output $\mathbf{y}_L$. Below, $A^\dagger$ denotes the Moore–Penrose pseudoinverse, $\Pi_C$ denotes Euclidean projection, and $[v]_+ = \max(v, 0)$ acts componentwise.

![Ellipsoid and affine-equality comparison of feasibility layers](../../figures/mechanism-ellipsoid-compare.svg)

*Figure 1. Same constraint, different returned points. Left: ellipsoid $q(\mathbf{s}) = s_1^2 + 4s_2^2 \le 1$ with candidate $\mathbf{u}=(1,1)$ and $\mathbf{s}_0=(0,0)$. Right: affine equality $y_1 + y_2 = 1$ with $\mathbf{u}=(0.8, 0.8)$.*

### Probability Simplex ($\mathbf{y} \ge 0,\ \mathbf{1}^\top \mathbf{y} = 1$)

| Layer | Forward map or update | Returned output |
| --- | --- | --- |
| **Softmax** | $y_{L,i} = e^{u_i} / \sum_k e^{u_k}$ | Positive mass in every coordinate for finite scores. |
| **Sparsemax** | $y_{L,i} = [u_i - \tau]_+,\quad \sum_i [u_i - \tau]_+ = 1$ | Euclidean projection onto the simplex; scores at or below $\tau$ receive zero mass. |

### Affine Equalities ($B\mathbf{y} = \mathbf{b}_{\mathbf{x}}$; example $y_1 + y_2 = 1$)

| Layer | Forward map or update | Returned output |
| --- | --- | --- |
| **KKT-hPINN** | $\mathbf{y}_L = \mathbf{u} - B^\top (BB^\top)^{-1}(B\mathbf{u} - \mathbf{b}_{\mathbf{x}})$ | Nearest point (assumes full row rank for $B$). Candidate $(0.8, 0.8) \mapsto (0.5, 0.5)$. |
| **DC3 completion** | $\mathbf{y}_L = (\mathbf{z}, B_D^{-1}(\mathbf{b}_{\mathbf{x}} - B_F \mathbf{z})),\quad B = [B_F\ B_D]$ | Keeps free coordinates $\mathbf{z}$ ($B_D$ square nonsingular). Predicting $z = 0.8 \mapsto (0.8, 0.2)$. |

After completion $C_{\mathbf{x}}(\mathbf{z})$, DC3 reduces inequality violation $V(\mathbf{z}) = \|[\mathbf{g}(C_{\mathbf{x}}(\mathbf{z}))]_+\|_2^2$ via $\mathbf{d} = \nabla V(\mathbf{z})$:

$$C_{\mathbf{x}}(\mathbf{z} - \eta \mathbf{d}) = C_{\mathbf{x}}(\mathbf{z}) - \eta\bigl(\mathbf{d},\, -B_D^{-1} B_F \mathbf{d}\bigr),$$

whose perturbations cancel identically in $B\mathbf{y}$.

### Inequality Constraints ($\operatorname{clip}$ acts componentwise on $[\boldsymbol{\ell}, \mathbf{h}]$)

| Layer | Forward map or update | Returned output |
| --- | --- | --- |
| **HardNet-Aff** | $\mathbf{y}_L = \mathbf{u} + A^\dagger [\operatorname{clip}(A\mathbf{u}) - A\mathbf{u}]$ | Realizes the clipped measurements in one closed-form step when $A$ has full row rank. |
| **HardNet++** | $\mathbf{r}_j = \mathbf{g}(\mathbf{s}_j) - \operatorname{clip}(\mathbf{g}(\mathbf{s}_j)),\ J_j = D\mathbf{g}(\mathbf{s}_j)$;<br>$\mathbf{s}_{j+1} = \mathbf{s}_j - J_j^\top (J_j J_j^\top + \delta I)^{-1}\mathbf{r}_j$ | Starts at $\mathbf{s}_0 = \mathbf{u}$ ($\delta > 0$). Recovers HardNet-Aff in one step for affine full-row-rank $\mathbf{g}$ at $\delta = 0$. Residual $\mathbf{r}_J$ measures remaining violation. |
| **Screened HardNet++** | $S_j=S_{\rm always}\cup\{i\in I:\min_b d_{ij}^{(b)}/a_i^{(b)}\le\tau\}$ | Restrict the HardNet++ residual and Jacobian to these rows. Keep equalities and unscreened rows. For an eligible row, compare the smallest signed slack $d_{ij}^{(b)}$ relative to a positive scale $a_i^{(b)}$ across the batch against $\tau$. |
| **CAffNet** | $\mathbf{v}_S = \mathbf{u} + A_S^\dagger(\mathbf{b}_S - A_S\mathbf{u}) + (I - A_S^\dagger A_S)\mathbf{w}$;<br>$\mathbf{y}_L = \mathbf{u}$ if $A\mathbf{u} \le \mathbf{b}$, else $\mathbf{y}_L = \mathbf{v}_{S^\star}$ with $S^\star \in \arg\min_{S:\,A\mathbf{v}_S \le \mathbf{b}} \lVert\mathbf{v}_S - \mathbf{u}\rVert_p$ | Uses learned $\mathbf{w}$ and row subsets of size $1 \le \lvert S\rvert \le \min(m, n)$ for $A \in \mathbb{R}^{m \times n}$. |
| **CAffNet-Lite** | $\lvert S\rvert\in\{1,\min(m,n)\}$ | Keep the same candidate formula and check every inequality, but omit intermediate subset sizes. |

### Radial Maps and Second-Order Cones

Write a candidate along a ray from an interior or star center $\mathbf{p}$ as $\mathbf{p} + t\mathbf{d}$ ($t \ge 0$, unit direction $\mathbf{d}$, boundary distance $R$). For a polyhedron $a_i^\top \mathbf{z} \le b_i$, $R = \min_{i:\, a_i^\top \mathbf{d} > 0} (b_i - a_i^\top \mathbf{p}) / (a_i^\top \mathbf{d})$ (with $R = \infty$ on unbounded rays).

| Layer | Forward map or update | Returned output |
| --- | --- | --- |
| **LOOP-LC** | $\mathbf z_L=\mathbf p+R\lVert\mathbf u\rVert_\infty\mathbf d$ | A reference coordinate $\mathbf u=t\mathbf d$ in the unit box specifies a fraction of a finite ray length. |
| **LOOP-LC 2.0** | $\mathbf z_L=\mathbf p+\min\{t,R\}\mathbf d$ | Here $\mathbf u=t\mathbf d$ is a proposed displacement. Only steps that exceed the boundary distance are shortened. |
| **RAYEN** | $\mathbf{z}_L = \mathbf{p} + \min\{t, R\}\,\mathbf{d}$ | Keeps feasible ray lengths and caps exterior ones at the boundary. Eliminates affine equalities first via $\mathbf{y}_L = \mathbf{y}_p + N\mathbf{z}_L$. |
| **Soft-radial projection** | $\mathbf{z}_L = \mathbf{p} + \omega(t^2)\min\{t, R\}\,\mathbf{d},\quad 0 < \omega(t^2) < 1$ | From an interior anchor $\mathbf{p}$, always returns a strictly interior output, even for exterior candidates. |
| **Ray and scale** | $\mathbf{z}_L = \mathbf{p} + \alpha R\,\mathbf{d},\quad 0 \le \alpha \le 1$ | Predicted fraction $\alpha$ selects a point on the bounded feasible segment ($R < \infty$). |
| **SOC-Net** | $\mathbf{w} = M\mathbf{u} + \mathbf{h},\ \mathcal{A} = \mathbf{h} + \operatorname{range}(M)$;<br>$\mathbf{y}_L = \mathbf{u} + M^\dagger[\Pi_{\mathcal{A} \cap Q}(\mathbf{w}) - \mathbf{w}]$ | Projects onto the reachable cone slice and maps back. When $M$ is surjective, $\mathcal{A} \cap Q = Q$ uses the closed-form Lorentz cone projection $\Pi_Q(a, \mathbf{v})$. |

For the Lorentz cone $Q = \{(a, \mathbf{v}) : \|\mathbf{v}\|_2 \le a\}$ with $\rho = \|\mathbf{v}\|_2$, the closed-form projection is:

$$\Pi_Q(a, \mathbf{v}) = \begin{cases} (a, \mathbf{v}), & \rho \le a, \\ (0, \mathbf{0}), & a \le -\rho, \\ \tfrac{a + \rho}{2}(1, \mathbf{v}/\rho), & |a| < \rho. \end{cases}$$

### Same Ellipsoid and Candidate ($q(\mathbf{s}) = \mathbf{s}^\top H \mathbf{s} \le 1,\ H = \operatorname{diag}(1,4),\ \mathbf{u}=(1,1),\ \mathbf{s}_0=\mathbf{0}$)

| Layer | Forward map or update | Worked output |
| --- | --- | --- |
| **RAYEN & SOC-Net** | $\mathbf{y}_L = \mathbf{u} / \max\{1, \sqrt{q(\mathbf{u})}\}$ (center $\mathbf{0}$ for RAYEN; lift $\mathbf{y} \mapsto (1, H^{1/2}\mathbf{y})$ for SOC-Net) | $(0.447, 0.447)$ — preserves ray direction from the origin. |
| **DFWLayer** | $\mathbf{a}_j = -H^{-1}\mathbf{g}_j / \sqrt{\mathbf{g}_j^\top H^{-1}\mathbf{g}_j},\ \mathbf{g}_j = \mathbf{s}_j - \mathbf{u}$;<br>$\mathbf{s}_{j+1} = \mathbf{s}_j + \eta_j(\mathbf{a}_j - \mathbf{s}_j)$ | $(0.894, 0.224)$ after one feasible Frank–Wolfe step with exact line search $\eta_0 = 1$. |
| **Polynomial safety layer** | $\mathbf{s}_{j+1} = \mathbf{s}_j - \gamma_j[\mathbf{g}_j + 2m\,q(\mathbf{s}_j)^{k_j - 1} H\mathbf{s}_j]$ (adds $(m/k_j)q(\mathbf{s})^{k_j}$ to $\frac{1}{2}\lVert\mathbf{s}-\mathbf{u}\rVert_2^2$; at $k_j=1$, penalty gradient is $2mH\mathbf{s}$ including at $\mathbf{0}$) | $(0.111, 0.111)$ after one feasible interior step with $m = k_0 = 1,\ \gamma_0 = 1/9$. |
| **Euclidean projection** | $\mathbf{y}_L = (I + \lambda H)^{-1}\mathbf{u},\ \lambda > 0,\ q(\mathbf{y}_L) = 1$ (for $q(\mathbf{u}) > 1$; leaves feasible $\mathbf{u}$ unchanged) | $(0.693, 0.361)$ — nearest-point reference; scales axis $i$ by $1/(1 + \lambda H_{ii})$. |

For the polynomial safety layer starting at $\mathbf{s}_0 = \mathbf{0}$, every iterate stays feasible and satisfies $\|\mathbf{s}_J - \Pi_{\mathcal{K}}(\mathbf{u})\|_2^2 \le E_J$ under:

$$m \ge \frac{[\sqrt{q(\mathbf{u})} - 1]_+}{2\lambda_{\min}(H)},\qquad k_j \in \{1, 2, \ldots\},\qquad 0 < \gamma_j \le \frac{1}{1 + (4k_j - 2)m\lambda_{\max}(H)},$$

$$E_0 = \frac{1}{\lambda_{\min}(H)},\qquad E_{j+1} = \frac{1 - \gamma_j}{1 + \gamma_j} E_j + \frac{2\gamma_j m}{(1 + \gamma_j)k_j}.$$

### Optimization and Finite Projection Layers

Set $\mathcal{C} = \{\mathbf{s} : A\mathbf{s} = \mathbf{b},\ 0 \le \mathbf{s} \le \mathbf{h}\}$ (nonempty, $\mathbf{h} > 0$) for OptNet and GLinSAT; ProjectNet targets $\{\mathbf{s} : A\mathbf{s} = \mathbf{b},\ \mathbf{s} \ge \mathbf{0}\}$.

| Layer | Forward map or update | Returned output |
| --- | --- | --- |
| **OptNet** | $\mathbf{s}^\star = \arg\min_{\mathbf{s} \in \mathcal{C}} \bigl(\tfrac{1}{2}\mathbf{s}^\top Q \mathbf{s} + \mathbf{q}^\top \mathbf{s}\bigr),\quad Q \succ 0$ | Solves the QP specified by $(Q, \mathbf{q})$ to solver accuracy ($Q=I, \mathbf{q}=-\mathbf{u}$ gives Euclidean projection). |
| **GLinSAT** | $\mathbf{s}^\star = \arg\min_{\mathbf{s} \in \mathcal{C}} \bigl(-\mathbf{c}^\top \mathbf{s} + \beta^{-1}\sum_i \phi(s_i / h_i)\bigr)$;<br>$\mathbf{a}_j = \mathbf{h} \odot \sigma(\beta\,\mathbf{h} \odot (\mathbf{c} + A^\top \boldsymbol{\lambda}_j))$ | Running average $\mathbf{s}_j = (1-\tau_j)\mathbf{s}_{j-1} + \tau_j\mathbf{a}_j$ stays box-bounded and stops when $\lVert A\mathbf{s}_j - \mathbf{b}\rVert_2 \le \varepsilon$. |
| **ProjectNet** | $\mathbf{a} = P_E(\mathbf{z} + \mathbf{p}),\ \mathbf{p}^+ = \mathbf{z} + \mathbf{p} - \mathbf{a}$;<br>$\mathbf{z}^+ = [\mathbf{a} + \mathbf{q}]_+,\ \mathbf{q}^+ = \mathbf{a} + \mathbf{q} - \mathbf{z}^+$ | Each Dykstra sweep on $\{A\mathbf{s}=\mathbf{b},\ \mathbf{s}\ge\mathbf{0}\}$ (with $P_E(\mathbf{t}) = \mathbf{t} - A^\dagger(A\mathbf{t}-\mathbf{b})$) ends nonnegative; the equality can keep a finite residual. |

---

## 2. Backward Differentiation in Optimization Layers

Writing each forward step as $\mathbf{s}_{j+1} = \mathcal{T}_j(\mathbf{s}_j, \mathbf{u})$ with $A_j = D_{\mathbf{s}}\mathcal{T}_j$, $B_j = D_{\mathbf{u}}\mathcal{T}_j$, and $G_j = D_{\mathbf{u}}\mathbf{s}_j$, the same forward solver can be paired with different backward rules. Feasibility always depends on the forward solver; the backward rule controls training cost and gradient fidelity.

| Backward rule | Jacobian computation | Differentiated quantity & scope |
| --- | --- | --- |
| **Unrolled differentiation** | $G_{j+1} = A_j G_j + B_j,\quad G_0 = D_{\mathbf{u}}\mathbf{s}_0$ | Exact Jacobian $G_J$ of the $J$ executed steps, including any dependence of $\mathbf{s}_0$ on $\mathbf{u}$. |
| **Implicit differentiation** | $R_{\mathbf{s}} G_\star = -R_{\mathbf{u}},\quad R(\mathbf{s}^\star, \mathbf{u}) = 0$ | Solution sensitivity $G_\star = D_{\mathbf{u}}\mathbf{s}^\star$ at a root where $R$ is smooth and $R_{\mathbf{s}}$ is invertible. |
| **One-step approximation** | $\widetilde{G}_J = B_{J-1}$ | Differentiates only the final update with $\mathbf{s}_{J-1}$ held fixed; requires $\mathcal{T}_{J-1}$ to depend explicitly on $\mathbf{u}$ (otherwise $\widetilde{G}_J = 0$). |

---

## 3. Continuous Diffusion and Flow Sampling

For a condition $\mathbf{c}$, the sampler advances from $\mathbf{x}_0$ through states $\mathbf{x}_k$ at times $0 = t_0 < \cdots < t_N = T$, with base proposal $\widetilde{\mathbf{x}}_{k+1} = \Phi_\theta(\mathbf{x}_k, t_k, \mathbf{c}, \boldsymbol{\epsilon}_k)$ and terminal estimate $\widehat{\mathbf{x}}_{T\mid k} = D_\theta(\mathbf{x}_k, t_k, \mathbf{c})$ (Jacobian $J_k = \partial \widehat{\mathbf{x}}_{T\mid k} / \partial \mathbf{x}_k$).

![Continuous diffusion and flow constraint-handling pathways](../../figures/mechanism-generation-compare.svg)

*Figure 2. Four continuous-state constraint pathways: boundary reflection, feasible parameterization / convex PolyFlow steps, soft guidance versus hard state projection, and ECI terminal correction with interpolation.*

| Mechanism | Computation | Effect on sampling and feasibility |
| --- | --- | --- |
| **Terminal-loss training** | $\theta^\star \in \arg\min_\theta \bigl[\mathcal{L}_{\mathrm{gen}}(\theta) + \eta\,\mathbb{E}[V_{\mathbf{c}}(\mathbf{X}_T)]\bigr]$, $\mathbf{X}_T \sim p_\theta(\cdot\mid\mathbf{c})$, $\eta \ge 0$ | Shapes sampler parameters; a finite penalty can still leave violations in some draws. |
| **Boundary reflection** | $\mathrm{d}\mathbf{x}_t = \mathbf{v}_\theta\,\mathrm{d}t + \sigma(t)\,\mathrm{d}\mathbf{w}_t + \mathbf{n}_{\mathbf{c}}(\mathbf{x}_t)\,\mathrm{d}L_t$ | From a feasible start, reflection along the inward unit normal $\mathbf{n}_{\mathbf{c}}(\mathbf{x}_t)$ keeps the continuous path in $\mathcal{K}_{\mathbf{c}}$; nondecreasing local time $L_t$ grows only on $\partial \mathcal{K}_{\mathbf{c}}$. |
| **Manifold step** | $\mathbf{x}_{k+1} = \operatorname{Exp}_{\mathbf{x}_k}(\Delta t_k\,\mathbf{v}_k + \sigma_k\sqrt{\Delta t_k}\,\boldsymbol{\xi}_k)$, $\mathbf{v}_k, \boldsymbol{\xi}_k \in T_{\mathbf{x}_k}\mathcal{K}_{\mathbf{c}}$, $\Delta t_k = t_{k+1}-t_k$ | On a geodesically complete manifold, the exponential map keeps every iterate on $\mathcal{K}_{\mathbf{c}}$ ($\sigma_k = 0$ for deterministic steps). |
| **Feasible coordinates** | $\mathbf{u}_T \sim q_\theta(\cdot\mid\mathbf{c})$ on $\mathcal{U}_{\mathbf{c}}$, $\mathbf{x}_T = \Psi_{\mathbf{c}}(\mathbf{u}_T)$, $\Psi_{\mathbf{c}}(\mathcal{U}_{\mathbf{c}}) \subseteq \mathcal{K}_{\mathbf{c}}$ | Samples in unconstrained reference coordinates and maps to $\mathcal{K}_{\mathbf{c}}$ (e.g., inverse mirror map $\Psi_{\mathbf{c}} = \nabla\varphi^*$). |
| **Feasibility-preserving step (PolyFlow)** | $\mathbf{x}_{k+1} = (1 - \alpha_k)\mathbf{x}_k + \alpha_k \mathbf{b}_k$, $0 \le \alpha_k \le 1$, $\mathbf{x}_k, \mathbf{b}_k \in \mathcal{K}_{\mathbf{c}}$ | When $\mathcal{K}_{\mathbf{c}}$ is convex, every step remains feasible; PolyFlow finds $\mathbf{b}_k$ where a predicted ray hits the polytope boundary. |
| **ActSafeGuard** | $\mathbf x_{k+1}=\mathbf x_k+\min\{L_k,R_k\}\mathbf d_k$ | From a feasible state in a polytope, clip the proposed length $L_k$ to the boundary distance $R_k$ along the unit direction $\mathbf d_k$. PolyFlow instead learns a fraction of that distance. |
| **Gradient guidance** | $\mathbf{x}_{k+1} = \widetilde{\mathbf{x}}_{k+1} - \gamma_k J_k^\top \nabla V_{\mathbf{c}}(\widehat{\mathbf{x}}_{T\mid k})$ | Soft additive steer through $D_\theta$ using the terminal-estimate loss; does not guarantee hard feasibility by itself. |
| **State projection** | $\mathbf{x}_{k+1} = \Pi_{\mathcal{K}_{\mathbf{c}}}(\widetilde{\mathbf{x}}_{k+1})$ | Exact Euclidean projection snaps each iterate into $\mathcal{K}_{\mathbf{c}}$; sampling continues from the projected state. |
| **Terminal correction with interpolation (ECI)** | $\widehat{\mathbf{x}}_{T\mid k} = \mathbf{x}_k + (T - t_k)\mathbf{v}_k$, $\mathbf{x}_{T\mid k}^{\mathrm{corr}} = \Pi_{\mathcal{K}_{\mathbf{c}}}(\widehat{\mathbf{x}}_{T\mid k})$, $\mathbf{x}_{k+1} = (1-a)\mathbf{x}_0 + a\,\mathbf{x}_{T\mid k}^{\mathrm{corr}}$ ($a = t_{k+1}/T$) | With $\mathbf{v}_k = \mathbf{v}_\theta(\mathbf{x}_k, t_k, \mathbf{c})$, performs one Euler extrapolation to $T$, projects into $\mathcal{K}_{\mathbf{c}}$, and interpolates from $\mathbf{x}_0$. At $a=1$, returns the projected estimate. |
| **Candidate selection (SCG)** | $\mathbf{x}_{k+1}^{(j)} = \Phi_\theta(\mathbf{x}_k, t_k, \mathbf{c}, \boldsymbol{\epsilon}_k^{(j)})$ ($j=1,\dots,M$); $j^\star \in \arg\min_j V_{\mathbf{c}}(\widehat{\mathbf{x}}_{T\mid k+1}^{(j)})$; $\mathbf{x}_{k+1} = \mathbf{x}_{k+1}^{(j^\star)}$ | Ranks $M$ stochastic proposals by terminal-estimate loss; supports nondifferentiable evaluators. |

---

## 4. Discrete Constrained Decoding and Conditional Sampling

In autoregressive decoding, a legality mask keeps tokens that admit a valid completion, while the globally conditioned next-token law weights each choice by its completion probability $H_i(\mathbf{x}_{\le i}, \mathbf{c}) = \Pr_{p_\theta}(\mathbf{X} \in \mathcal{K}_{\mathbf{c}} \mid \mathbf{X}_{\le i} = \mathbf{x}_{\le i}, \mathbf{c})$:

$$p_\theta(x_i \mid \mathbf{x}_{<i}, \mathbf{c}, \mathbf{X} \in \mathcal{K}_{\mathbf{c}}) = p_\theta(x_i \mid \mathbf{x}_{<i}, \mathbf{c})\,\frac{H_i(\mathbf{x}_{\le i}, \mathbf{c})}{H_{i-1}(\mathbf{x}_{<i}, \mathbf{c})}.$$

After a prefix, the base model and a hidden Markov proxy assign token $a$ probabilities $p_a$ and $r_a$. Let $H_a^{\rm LM}$ and $H_a^r$ denote their respective probabilities of a valid suffix after $a$. Exact conditioning gives relative weights $p_a H_a^{\rm LM}$. Ctrl-G uses $p_a H_a^r$. P-GCD proposes with $p_a^w(r_a H_a^r)^{1-w}$ for $0<w<1$, then applies [particle weights](https://emliang.github.io/Hard-Constrained-ML-Survey/formulas/#formula-p-gcd) to target the conditioned base model.

For a masked-diffusion sampler with base transition $K_{k+1}(\mathbf{s}'\mid\mathbf{s})$, completed sequence $\mathbf{X}_N$ of length $n$ after $N$ steps, and current factorized proposal $r_k(\cdot\mid\mathbf{s},\mathbf{c})$, let $Z(\mathbf{s}';\mathbf{s})$ be the mass of valid completions of $\mathbf{s}'$ computed using the token probabilities at $\mathbf{s}$ for positions still masked in $\mathbf{s}'$ (so $Z_k(\mathbf{s},\mathbf{c}) = Z(\mathbf{s};\mathbf{s})$). Let $h_k(\mathbf{s}) = \Pr_\theta(\mathbf{X}_N \in \mathcal{K}_{\mathbf{c}} \mid \mathbf{X}_k = \mathbf{s})$ denote the base process's true probability of eventual validity.

![Discrete decoding: current proposal, probability correction, and trajectory conditioning](../../figures/mechanism-discrete-compare.svg)

*Figure 3. Discrete decoding mechanisms: single-step proposal masking (MAP vs. $q_k$), probability-space KL correction (CDD), and multi-step trajectory conditioning (frozen $M_{k+1}$ with TWISTER reweighting vs. exact Doob $h$-transform $K^*_{k+1}$).*

| Mechanism | Computation | Output or sampling law |
| --- | --- | --- |
| **Joint decoding of the current proposal** | $\mathbf{x}^\star \in \arg\max_{\mathbf{x}'\in\mathcal{K}_{\mathbf{c}}} r_k(\mathbf{x}'\mid\mathbf{s},\mathbf{c})$;<br>$q_k(\mathbf{x}\mid\mathbf{s},\mathbf{c}) = \dfrac{r_k(\mathbf{x}\mid\mathbf{s},\mathbf{c})\,\mathbf{1}\{\mathbf{x}\in\mathcal{K}_{\mathbf{c}}\}}{Z(\mathbf{s};\mathbf{s})}$ ($Z(\mathbf{s};\mathbf{s})>0$) | MAP returns a highest-probability valid completion; conditional sampling $q_k$ preserves relative probabilities among valid completions under the current proposal (COFFEE extends $q_k$ to dependent joint scores). |
| **Categorical probability correction (CDD)** | $\inf_{\boldsymbol{\pi}\in\Delta_{\mathcal{V}}^n} D_{\mathrm{KL}}(\boldsymbol{\pi}_k \Vert \boldsymbol{\pi})$ subject to $\operatorname{decode}_{\max}(\boldsymbol{\pi}) \in \mathcal{K}_{\mathbf{c}}$ | Adjusts one distribution on $\Delta_{\mathcal{V}}$ per position. When attained, greedy decoding under the chosen tie rule is valid; random draws can still violate $\mathcal{K}_{\mathbf{c}}$. |
| **Frozen one-step transition (TWISTER proposal)** | $M_{k+1}(\mathbf{s}'\mid\mathbf{s}) = K_{k+1}(\mathbf{s}'\mid\mathbf{s})\,\dfrac{Z(\mathbf{s}';\mathbf{s})}{Z(\mathbf{s};\mathbf{s})}$ ($Z(\mathbf{s};\mathbf{s}) > 0$) | Exact conditioned transition for the process with token probabilities held frozen at $\mathbf{s}$. |
| **Full trajectory conditioning (Doob $h$-transform)** | $K^*_{k+1}(\mathbf{s}'\mid\mathbf{s}) = K_{k+1}(\mathbf{s}'\mid\mathbf{s})\,\dfrac{h_{k+1}(\mathbf{s}')}{h_k(\mathbf{s})}$ ($h_k(\mathbf{s}) > 0$) | Conditions the actual base transition on final validity, accounting for later denoiser updates. With a random start, the initial law is reweighted by $h_0$ and renormalized. |

**Why TWISTER reweights particles:** proposing $\mathbf{s}' \sim M_{k+1}(\cdot\mid\mathbf{s})$ and multiplying each nonterminal particle weight by $Z(\mathbf{s}';\mathbf{s}') / Z(\mathbf{s}';\mathbf{s})$ (and multiplier $1$ on proposed terminal sequences, where no positions remain masked so both numerator and denominator equal the validity indicator) telescopes across steps. Provided the proposals cover every valid base trajectory, the normalized importance-weighted path distribution matches the exact base path law conditioned on final validity; a finite particle population approximates it.
