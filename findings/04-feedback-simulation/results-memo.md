# Illustrative feedback simulation: results memo

**Status: synthetic thought experiment—not a fitted model, efficacy estimate, incident detector or operational decision rule.** Prepared 23 December 2026. All numerical inputs are deliberately invented. No parameters were extracted or estimated from the paper, guide or empirical studies.

## Bottom line

Persistence follows from an **assumed balance of reinforcement and recovery**, not from the label “cognitive warfare.” With identical dynamics, a one-off shock and repeated exposure can reach the same positive equilibrium; with weaker feedback, both recover. Verification produces recovery in the baseline only because the model assumes that it durably attenuates endogenous reinforcement as well as incoming exposure.

**Fractal dimension and neural reprogramming are neither operationalized nor established by this toy model.** Its nonlinear term is not evidence for fractal processes, neural alteration, radicalization or societal collapse.

## 1. Translation from the supplied sources

Read: Mamun, *From Persuasion to Programmability*, supplied PDF, printed pp. 3–6; and the supplied `decision-guide.html` dated 16 December 2026. These are conceptual inputs, not calibration data. The guide’s external references were not independently reassessed for this simulation.

| Source proposition | Illustrative representation | What is not established |
|---|---|---|
| Specific-choice influence versus exhaustion/disruption (p. 3) | Compare one-off and repeated perturbations to a common disruption index | No empirical boundary between PSYOP and CW; belief change is not separately modeled |
| Overload and reinforcement in a “self-sustaining cycle” (p. 4) | External input plus state-dependent positive feedback | No agents, algorithm, social graph, echo-chamber topology or attacker strategy |
| Episodic versus continuous conditions and claimed memory effects (p. 5) | Stop every input at step 20; examine post-input dynamics | No long-range dependence or delayed collapse; the process is first-order Markov |
| Resilience beyond counter-narratives (p. 6); guide steps 2–4 | An assumed verification attenuation and proportional recovery | No quantified effectiveness of any real safeguard |

The one-off scenario is **persuasion-labelled exposure**, not a model of persuasive acceptance. Assigning it no feedback while assigning repeated exposure strong feedback would build the desired categorical distinction into the assumptions. Instead, all baseline scenarios share one response law.

## 2. Equations and assumptions

For transitions `t → t+1`:

\[
x_{t+1}=(1-d)x_t+(1-x_t)(1-s_t)(a e_t+b x_t).
\]

- `x[t] ∈ [0,1]`: abstract disruption index, not a measured probability or diagnosis.
- `e[t] ≥ 0`: synthetic external exposure; `a`: input gain.
- `b x[t]`: assumed reinforcement; `d x[t]`: recovery.
- `s[t] ∈ [0,1]`: assumed equal attenuation of exposure **and** reinforcement.
- `(1−x[t])`: saturation, chosen for boundedness, not inferred from the paper.

Baseline: `a=0.35`, `b=0.24`, `d=0.12`, `x[0]=0`, horizon 300 arbitrary steps. Verified exposure uses `s=0.65` throughout, including after exposure stops. Other scenarios use `s=0`. Safeguards have no cost, delay, fatigue, adverse effects or implementation failure; this favourable structure is an assumption, not a finding.

The code checks `a max(e)+b ≤ 1`, along with valid state and parameter ranges. Then the update preserves `[0,1]` without clipping. All tested parameter combinations satisfy this bound. The complete parameter/assumption table is in the workbook’s **Assumptions** sheet.

Four schedules:

1. **One-off shock:** `e[0]=0.60`, otherwise zero; total input 0.6.
2. **Repeated overload:** `e[0..19]=0.60`, then zero; total input 12.
3. **Repeated + verification:** same exposure as 2; sustained `s=0.65`.
4. **Repeated, matched total input:** `e[0..19]=0.03`, then zero; total input 0.6.

The repeated/shock comparison in 1–2 has **20 times different total input**. Scenario 4 controls that difference. “Overload” is only a schedule label: no separately validated overload threshold or cognitive-capacity mechanism is implemented.

## 3. Scenario results

`scenario-trajectories.png` shows transients and the full horizon. All values below are dimensionless simulation outputs, not effect sizes.

| Scenario | Peak through step 300 | x[20] | x[300] | Sum x[1..300] |
|---|---:|---:|---:|---:|
| One-off shock | 0.5000 | 0.4408 | 0.5000 | 146.31 |
| Repeated overload | 0.7665 | 0.7665 | 0.5000 | 155.32 |
| Repeated + verification | 0.4790 | 0.4790 | 0.000008 | 15.76 |
| Repeated, matched total input | 0.5000 | 0.3763 | 0.5000 | 142.51 |

Repeated exposure has a larger transient peak at the higher total dose. But **all three unsafeguarded paths approach 0.5**, including the matched-dose path. Duration alone does not explain this common persistence. Under these assumptions, spreading the same input over 20 steps gives a smaller finite-horizon cumulative index than the shock; repetition is not intrinsically worse on every metric.

The verified trajectory remains below the arbitrary descriptive cutoff `x<0.05` from step 64 through 300. This cutoff has no clinical, organisational or safety interpretation. Workbook blank recovery-time cells mean the criterion was not reached by step 300, not that recovery is empirically impossible. The cumulative index is a simple discrete sum, not welfare loss, decision errors or a calibrated burden measure.

## 4. Sensitivity: what drives divergence?

After input stops, write `B=b(1−s)` for sustained verification. The update becomes

\[
x_{t+1}-x_t=(B-d)x_t-Bx_t^2.
\]

For positive seeds and the tested parameter ranges with `d>0`:

- **`B<d`:** recovery to zero; near zero the per-step multiplier is `1−d+B`.
- **`B=d>0`:** recovery still occurs, but slowly: `Δx=−B x²`.
- **`B>d`:** the seeded path approaches `x*=1−d/B`.
- Zero input and `x[0]=0` leave the system at zero, even above the feedback boundary.

For baseline `b,d`, the boundary is `s=0.5`. At equality, recovery is slow; `s>0.5` makes the near-zero multiplier strictly less than one. **This is an algebraic boundary inside an invented model, not a recommended verification target.**

The workbook contains a full 13 × 11 × 21 sweep: `b=0..0.36` by 0.03; `d=0.04..0.24` by 0.02; `s=0..1` by 0.05—**3,003 runs** with repeated exposure. `sensitivity.png` displays three safeguard slices and the analytical boundary. A further **42 runs** vary repeated-input amplitude from 0 to 1 at `s=0` and `0.65`.

| Change from baseline repeated exposure | x[300] | Seeded post-input limit |
|---|---:|---:|
| Baseline | 0.500000 | 0.500000 |
| Lower feedback, b=0.09 | 0.000043 | 0 |
| Higher feedback, b=0.36 | 0.666667 | 0.666667 |
| Slower recovery, d=0.04 | 0.833333 | 0.833333 |
| Faster recovery, d=0.24 | 0.014328 | 0 |
| Weaker safeguard, s=0.25 | 0.333333 | 0.333333 |
| Boundary safeguard, s=0.50 | 0.028043 | 0 |
| Baseline safeguard, s=0.65 | 0.000008 | 0 |
| b=0.36, d=0.04, s=0.65 | 0.682540 | 0.682540 |

Thus `s=0.65` is not universally sufficient even inside the explored synthetic grid. Nonzero residuals at step 300 need not imply a nonzero asymptotic limit. No sweep density, parameter range or proportion of grid cells should be interpreted as a probability, uncertainty interval or prevalence estimate.

At baseline supercritical feedback, every positive amplitude tested without verification approaches the same 0.5 attractor; exactly zero exposure stays at zero. Exposure changes transients and cumulative values, but not the seeded long-run equilibrium in this particular structure. That sharp zero-versus-positive distinction is a limitation of the chosen feedback law, not an observed exposure threshold.

## 5. Counterexamples and structural limits

`counterexamples.png` tests four alternatives:

1. **No feedback (`b=0`):** all scenarios recover after exposure ends; repeated exposure alone is insufficient for indefinite persistence.
2. **Recovery dominates (`b=0.06`, `d=0.12`):** positive feedback exists, but all trajectories still approach zero.
3. **Critical feedback (`b=d=0.12`):** shock and repeated exposure recover slowly; their step-300 residuals are approximately 0.0244 and 0.0282. A long tail is not proof of permanent change.
4. **Verification withdrawn at step 20:** the protected trajectory rebounds and joins the same 0.5 attractor as the others. This is conditional on instant restoration of the original feedback, not an argument for permanent emergency safeguards.

The main scenario figure supplies a further counterexample: **different exposure schedules can converge to the same nonzero outcome**. Conversely, perfect modeled verification (`s=1`) with `x[0]=0` prevents any state increase by definition; that result is tautological, not intervention evidence.

An important untested structural alternative is verification that blocks only new exposure, not internal reinforcement. With positive residual disruption and baseline `b>d`, that alternative retains the 0.5 post-input attractor even if new input is completely blocked. Likewise, other saturation rules, adaptation, network structure, heterogeneous recovery or verification costs could change the predictions. Parameter sweeps do not test those model classes.

## 6. Testable implications before this can inform the guide

These are hypotheses to investigate—not predictions validated by this exercise. Any empirical study requires separate design, consent and ethics review; no neural-data collection or intrusive surveillance is implied.

| Conditional hypothesis | Benign test and discriminating observation |
|---|---|
| Endogenous reinforcement, rather than continued external exposure, sustains disruption | In a consented low-stakes information-processing task, stop external messages and measure ongoing recirculation and task errors. Persistent input must be excluded before interpreting a tail as feedback. Compare feedback and recovery-only models out of sample. |
| Repetition and total exposure are separable | Randomize equal-total-input schedules; compare error rates, authentication latency and recovery after input ceases. A repetition penalty at equal input would require additional mechanisms absent here. |
| Verification changes reinforcement, not merely immediate intake | Independently vary authenticated input and opportunities to recirculate material. Measure whether post-input persistence changes, not only the immediate response. |
| Recovery rates and safeguard durability determine tails | Measure baseline task recovery and follow-up after a time-limited safeguard, with benign content and no operational exposure. Distinguish rebound from renewed input or ordinary service failure. |

First establish a defensible measurement model connecting observable errors or authentication times to any proposed disruption construct. The present `x` has none. The simulation supports asking these questions; it cannot approve the decision guide, set escalation or exit thresholds, attribute hostile intent, diagnose lawful dissent, or justify mental-state inference. Retain the guide’s reversible, proportionate, rights-preserving safeguards and its requirement for expert sign-off.

## 7. Reproduce and inspect

From this project folder, with Python 3.10+ and `numpy`, `matplotlib`, `pandas`, `openpyxl` available:

```bash
python3 simulation.py --self-test
python3 simulation.py
```

The second command regenerates the workbook and three figures beside the script; `--out <directory>` redirects them. It does not regenerate this interpretive memo. The model is deterministic, has no random seed and fetches no external data. To change assumptions, edit the constants or scenario definitions and rerun; the workbook is a **static output snapshot**, not a spreadsheet-based simulator.

Workbook sheets: **Assumptions**, **Scenario metrics**, **Scenario trajectories**, **Sensitivity grid**, **Exposure sensitivity**, **Counterexample metrics**, **Counterexample traces**. In the withdrawal case, the metrics’ `safeguard` column records the final/post-input value; `safeguard_during_exposure` records the earlier value. Analytical limits assume a positive seed; the explicitly zero-exposure case remains zero. Floating-point values may display as zero despite very small positive residuals.

Validation covers absorbing zero, the no-feedback closed form, full-safeguard recovery, the positive fixed point, subcritical/critical recovery, exposure indexing and matched totals, boundedness, baseline safeguard ordering and invalid inputs. This checks implementation consistency, not empirical or conceptual validity.
