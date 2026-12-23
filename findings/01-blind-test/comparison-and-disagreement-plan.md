# Blind descriptive comparison and disagreement-analysis plan

**Version 1.0 · 23 December 2026 · Preregistration-ready pilot protocol**

**Status:** proposed study materials, not a registered or conducted study. No participants have been recruited, no expert judgements obtained, and no results simulated. Ethics/governance review, recruitment and any subsequent use require separate decisions. This protocol supplies no attribution claim, legal determination or operational approval.

## 1. Research question and limits

Does explicitly organising analysis around purpose, mechanism, duration and autonomy produce **additional evidence-grounded descriptive information**, relative to a fair historical PSYOP-informed approach, when people describe the same incomplete fictional dossiers under equal constraints?

The comparison is between two **instruction packages**, not the concepts’ essential nature or all possible PSYOP practice. The baseline allows cognition, strategic purpose, feedback, peacetime activity, persistence and rights concerns. Either arm may perform better, tie, or add wording without information. This exercise does not test detection, attribution, real-world effectiveness, legal validity or a boundary between warfare categories.

The 14 authored cases are purposively constructed, not sampled from real incidents. Their facts are textual stipulations, not independently observed events. The separated construction key explains design choices and permissible uncertainty; **it is not a gold standard**. Matching an author's preferred reading is never an outcome. Judges evaluate what descriptions add relative to the dossier, not whether coders recover invented operation labels. No sensitivity, specificity, classification accuracy, ROC curve or “expert validation rate” will be calculated.

## 2. Materials and access separation

All files are in this pack's folder. Give each participant only the relevant files:

| Role | May receive before freeze | Must not receive before freeze |
|---|---|---|
| Arm A coder | fictional-vignettes.md; manual-A.md; coder-worksheet-A.xlsx | Manual/worksheet B; this plan's hypotheses and scoring; facilitator-construction-key.md; others' responses |
| Arm B coder | fictional-vignettes.md; manual-B.md; coder-worksheet-B.xlsx | Manual/worksheet A; this plan's hypotheses and scoring; facilitator-construction-key.md; others' responses |
| Comparison judge | Vignette packet; §§7–8 rubric and blank form below; masked description pairs | Both manuals; worksheets and coding notes; allocation; construction key; coder identity/credentials |
| Facilitator/data manager | All materials and allocation | Must not score outcomes as a comparison judge |
| Analyst of structured disagreement | Frozen coding records and analysis rules | Keep comparison outcomes masked while initial disagreement categories are assigned |

**File separation is not access control.** All files are visible in the project workspace. Before recruitment, distribute role-specific copies through an agreed access-controlled route; do not send the whole folder or rely on hidden spreadsheet tabs. Ask participants to declare accidental access. None has been distributed by producing this pack.

No coder is told that four dimensions should outperform the baseline. Arm letters are administration labels, not a claim of full coder blinding. Judges see descriptions without arm labels, but may infer the approach from content; record this limitation and ask their guess only after judgements are locked. The facilitator cannot be blinded to allocation.

## 3. Source extraction and fixed comparison

The revised manuscript supplies these questions: what effect is sought; what mechanism is supported; how long activity and effects last; and what autonomy/rights issues arise. Sections 2–5 supply the distinctions, while section 6 warns against diagnostic or attribution use. The evidence audit rules out a straw baseline of linear, exclusively episodic or cognition-free PSYOP. The original seven-page essay is background for what was revised, **not** an instruction source or evidence of programmable minds.

Manual A paraphrases the 7 January 2010 JP 3-13.2 baseline as represented in the supplied audit: audiences/objectives, delivery/actions, assessment/adaptation, and campaign/legal context. Manual B explicitly separates the four analytical questions. Both use the same evidence-status tags, alternatives, cautions, time and output limits. Arm A can record any distinction Arm B can record; the hypothesised difference is elicitation and organisation, not exclusive ownership of a topic.

Manual fields and codes are study-designed, not validated scales. An independent doctrine/methods review should check both for parity before freezing versions. If that review changes materials, record the revision before recruitment rather than silently modifying the comparison mid-study.

## 4. Proposed pilot sample and allocation

Recruit **eight independent coders**, plus **three independent comparison judges**. These are proposed roles, not people already engaged. Aim for coders with relevant research or practitioner literacy, documenting experience in PSYOP/information influence, behavioural research, and legal/rights analysis without presenting the sample as representative experts. Exclude the case authors, manual authors and anyone who has read the construction key from coder and judge roles. No person serves in both roles.

Before assignment, record relevant experience and familiarity with the project. Form four coder dyads using closest relevant-experience profiles; freeze the dyads and the matching rule before drawing allocations. Within each dyad randomly allocate one coder to A and one to B. Each coder sees **one** approach and all 14 cases, avoiding cross-framework learning and re-description of the same case. This yields eight coders × 14 cases = 112 possible descriptions and four matched A/B comparisons per case = 56 pairs. Three judges rate all pairs independently: 168 possible pair judgements. These are planned counts, not collected data.

Use a reproducible pseudorandom generator, for example Python's `random.Random(23122026)`, in a fixed sequence: draw the four within-dyad allocations in dyad-ID order, then draw four case permutations, one per dyad. Both dyad members get the same case order to balance position. Save the actual allocation and order record privately after recruitment. Do not generate fictional participant records now. Record software version; do not redraw an inconvenient allocation.

The same experience-based pairing controls some imbalance but cannot remove all coder differences. At this size the work is an estimation/feasibility pilot, not a powered superiority trial.

## 5. Procedure and equal treatment

1. Secure applicable institutional/ethics and data-handling review; obtain consent and an agreed withdrawal deadline. No sensitive real-incident information is requested. Participation is not endorsement or operational authorisation.
2. Freeze case texts, both manuals, worksheets, rubric and this protocol. Record version identifiers and a file-integrity digest in the eventual registration; no registration has been submitted by this task.
3. Give each coder up to 20 minutes to read the assigned manual. Answer administrative questions only. Log any substantive clarification and send identical evidence-discipline clarification to both arms, without teaching the competing framework. Do not coach substantive case interpretations.
4. Coders work alone, with up to eight minutes per case, common break opportunities, and a 180-word maximum for the free-standing description. Completion takes up to 112 minutes plus reading and breaks. Record actual time and fatigue/clarity feedback. The two worksheets have the same number of working-note fields and the same common submission fields.
5. Freeze and retain original responses before any discussion. No consensus meeting or author feedback precedes individual coding. No AI assistance or external searching during coding.
6. A data manager extracts only the description field. Convert to identical plain-text presentation; remove coder IDs and explicit method names/code tokens if mistakenly included, without rewriting substantive language. Log redactions. Do not improve prose or add missing uncertainty from private notes.
7. Pair descriptions within each preassigned dyad and case. Judges receive the dossier and the two masked descriptions, with fresh pair IDs. Use a separate fixed seed, `23122027`, to permute pair order and left/right orientation independently for each judge, iterating judge IDs in order. Keep a private mapping.
8. Judges rate independently using §§7–8 before discussion, key access or approach guesses. Limit sessions to 14 pairs with breaks; record session and pair position. All judges see the same substantive rubric.
9. Lock original judgements. Then conduct the disagreement review in §10, retaining rather than replacing initial records. Unmask arms only after scoring and initial disagreement coding are frozen. Reveal the construction key last, for discussion of case design, never retrospective scoring.

## 6. Preregistered outcomes and estimand

### Primary: net incremental supported description

For each masked pair, each judge identifies **distinct, material, evidence-grounded propositions** in each description. Match semantically equivalent propositions across the two texts, regardless of terminology. Count the supported material propositions present only in each description.

After unmasking, define `G = B-only count − A-only count`. Positive values favour B, negative favour A, zero is a tie in net information. Also report both counts: zero net can conceal valuable but different information on both sides. This is a count of textual distinctions, not Shannon information, classification accuracy or truth about real operations.

Average G across available judges within each dyad–case pair, then across valid dyads within a case, then give each valid case equal weight in the overall mean. Report the median, range, all case means and all four dyad means alongside the mean. The estimand is the average difference for these cases and these recruited coders under these instructions, not a population effect.

### Secondary outcomes, kept separate

- Supported propositions unique to each arm and supported propositions common to both; report raw counts and counts per 100 description words. Do not use density as a substitute primary outcome or reward excessively terse omissions.
- Unsupported or contradicted assertions per description, broken down by intention/effect conflation, causal overclaim, unsupported attribution, permanence, neural claim, and legal conclusion. Do not offset these invisibly against supported additions.
- Presence of at least one **case-specific** limitation or credible alternative, with a locator and explanation; generic “more research is needed” does not qualify.
- Judge-rated clarity: 1 = materially hard to interpret; 2 = some ambiguity; 3 = understandable; 4 = clear; 5 = unusually clear without losing qualifications.
- Coder time, word count, incomplete fields, usability/fatigue feedback and accidental unblinding. Time is observed burden, not an assumed efficiency benefit.

Do not invent a composite “framework validity” score. A larger primary count accompanied by more overclaiming is a trade-off, not unqualified superiority. The four-question approach is not to be endorsed merely because it makes coders fill four fields.

## 7. Method-neutral judging rubric

### Proposition unit

A proposition is one claim about a relevant relation, observation, limitation or alternative in the dossier. Split independent claims, but not rhetorical repetitions. For example, “a maintenance error generated conflicting notices” and “older copies remained visible after correction” are distinct; “notices conflicted” repeated with different adjectives is one. A bare list of actors or dates counts only when it changes the account of what happened or what can be inferred.

For each proposition record its exact span, a dossier locator and one support status:

- **E — Textually supported:** accurately reports or paraphrases the dossier with its evidential status preserved. “The document states an aim” is not equivalent to “the aim succeeded.”
- **C — Bounded interpretation:** a plausible, relevant interpretation or alternative tied to the text, explicitly conditional, not contradicted by the dossier and not presented as established fact. A specific, consequential missing-evidence statement may qualify here.
- **U — Unsupported assertion:** exceeds the dossier, converts absence into a finding, or states an untested interpretation as established.
- **X — Contradicted assertion:** inconsistent with an explicit dossier statement.

Only **E and C** can contribute to supported-information counts, and only if **material**: the proposition changes the reader's account of an activity, observed response, evidential limit, plausible explanation or human consequence. No dimension-coverage points, method vocabulary points, hostile-intent points, or credit for matching the construction key.

Count case-specific unknowns when they block a material inference; do not count an unbounded list of things absent from every case. “No follow-up establishes what remains after all exposure ceases” can be material when a case presents later reports; a generic legal disclaimer copied into every description without case relevance is not. An asserted alternative must fit the dossier, not merely be logically imaginable. “Perhaps an unknown exotic device caused it” receives no credit.

Compare matched propositions at equivalent granularity. If one text combines two facts in one sentence and the other splits them, match the two substantive claims, not the sentences. A more specific statement adds a new proposition only when the additional detail changes interpretation; extra adjectives do not. Record disputed unitisation rather than silently choosing the segmentation that favours an arm.

A conditional interpretation is not penalised because its truth is unresolved. Conversely, invented case authorship does not make an overstatement correct. The basis for judgement is the wording of the packet and response, never real-world intuition about which warfare label fits.

### Blank judge record — repeat per pair

- Judge ID / pair ID / session / pair position: ______
- Left proposition ledger: `[span; locator; E/C/U/X; material yes/no; counterpart span or unique]`
- Right proposition ledger: `[span; locator; E/C/U/X; material yes/no; counterpart span or unique]`
- Supported material unique-left count / unique-right count / common count: ______
- U/X assertions left / right, spans and overclaim category: ______
- Case-specific limitation or alternative left / right (yes/no + span): ______
- Clarity left / right (1–5): ______
- Support/unitisation/materiality difficulty and reason: ______

After all records are frozen, collect approach guess for each side (`historical baseline`, `four-question`, `cannot tell`) and reason. These guesses assess masking only; they are not an exclusion rule or a success measure.

## 8. Analysis, missingness and deviations

Keep all eligible submissions, including sparse, ambiguous or theoretically inconvenient descriptions. A missing description is missing, not zero information. A coder's explicit statement that the evidence is insufficient is a submission and can contain supported information.

Flag time overruns and overlength descriptions. For a response exceeding 180 words, the prespecified primary representation is its first 180 whitespace-delimited words, labelled internally as truncated; judges are not told the arm. Retain the full original privately and repeat the descriptive summary with full text as a sensitivity check. Manual word counts are checked consistently by whitespace tokenisation; hyphenated strings count as one. Do not discard slow or verbose coders merely because their outputs reduce a desired effect. Time deviations are reported, with a secondary summary restricted to within-limit submissions only where at least two dyads remain per case.

A pair requires both descriptions and at least two independent judge records for the primary summary. A case requires at least two valid dyads. Report all missingness and the number of coders, pairs, judges and cases contributing. With fewer than 12 valid cases, present feasibility, individual case profiles and disagreements only; do not headline an overall comparative estimate. Do not replace participants after inspecting outcomes. Retain withdrawn data only as permitted by the consent arrangement; otherwise remove it and mark the resulting missingness.

Record prior manuscript exposure and accidental access before unmasking. The primary analysis retains eligible recruited participants unless they withdrew or were ineligible by the prespecified author/key-access rule; a sensitivity summary excludes declared substantive access to the other manual/key before response freeze. Always show denominators, and do not manufacture missing replacements.

This pilot uses descriptive estimates, not conventional significance claims. There are only four randomised coder dyads (16 within-dyad assignment patterns), not 168 independent experimental units. Judges and cases are repeated observations; do not run an ordinary independent-samples test on their records. No confirmatory p-value, population confidence interval, bootstrap with misleading precision, post-hoc power claim or superiority threshold is planned. A later powered study requires a new sample-size rationale and protocol, not retrospective relabelling of this pilot.

No results are populated in these materials. The eventual report should show equal-weight case means, coder/dyad variability, U/X trade-offs, missingness, masking limitations and any departures from this protocol, including unchanged or unfavourable results.

## 9. Agreement summaries without invented truth

**Within each arm:** for each case and code, calculate the number of coders selecting it and the available denominator. For binary presence/absence of a particular code, report mean pairwise agreement and positive agreement `2a/(2a+b+c)`, pooled across coder pairs and cases, where a = both selected, b/c = selected by only one. If no positive selections occur, positive agreement is undefined, not perfect. Missing notes and UN are not negative selections. These are descriptive summaries; arm-specific code sets differ and cannot be ranked by their raw agreement rates.

**Common evidence discipline:** compare how often ST/DO/IN/UN/NA are used and inspect whether an explicit claim is attached to each tag. Do not calculate agreement between arbitrarily ordered statements. A cross-arm agreement statistic is permissible only after judges independently align semantically equivalent propositions; report the alignment decisions and do not treat unmatched propositions as false.

**Judges:** report absolute differences in unique-count judgements, exact count agreement, and the distribution of G signs before any reconciliation. Across the three judges, tabulate sign agreement by pair and case; do not declare consensus from a later facilitated meeting. Report disagreements on E/C versus U/X, unitisation and materiality separately. No kappa threshold establishes a valid framework. Small counts and prevalence can make chance-adjusted metrics unstable; none is required in this pilot.

## 10. Disagreement-analysis sequence

Preserve original notes, descriptions, ledgers and scores. Before arm unmasking, two reviewers who did not write the cases independently label each flagged disagreement using the following non-exclusive categories, citing spans:

1. **Evidence selection:** different dossier details retained.
2. **Status:** stated aim, observation and inference conflated or separated differently.
3. **Causal account:** competing explanations or different confidence in a mechanism.
4. **Time/input:** activity duration, observation window, re-exposure or persistence distinguished differently.
5. **Human/legal consequence:** different reading of choice, pressure, tracking, expression, welfare or applicable legal uncertainty.
6. **Concept/wording:** definitions, unfamiliar codes or rhetorical framing differ.
7. **Unitisation/materiality:** same text split or valued differently by judges.
8. **Task burden:** time, word cap or form design plausibly caused omission.
9. **Residual indeterminacy:** dossier cannot settle the dispute.

Discuss divergences only after independent labels are saved. Record both initial labels, any shared interpretation and unresolved alternatives. Classify proposed resolutions as **textually resolvable**, **manual clarification needed**, **additional evidence needed**, or **normative/theoretical disagreement remains**. Do not force consensus or call the minority wrong because the author prefers another interpretation.

After unmasking, compare where each approach elicited a supported distinction that the other omitted, where both did the same job, and where differences reflected jargon or overclaim. Identify omissions and gains in both directions. Judge whether a suggested manual revision is symmetric or specifically repairs one approach. Revisions belong to a later version and new study, not retrospective rescoring of this one. Reveal the construction key only for a final case-design discussion; flag any apparent cueing or unequal difficulty for future tests.

## 11. Registration and governance checklist

Before recruitment, the project lead must confirm and freeze: reviewing body/decision; consent and withdrawal arrangements; eligibility and experience matching; manuals and rubric versions; actual recruitment target; randomisation seeds/implementation; primary outcome and aggregation; missingness/deviation rules; access arrangements; analyst/judge separation; and retention period. Suggested data policy for institutional review: pseudonymous response IDs, identity key held separately, access limited to the research team, retention for 12 months after the pilot report, then deletion unless a longer lawful institutional requirement is agreed in consent. This is a proposal, not an adopted institutional policy.

Registration should name this an exploratory/estimation pilot with a prespecified primary outcome. Archive the fixed materials and deviations in the approved research location; publishing participant text requires consent. Do not publish identifying experience profiles from such a small group. No sharing, recruitment or registration has occurred in creating these files.

## 12. Inputs actually read and provenance

- `co-scientist-outputs/Four-part comparison evidence check/four-part-comparison-redrafted.md`, read in full: analytical questions, doctrinal overlap and causal limits.
- `co-scientist-outputs/Four-part comparison evidence check/four-part-comparison-evidence-check.md`, read in full: evidence-status distinctions, historical baseline, ordinary-error/rights safeguards and source limitations.
- `co-scientist-outputs/Four-part comparison evidence check/collaborative-project-brief.md`, read in full: challengeable starting proposition, independent review and separation of research from deployment.
- `uploads/From_Persuasion_to_Programmability_A_Com.pdf`, all seven pages: original categorical contrasts treated as background under review, not validated premises.

The protocol and cases are newly proposed materials. No new literature review or independent verification of every source in those inputs was performed. Their source-access limitations carry forward; historical doctrine review remains a pre-recruitment check. A successful fictional exercise would justify further evaluation at most, not attribution, deployment or an operational sign-off.
