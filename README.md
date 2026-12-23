# Defensive Decision Guide for Cognitive Warfare: Findings from Simulations, a Blind Test, and Review Instruments

**Author:** Dr Syed Muntasir Mamun  
**ORCID:** [0000-0001-6845-2853](https://orcid.org/0000-0001-6845-2853)  
**Date:** 23 December 2026  
**Series:** KSCCN  
DOI: [10.5281/zenodo.25565341](https://doi.org/10.5281/zenodo.25565341)

## Abstract

This report brings together six sets of findings produced on 23 December 2026 within the collaborative project on psychological operations, cognitive warfare and the protection of decision-making, whose defensive decision guide is not approved for operational use. The project asks what analytical value the cognitive-warfare concept adds to established accounts of psychological operations and information influence, and how a defensive guide can reflect the evidence without turning conceptual claims into operational authority. Its revised comparison organises that question around four dimensions—strategic purpose, mechanisms, temporality, and autonomy and law—treated as questions for comparative inquiry rather than validated diagnostic criteria.

The six outputs are: (1) a preregistration-ready pilot protocol, with two coding manuals, coder worksheets, fourteen fictional case vignettes and a facilitator construction key, for a blind descriptive comparison of the four-question approach against a historical psychological-operations-informed baseline; (2) a concept crosswalk of the four dimensions against five recent cognitive-warfare definitions and the 2010 Joint Publication 3-13.2 baseline, with a contribution and overlap memo; (3) a proposed field log for decisions and outcomes, with a data dictionary, coding manual and fictional worked examples; (4) an illustrative feedback simulation of disruption and recovery; (5) a synthetic model of the costs of defensive overreaction; and (6) a draft rights-review annex with an action and safeguard review matrix.

Across the outputs, the four dimensions are positioned as a structured, evidence-disciplined way to compare rival influence claims, not as a boundary separating psychological operations from cognitive warfare. The simulations use deliberately invented inputs, are toy or synthetic models and are not for operational use; the blind test has not been run by coders; the field log and rights annex are proposed instruments, and the annex is a draft checklist, not legal advice. The original output files are provided as supplementary material.

## Status of the findings

- The simulations use deliberately invented inputs; they are toy or synthetic models and are **not for operational use**.
- The blind descriptive comparison **has not been run by coders**; its materials are proposed study materials with no results.
- The field log is a proposed template (version 0.1-PROPOSED), not approved for operational use; its worked examples are fictional.
- The rights-review annex is a draft checklist, **not legal advice**, and is not approved.

## Contents

| Path | Description |
|---|---|
| `Mamun_Defensive_Decision_Guide_Cognitive_Warfare_Findings.pdf` | The compiled report (KSCCN format). |
| `source/co-scientist-findings-source.md` | Compiled markdown source of the report. |
| `source/build_findings.py` | ReportLab script that builds the PDF from the original outputs. |
| `source/make_source_md.py` | Script that compiles the markdown source. |
| `supplementary-files.zip` | The 25 original output files, unchanged, in their six folders. |
| `findings/01-blind-test/` | Blind descriptive comparison: protocol, manuals A and B, fictional vignettes, facilitator construction key, coder worksheets A and B. |
| `findings/02-concept-crosswalk/` | Four-dimension concept crosswalk and contribution and overlap memo. |
| `findings/03-field-log/` | Field log workbook for decisions and outcomes. |
| `findings/04-feedback-simulation/` | Results memo, assumptions and results workbook, three figures, `simulation.py`. |
| `findings/05-overreaction-costs/` | Interpretation memo, synthetic assumptions workbook, three figures, `defensive_response_model.py`. |
| `findings/06-rights-annex/` | Rights-review annex (PDF and HTML) and action-safeguard review matrix. |
| `LICENSE` | Creative Commons Attribution 4.0 International. |

## How to run the simulations

Both scripts need Python 3.10 or later with `numpy`, `matplotlib`, `pandas` and `openpyxl`:

```bash
pip install numpy matplotlib pandas openpyxl
```

Feedback simulation (regenerates `assumptions-and-results.xlsx` and three PNG figures beside the script):

```bash
cd findings/04-feedback-simulation
python3 simulation.py --self-test
python3 simulation.py
```

Defensive response model (refreshes the three PNG figures; it reads `synthetic-assumptions.xlsx` and does not rewrite it):

```bash
cd findings/05-overreaction-costs
python3 defensive_response_model.py --test
python3 defensive_response_model.py
```

To rebuild the report PDF (needs `reportlab`, `markdown`, `openpyxl` and `Pillow`, and the Liberation and DejaVu fonts):

```bash
cd source
python3 build_findings.py
```

## Licence

Creative Commons Attribution 4.0 International (CC BY 4.0). See `LICENSE`.
