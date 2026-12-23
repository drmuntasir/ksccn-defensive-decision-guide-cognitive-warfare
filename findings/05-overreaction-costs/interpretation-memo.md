# Costs of defensive overreaction: synthetic response trade-offs

**23 December 2026 · Specialist-discussion prototype · NOT APPROVED FOR OPERATIONAL USE**

## Interpretation in brief

There is no response that has the lowest assumed loss across all illustrations. Correction has the lowest loss in the baseline and high false-escalation-cost examples; bounded escalation has the lowest loss in the two higher-disruption/harm examples. Verification/protection becomes comparatively attractive in parts of the one-way and joint sensitivity exercises. These are consequences of invented utilities and response-effect assumptions—not measured benefits, real threat probabilities, or a recommendation to escalate.

The deliverables are saved in the opening save location requested for this chat; no duplicate set was made in the alternative `Defensive response tradeoffs` folder.

## 1. Translation of the supplied guide

| Model option | Guide anchor and bounded interpretation |
|---|---|
| Correction | Step 3A: an accurate factual correction or service update through established channels. Immediate delivery is assumed, not established; efficacy is not validated. |
| Verification/protection | Steps 3B–C: authenticate consequential instructions on an established independent channel, protect verification time and use existing continuity safeguards. Interim protection and later benefits are hypothetical. |
| Bounded escalation | Step 1 and coordination in Step 3B: authorised internal incident coordination and a temporary service safeguard with a named owner and review. This stylised package is not a new guide branch or delegated authority. It excludes public attribution, speech restrictions, intrusive monitoring and new emergency powers. |

The guide permits overlapping responses. Here the options are **standalone packages** to expose trade-offs, not mutually exclusive incident categories. No combined or evidence-adaptive policy is modelled. In a live urgent safety, service or cyber incident, follow existing approved procedures; do not use this comparison to postpone them. Reversibility is partial and action-dependent, not a guarantee that any intervention can be undone.

## 2. What the numbers mean

The workbook contains **only synthetic assumptions**. No incident records, observed outcomes, elicited expert probabilities, fitted parameters or empirical utility estimates were used. The three supplied documents provide scope and governance constraints, not numerical calibration.

The baseline uses an invented incident base rate **p = 0.10**, potential harm **H = 100** loss points over **T = 24 hours**, false-escalation burden scale **F = 20** points, verification delay **d = 6 hours**, and recoverable burden share **R = 0.60**. The “incident-present” state means consequential service disruption would remain without a response—not that an attacker exists. The other state may still contain misinformation, an error or a legitimate grievance. **p is not an attribution probability or an event-specific posterior.**

Loss points place otherwise different consequences on an assumed common scale; utility is negative loss. That aggregation is itself contestable. The action table separately exposes effort, post-rollout prevention, interim protection, rollout delay, burden multiplier, rollback success and burden when disruption is present. All are editable and arbitrary. Their ordering is not evidence that escalation is faster or more effective.

### Transparent calculation

For each action, let `f = min(d × m / T, 1)`, where `m` is its rollout-delay multiplier. Expected assumed loss is:

`L = effort + p × H × q × f + p × H × (1 − e) × (1 − f) + F × b × (1 − R × r) × [(1 − p) + p × g]`

- `q`: fraction of incident harm still accruing during rollout; `e`: fraction prevented afterwards.
- `b`: action burden relative to the false-escalation scale; `r`: success in removing the recoverable share at review.
- `g`: burden in the incident-present state relative to the absent state; baseline 0.20 for all options.

This exactly enumerates two hypothetical states; it is not a Monte Carlo estimate. Harm accrues uniformly over the fixed horizon. Burden recovery is accounted for at review within that assessment, with no discounting or duration model. Recovery reduces response burden only, not incident harm, disclosures, lost opportunities or legal violations. Rights and lawful authority are **prior constraints**, not costs that sufficiently large benefits can outweigh.

## 3. Reading the figures

**Figure 01 — one-way sensitivity.** Each curve varies just one of p, H, F, d and R. Ranges are editable stress-test choices, not plausible real-world bounds or confidence intervals. Dotted lines mark the baseline. Greater incident harm makes assumed prevention more valuable; greater unnecessary-response burden penalises escalation most. Delay increases harm for the default action parameters, while recovery reduces burden. The flat correction-delay curve follows its assumed immediate rollout. Intersections are mathematical equivalences under fixed assumptions—not validated or operational thresholds.

**Figure 02 — delay × reversibility.** Two continuous difference maps compare verification/protection minus correction and escalation minus verification/protection. Negative values favour the first option solely on assumed loss. All other parameters remain at baseline. The plot deliberately avoids recommended regions or deployment boundaries; it is not a global robustness or probabilistic uncertainty analysis.

**Figure 03 — named scenarios.** Components separate effort, harm during rollout, harm afterwards and response burden after recovery. Panel x scales differ.

| Entirely synthetic illustration | Correction | Verification/protection | Bounded escalation |
|---|---:|---:|---:|
| Baseline | 8.79 | 9.91 | 23.83 |
| Higher disruption/harm: p = 0.30, H = 500 | 106.65 | 61.86 | 37.73 |
| Higher false-escalation burden: F = 120 | 12.75 | 25.68 | 102.03 |
| Higher disruption/harm plus d = 36 hours | 106.65 | 95.61 | 51.80 |

Unspecified inputs inherit baseline. These examples were chosen to expose dependence on assumptions, not to represent incident classes or frequency. In the long-delay example, verification finishes outside the 24-hour horizon; interim protection still operates, but its post-verification benefit is not counted.

**Counterintuitive arithmetic:** at baseline, escalation's loss decreases as p rises. The model removes enough absent-state burden (through assumed `g = 0.20`) to outweigh added incident harm. This does not mean greater disruption is beneficial. Review `g`, `F` and the aggregation before interpreting this slope; setting `g = 1` removes that particular burden-discount mechanism.

## 4. Limits and specialist decisions

Verification delay is modelled, but **verification accuracy and evidence updating are not**: no sensitivity, specificity, posterior or contingent escalation rule is assumed. Further omissions include nonlinear/late harm, recurrence, response combinations, correction amplification/backfire, heterogeneous effects, accessibility barriers, correlated assumptions, staffing constraints and causal attribution. Delay saturates at the horizon; no harm beyond it is counted. Changing T while holding H fixed changes the assumed hourly harm rate, so these inputs must be reviewed together. Different interim and post-rollout effect assumptions can change even the direction of a delay effect.

Before a field study, specialists should challenge the response definitions, whether the common loss scale is defensible, the ranking of efficacy and delay, what burden can actually be reversed, and the `g` discount. If any scenario inputs are later evidence-informed, record provenance, population, endpoint and uncertainty separately; do not relabel today's synthetic outputs as measured outcomes. Candidate later measurements include verified service-disruption duration, authentication time, documented decision errors, staff workload and adverse communication effects. None is measured here, and a tabletop exercise would establish neither causal effectiveness nor detection validity.

### Required approvals—all outstanding

- **Legal/privacy and records/data governance:** jurisdiction, lawful powers, necessity, proportionality, authorised collection, access, retention and any disclosure. No new monitoring or mental-state inference is permitted by this model.
- **Human-rights, ethics and accessibility:** protect lawful expression and grievances, assess unequal burdens and communication access, and exclude prohibited actions regardless of computed loss.
- **Communications:** whether to respond, message accuracy, amplification risks, trusted channels, audience effects and correction/withdrawal plans. No public allegation follows from a model output.
- **Incident-response, operations, cyber and safety leads:** compatibility with existing urgent procedures, capacity, authenticated channels, ownership, review timing, rollback feasibility and exit conditions.
- **Research/measurement and local release authority:** define evaluation outcomes and baselines, obtain applicable institutional ethics/data approvals before participant or sensitive-data work, and separately authorise any operational application. Author review, specialist agreement and local operational release are distinct decisions.

## 5. Reproduction and checks

Edit blue numeric inputs in `synthetic-assumptions.xlsx`; blank scenario overrides inherit global inputs. Excel/LibreOffice recalculates the Results sheet. From this folder run:

```bash
python3 defensive_response_model.py --test
python3 defensive_response_model.py
```

Dependencies: Python 3, NumPy, matplotlib and openpyxl. No downloads or random seed are needed. Rerunning refreshes the three PNGs, not the workbook or this memo; the table above records the delivered defaults and must be updated if inputs change. `--init` creates a workbook only when none exists. The script docstring and workbook describe each parameter and equation.

**Checks completed:** six analytic/edge/input tests passed; all 60 workbook component/total values matched Python; edited-input inheritance and invalid-input rejection passed; workbook recalculation reported 168 formulas with zero errors. These verify implementation consistency, not empirical validity or approval.

## Source traceability

All three supplied documents were read in full. No new literature review or external-source revalidation was performed.

1. [Redrafted defensive guide](../Four-part%20comparison%20evidence%20check/defensive-decision-guide-redrafted.md), 19 December 2026: Steps 1, 3A–C and 4; section 6 approval and safeguards. Source of action scope, reversible-measure emphasis, review and exit requirements—not numeric effects.
2. [Collaborative project brief](../Four-part%20comparison%20evidence%20check/collaborative-project-brief.md), 19 December 2026: workstream B and Boundaries. Source of prototype/tabletop limits and separate research approvals.
3. [Role-specific review packet](../Expert%20adjudication%20pack%20for%20disputed%20claims/role-specific-review-packet.md), 19 December 2026: I2 and G01–G05. Source of review questions about coordination, attribution, reversibility, metrics, rights and release. Its quoted G passages refer to an older HTML guide; they are not treated as current redraft wording or completed expert sign-off.
