#!/usr/bin/env python3
"""Compile the editable markdown source of the findings report from the original outputs and workbook dumps."""
import os, sys, glob
import openpyxl
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_findings as B

SRC = B.SRC
def annex_text():
    from html.parser import HTMLParser
    import re
    class P(HTMLParser):
        def __init__(s):
            super().__init__(); s.out=[]; s.skip=False
        def handle_starttag(s,t,a):
            if t in ('style','script'): s.skip=True
            if t in ('p','div','section','h1','h2','h3','h4','li','tr','br','footer','header'): s.out.append('\n')
            if t in ('td','th'): s.out.append(' | ')
            if t=='li': s.out.append('- ')
        def handle_endtag(s,t):
            if t in ('style','script'): s.skip=False
        def handle_data(s,d):
            if not s.skip: s.out.append(d)
    q=P(); q.feed(open(os.path.join(SRC,'06-rights-annex','rights-review-annex.html'),encoding='utf-8').read())
    return re.sub(r'\n\s*\n+','\n',''.join(q.out))
OUT = B.SRCOUT
parts = []
def add(t): parts.append(t.rstrip() + '\n')
def md(path):
    add(open(path, encoding='utf-8').read())
def sheet_md(path, name, skip_rows=0):
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb[name]
    rows = [[('' if v is None else str(v).replace('|', '\\|').replace('\n', ' ')) for v in r] for r in ws.iter_rows(values_only=True)]
    rows = [r for r in rows[skip_rows:] if any(x.strip() for x in r)]
    if not rows: return
    n = max(len(r) for r in rows)
    rows = [r + [''] * (n - len(r)) for r in rows]
    add('| ' + ' | '.join(rows[0]) + ' |')
    add('|' + '---|' * n)
    for r in rows[1:]:
        add('| ' + ' | '.join(r) + ' |')
    add('')

add('# ' + B.TITLE)
add('')
add('*' + B.SUBTITLE + '*')
add('')
add(B.AUTHOR + '  ')
add('ORCID: ' + B.ORCID + '  ')
add('Report | ' + B.DATE)
add('')
add('## Abstract')
for a in B.ABSTRACT: add(a + '\n')
add('**Keywords:** ' + B.KEYWORDS)
add('')
add('## 1. Introduction')
for kind, val in B.INTRO:
    if kind == 'li':
        for x in val: add('- ' + x.replace('<b>', '**').replace('</b>', '**'))
        add('')
    elif kind == 'h1':
        add('### ' + val + '\n')
    else:
        add(val + '\n')
for n, title, note in B.PARTS:
    add('\n---\n')
    add(f'## {n}. {title}')
    add('*' + note + '*')
    add('')
    if n == 2:
        md(SRC + '/01-blind-test/comparison-and-disagreement-plan.md')
        add('\n### 2.13 Manual A\n'); md(SRC + '/01-blind-test/manual-A.md')
        add('\n### 2.14 Manual B\n'); md(SRC + '/01-blind-test/manual-B.md')
        add('\n### 2.15 Fictional case set\n'); md(SRC + '/01-blind-test/fictional-vignettes.md')
        add('\n### 2.16 Facilitator construction key\n'); md(SRC + '/01-blind-test/facilitator-construction-key.md')
        add('\n### 2.17 Coder worksheets A and B\n')
        add('Blank templates. Sheets V02-V14 repeat V01 except for the case identifier.\n')
        for arm in 'AB':
            p = f'{SRC}/01-blind-test/coder-worksheet-{arm}.xlsx'
            for sh in ['Start here', 'V01', 'Feedback']:
                add(f'#### Worksheet {arm}: {sh}\n'); sheet_md(p, sh)
    elif n == 3:
        md(SRC + '/02-concept-crosswalk/four-dimension-concept-crosswalk.md')
        add('\n### 3.6 Contribution and overlap memo\n'); md(SRC + '/02-concept-crosswalk/contribution-and-overlap-memo.md')
    elif n == 4:
        p = SRC + '/03-field-log/incident-log.xlsx'
        for sh in openpyxl.load_workbook(p).sheetnames:
            add(f'### Sheet: {sh}\n'); sheet_md(p, sh)
    elif n == 5:
        md(SRC + '/04-feedback-simulation/results-memo.md')
        p = SRC + '/04-feedback-simulation/assumptions-and-results.xlsx'
        add('\n### 5.8 Workbook: assumptions and results\n')
        for sh in ['Assumptions', 'Scenario metrics', 'Exposure sensitivity', 'Counterexample metrics']:
            add(f'#### Sheet: {sh}\n'); sheet_md(p, sh)
        add('Sheets Scenario trajectories (301 rows), Sensitivity grid (3,003 runs) and Counterexample traces (3,612 rows) are reproduced only in part in the PDF; the full sheets are in the supplementary workbook.\n')
    elif n == 6:
        md(SRC + '/05-overreaction-costs/interpretation-memo.md')
        p = SRC + '/05-overreaction-costs/synthetic-assumptions.xlsx'
        add('\n### 6.6 Workbook: synthetic assumptions and results\n')
        for sh in openpyxl.load_workbook(p).sheetnames:
            add(f'#### Sheet: {sh}\n'); sheet_md(p, sh)
    elif n == 7:
        add(annex_text())
        p = SRC + '/06-rights-annex/action-safeguard-review-matrix.xlsx'
        add('\n### 7.7-7.9 Review matrix workbook\n')
        for sh in openpyxl.load_workbook(p).sheetnames:
            add(f'#### Sheet: {sh}\n'); sheet_md(p, sh)
add('\n---\n')
add('## 8. Conclusions and limitations')
for kind, val in B.CONCLUSIONS:
    if kind == 'li':
        for x in val: add('- ' + x.replace('<b>', '**').replace('</b>', '**'))
        add('')
    elif kind == 'h1':
        add('### ' + val + '\n')
    else:
        add(val + '\n')
add('## References')
for r in B.REFS: add('- ' + r)
add('')
add('The views expressed are those of the author.')
add('')
add('## Appendix A. Feedback simulation code (simulation.py)')
add('```python'); add(open(SRC + '/04-feedback-simulation/simulation.py').read()); add('```')
add('## Appendix B. Defensive response model code (defensive_response_model.py)')
add('```python'); add(open(SRC + '/05-overreaction-costs/defensive_response_model.py').read()); add('```')
add('## Appendix C. Supplementary files')
for folder, files in B.SUPP:
    for fn in files: add(f'- {folder}/{fn}')
open(OUT, 'w', encoding='utf-8').write('\n'.join(parts))
print(OUT, os.path.getsize(OUT))
