#!/usr/bin/env python3
"""Synthetic defensive-response trade-offs; NOT APPROVED FOR OPERATIONAL USE.

Requires Python 3, numpy, matplotlib, openpyxl. No external data or network access.
From this directory:
    python3 defensive_response_model.py --init   # create workbook if absent, plot
    python3 defensive_response_model.py          # read edited workbook, replot
    python3 defensive_response_model.py --test   # analytic/edge/input checks only
Optional: --workbook PATH --outdir PATH (paths resolve from current directory).
The default workbook and figures live beside this script. --init refuses to
replace an existing workbook. Figure reruns overwrite the three named PNGs;
the workbook, memo and assumptions are never silently overwritten on rerun.

Interpretation
--------------
Exact two-state enumeration, not an empirical simulation or a threat estimator.
p is an invented mixture weight for consequential service disruption remaining
without response, NOT probability of hostile origin. The alternative state may
still include a misleading claim, error or grievance. All numerical inputs,
including efficacy and value weights, are illustrative assumptions. No observed
outcomes or fitted parameters are used. Lower loss is only a model comparison.

For action a, horizon T, verification delay d, rollout multiplier m_a:
    f_a = min(d*m_a/T, 1)
    delay_loss = p*H*q_a*f_a
    residual_loss = p*H*(1-e_a)*(1-f_a)
    burden = F*b_a*(1-R*r_a)*((1-p)+p*g_a)
    total = effort_a + delay_loss + residual_loss + burden
H is the no-response harm over T under a uniform accrual assumption. q is the
fraction of harm still accruing during rollout; e is post-rollout prevention.
F is the false-escalation burden scale; b scales it for each action. R is the
recoverable fraction of burden and r the fraction of that recoverable portion
actually removed at review. g is the fraction of burden still incurred when
consequential disruption is present. Costs and benefits use invented common
loss points (utility = -loss), not money or measured welfare. Rights constraints
are outside the minimisation: no score licenses an otherwise prohibited act.
See interpretation-memo.md for source mapping, omitted mechanisms and approvals.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import unittest

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from openpyxl import Workbook, load_workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent
GLOBALS = [
    # key, baseline, units, sweep low/high, interpretation
    ('p', 0.10, 'synthetic fraction', 0., 1., 'Invented incident base rate: consequential service disruption, NOT hostile intent.'),
    ('H', 100., 'loss points / horizon', 0., 1000., 'Potential harm if no response during the whole horizon; uniform accrual.'),
    ('F', 20., 'loss points', 0., 200., 'Burden of unnecessary escalation before recovery; scaled by action b.'),
    ('d', 6., 'hours', 0., 48., 'Verification delay; each action has a rollout multiplier m.'),
    ('R', 0.60, 'recoverable fraction', 0., 1., 'Share of response burden potentially recoverable; not reversal of incident harm.'),
    ('T', 24., 'hours', None, None, 'Fixed assessment horizon; delays beyond T saturate, not extra horizon harm.'),
]
ACTION_KEYS = ('name', 'effort', 'e', 'q', 'm', 'b', 'r', 'g')
ACTIONS = [
    ('Correction', 1., .30, 1., 0., .10, .95, .20),
    ('Verification/protection', 3., .70, .60, 1., .35, .85, .20),
    ('Bounded escalation', 7., .90, .40, .25, 1., .25, .20),
]
SCENARIOS = [
    ('Baseline illustration', {}),
    ('Higher disruption / harm', {'p': .30, 'H': 500.}),
    ('Higher false-escalation burden', {'F': 120.}),
    ('Higher harm + long verification', {'p': .30, 'H': 500., 'd': 36.}),
]
COLORS = ['#2166ac', '#258574', '#bb552f']
SOURCE = 'Source: synthetic author-set illustration, 23 December 2026; not measured, calibrated or evidence-derived.'


def validate(g, actions):
    """Reject nonfinite, impossible or unsupported inputs rather than clip them."""
    for key in ('p', 'H', 'F', 'd', 'R', 'T'):
        if not np.isfinite(g[key]):
            raise ValueError(f'{key}: finite numeric value required')
    if not (0 <= g['p'] <= 1 and 0 <= g['R'] <= 1):
        raise ValueError('p and R must be in [0,1]')
    if min(g['H'], g['F'], g['d']) < 0 or g['T'] <= 0:
        raise ValueError('H, F, d must be nonnegative and T positive')
    if len(actions) != 3 or len({a['name'] for a in actions}) != 3:
        raise ValueError('Exactly three uniquely named response options required')
    for a in actions:
        for k in ACTION_KEYS[1:]:
            if not np.isfinite(a[k]) or a[k] < 0:
                raise ValueError(f'{a["name"]}.{k}: nonnegative finite value required')
        for k in ('e', 'q', 'r', 'g'):
            if a[k] > 1:
                raise ValueError(f'{a["name"]}.{k}: fraction must be <=1')


def loss_parts(g, a):
    """Return four additive assumed expected-loss components, in figure order."""
    f = min(g['d'] * a['m'] / g['T'], 1.)
    return np.array([
        a['effort'],
        g['p'] * g['H'] * a['q'] * f,
        g['p'] * g['H'] * (1. - a['e']) * (1. - f),
        g['F'] * a['b'] * (1. - g['R'] * a['r']) * (1. - g['p'] + g['p'] * a['g']),
    ])


def total(g, a):
    return float(loss_parts(g, a).sum())


def create_workbook(path):
    """Create editable input tables plus formula-based component calculations."""
    if path.exists():
        raise FileExistsError(f'Refusing to replace {path}; omit --init to reuse it')
    wb = Workbook()
    notes = wb.active
    notes.title = 'Read me'
    for row in [
        ('SYNTHETIC DISCUSSION MODEL — NOT OPERATIONAL POLICY',),
        ('Purpose', 'Compare assumed losses; no real threat probabilities, measured effects, or recommended thresholds.'),
        ('Edit', 'Blue numeric cells in Global inputs, Actions and Scenarios. Blank scenario overrides inherit Global inputs.'),
        ('Recompute', 'Excel/LibreOffice recalculates Results. Rerun the Python script to refresh PNGs; it reads inputs, not formula caches.'),
        ('Units', 'Invented common loss points; utility = negative loss. No empirical conversion to money, rights or welfare.'),
        ('Base rate', 'p describes a fictional service-disruption state, not hostile intent, individual suspicion or an attack posterior.'),
        ('Constraints', 'Exclude unlawful/intrusive options before comparison. Rights are not purchasable offsets in this workbook.'),
        ('Action scope', 'Escalation = bounded internal incident coordination / temporary service safeguard under existing powers. No public attribution or speech restriction.'),
        ('Joint use', 'Options are standalone packages for comparison, not exclusive guide branches. Combined/adaptive responses are not modelled.'),
        ('Ranges', 'Sweep endpoints are arbitrary stress-test ranges, not uncertainty intervals. All other inputs held fixed in 1D plots.'),
        ('Timing', 'Uniform no-response harm over T. Rollout f=min(d*m/T,1); interim residual fraction q, then residual fraction 1-e.'),
        ('Burden', 'F*b*(1-R*r) in absent state, g times that burden in present state. Effort is paid in either state.'),
        ('Not modelled', 'Verification accuracy, evidence updates, attribution, feedback, combinations, heterogeneous harms, resource constraints and long-run consequences.'),
        ('Approvals', 'Legal/privacy, human-rights/ethics, communications, incident-response/operations/cyber and local release authority; research ethics before participant work.'),
        ('Source boundary', 'The three supplied local documents constrain scope and governance only; none supplies numeric model parameters.'),
        ('Guide locators', 'defensive-decision-guide-redrafted.md: Steps 1, 3A–C, 4 and section 6.'),
        ('Review locators', 'role-specific-review-packet.md: I2, G01–G05; these reference an older guide, not newly approved wording.'),
        ('Brief locators', 'collaborative-project-brief.md: workstream B and Boundaries.'),
    ]:
        notes.append(row)
    gs = wb.create_sheet('Global inputs')
    gs.append(['key', 'value', 'units', 'sweep low', 'sweep high', 'meaning', 'evidence status'])
    for k, v, unit, lo, hi, text in GLOBALS:
        gs.append([k, v, unit, lo, hi, text, SOURCE])
    ac = wb.create_sheet('Actions')
    ac.append(list(ACTION_KEYS) + ['mapping / evidence status'])
    mappings = [
        'Step 3A: established-channel factual correction; arbitrary efficacy/cost, no proven effect here.',
        'Step 3B/C: authenticated channel, protected verification time, continuity safeguard; arbitrary efficacy/cost.',
        'Step 1/3B: existing authorised internal coordination only; not public accusation, censorship or new emergency power.',
    ]
    for a, mapping in zip(ACTIONS, mappings):
        ac.append(list(a) + [mapping + ' ' + SOURCE])
    for col, text in enumerate([
        'Display name; keep three unique names.', 'Fixed effort loss in either state.',
        'Fraction of incident harm prevented after rollout.', 'Residual fraction of harm during rollout.',
        'Rollout delay relative to d; zero means immediate.', 'Burden multiplier relative to false-escalation scale F.',
        'Successful removal fraction of the recoverable burden at review.', 'Burden retained in incident-present state relative to absent state.',
    ], 1):
        ac.cell(1, col).comment = Comment(text, 'Academia Co-scientist')
    sc = wb.create_sheet('Scenarios')
    keys = ['p', 'H', 'F', 'd', 'R', 'T']
    sc.append(['scenario'] + keys + ['evidence status'])
    for name, overrides in SCENARIOS:
        sc.append([name] + [overrides.get(k) for k in keys] + [SOURCE + ' Blank = inherit baseline.'])
    rs = wb.create_sheet('Results')
    rs.append(['scenario', 'action', 'p', 'H', 'F', 'd', 'R', 'T', 'rollout fraction', 'effort', 'delay harm', 'post-rollout harm', 'response burden', 'total assumed loss'])
    gr = {row[0]: n for n, row in enumerate(GLOBALS, 2)}
    for sr in range(2, 6):
        for ar in range(2, 5):
            rr = rs.max_row + 1
            rs.append([f'=Scenarios!A{sr}', f'=Actions!A{ar}'])
            for c, k in enumerate(keys, 3):
                scol = get_column_letter(c - 1)
                rs.cell(rr, c, f'=IF(Scenarios!{scol}{sr}="",\'Global inputs\'!B{gr[k]},Scenarios!{scol}{sr})')
            for c, formula in {
                9: f'=MIN(F{rr}*Actions!E{ar}/H{rr},1)',
                10: f'=Actions!B{ar}',
                11: f'=C{rr}*D{rr}*Actions!D{ar}*I{rr}',
                12: f'=C{rr}*D{rr}*(1-Actions!C{ar})*(1-I{rr})',
                13: f'=E{rr}*Actions!F{ar}*(1-G{rr}*Actions!G{ar})*(1-C{rr}+C{rr}*Actions!H{ar})',
                14: f'=SUM(J{rr}:M{rr})',
            }.items():
                rs.cell(rr, c, formula)
    for ws in wb:
        ws.freeze_panes = 'B2'
        ws.auto_filter.ref = ws.dimensions
        ws.row_dimensions[1].height = 32
        for cell in ws[1]:
            cell.font = Font(name='Arial', bold=True, color='FFFFFF')
            cell.fill = PatternFill('solid', fgColor='214759')
            cell.alignment = Alignment(wrap_text=True, vertical='top')
        for row in ws.iter_rows(min_row=2):
            for c in row:
                is_input = ws.title != 'Results' and isinstance(c.value, (int, float))
                c.font = Font(name='Arial', size=10, color='0000FF' if is_input else ('008000' if c.data_type == 'f' and ws.title == 'Results' and c.column <= 10 else '000000'))
                c.alignment = Alignment(wrap_text=True, vertical='top')
                if is_input:
                    c.fill = PatternFill('solid', fgColor='FFF2CC')
                    c.comment = Comment(SOURCE, 'Academia Co-scientist')
                if isinstance(c.value, (int, float)) or c.data_type == 'f' and c.column >= 3:
                    c.number_format = '0.000;[Red](0.000);0.000'
            ws.row_dimensions[row[0].row].height = 58 if ws.title != 'Results' else 30
        for col in range(1, ws.max_column + 1):
            ws.column_dimensions[get_column_letter(col)].width = 19
    notes.column_dimensions['A'].width = 31
    notes.column_dimensions['B'].width = 100
    for row in range(2, notes.max_row + 1):
        notes.row_dimensions[row].height = 48
    gs.column_dimensions['F'].width = 65
    gs.column_dimensions['G'].width = 65
    ac.column_dimensions['A'].width = 28
    ac.column_dimensions['I'].width = 95
    sc.column_dimensions['A'].width = 42
    sc.column_dimensions['H'].width = 65
    rs.column_dimensions['A'].width = 42
    rs.column_dimensions['B'].width = 29
    wb.save(path)


def read_inputs(path):
    """Read only editable numeric inputs. No formula execution or cached results."""
    wb = load_workbook(path, data_only=False)
    def num(v):
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not np.isfinite(v):
            raise ValueError(f'Inputs must be finite numeric constants, got {v!r}')
        return float(v)
    g, ranges = {}, {}
    for row in wb['Global inputs'].iter_rows(min_row=2, values_only=True):
        k, v, _, lo, hi, *_ = row
        g[k] = num(v)
        if lo is not None or hi is not None:
            lo, hi = num(lo), num(hi)
            if lo >= hi:
                raise ValueError(f'{k}: sweep low must be below high')
            ranges[k] = (lo, hi)
    if set(ranges) != {'p', 'H', 'F', 'd', 'R'}:
        raise ValueError('Provide sweep ranges for exactly p, H, F, d, R; T remains fixed')
    actions = []
    for row in wb['Actions'].iter_rows(min_row=2, values_only=True):
        actions.append(dict(zip(ACTION_KEYS, [str(row[0])] + [num(v) for v in row[1:8]])))
    validate(g, actions)
    for k, bounds in ranges.items():
        for value in bounds:
            validate(dict(g, **{k: value}), actions)
    scenarios = []
    for row in wb['Scenarios'].iter_rows(min_row=2, values_only=True):
        sg = g.copy()
        for k, v in zip(('p', 'H', 'F', 'd', 'R', 'T'), row[1:7]):
            if v is not None:
                sg[k] = num(v)
        validate(sg, actions)
        scenarios.append((str(row[0]), sg))
    if not scenarios:
        raise ValueError('At least one named synthetic scenario required')
    return g, ranges, actions, scenarios


def savefig(fig, path):
    fig.savefig(path, dpi=180, bbox_inches='tight', facecolor='white')
    plt.close(fig)


def make_figures(g, ranges, actions, scenarios, out):
    plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False})
    fig, axes = plt.subplots(2, 3, figsize=(14, 8.2))
    labels = {'p': 'Synthetic incident base rate p (not hostile intent)',
              'H': 'Potential incident harm H (loss points)',
              'F': 'False-escalation burden scale F (loss points)',
              'd': 'Verification delay d (hours)',
              'R': 'Recoverable share of response burden R'}
    for ax, k in zip(axes.flat, labels):
        x = np.linspace(*ranges[k], 201)
        for a, color in zip(actions, COLORS):
            ax.plot(x, [total(dict(g, **{k: v}), a) for v in x], color=color, label=a['name'], lw=2)
        ax.axvline(g[k], color='#777777', ls=':', lw=1)
        ax.set(xlabel=labels[k], ylabel='Assumed expected loss (points)')
        ax.grid(alpha=.15)
    axes.flat[5].axis('off')
    handles, labs = axes.flat[0].get_legend_handles_labels()
    axes.flat[5].legend(handles, labs, loc='upper left', frameon=False)
    axes.flat[5].text(0, .62, 'One input varied at a time; others fixed.\nDotted lines: baseline illustration.\n\nRanges are invented stress tests, not CIs.\nLower loss is conditional on assumed utilities.\nNo curve crossing is an operational threshold.\nNo parameter is a measured outcome.', va='top', linespacing=1.6)
    fig.suptitle('Synthetic response trade-offs — NOT APPROVED FOR OPERATIONAL USE', fontsize=15)
    fig.tight_layout(rect=(0, 0, 1, .95))
    savefig(fig, out / '01-one-way-sensitivity.png')

    fig, axes = plt.subplots(1, 2, figsize=(13, 5.6), constrained_layout=True)
    delay = np.linspace(*ranges['d'], 151)
    recover = np.linspace(*ranges['R'], 151)
    panels = [(1, 0), (2, 1)]
    vals = []
    for left, right in panels:
        vals.append(np.array([[total(dict(g, d=d, R=r), actions[left]) - total(dict(g, d=d, R=r), actions[right]) for d in delay] for r in recover]))
    vmax = max(float(np.abs(z).max()) for z in vals)
    vmax = max(vmax, 1e-12)
    for ax, z, (left, right) in zip(axes, vals, panels):
        im = ax.pcolormesh(delay, recover, z, shading='auto', cmap='RdBu_r', vmin=-vmax, vmax=vmax)
        ax.plot(g['d'], g['R'], 'ko', ms=5)
        ax.set(xlabel='Verification delay d (hours)', ylabel='Recoverable burden share R', title=f'{actions[left]["name"]}\nminus {actions[right]["name"]}')
    fig.colorbar(im, ax=axes, label='Assumed loss difference: negative favours first option')
    fig.suptitle('Synthetic delay × reversibility comparison\nOther baseline inputs fixed; dot = baseline. No deployment boundaries.', fontsize=14)
    savefig(fig, out / '02-delay-reversibility.png')

    fig, axes = plt.subplots(len(scenarios), 1, figsize=(12, 2.55 * len(scenarios) + 1), squeeze=False)
    parts_labels = ['Fixed response effort', 'Harm during rollout', 'Harm after rollout', 'Response burden after recovery']
    part_colors = ['#8696a3', '#e9ab48', '#b95855', '#61589a']
    for ax, (name, sg) in zip(axes.flat, scenarios):
        vals = np.array([loss_parts(sg, a) for a in actions])
        left = np.zeros(3)
        for j, label in enumerate(parts_labels):
            ax.barh(range(3), vals[:, j], left=left, color=part_colors[j], label=label)
            left += vals[:, j]
        ax.set_yticks(range(3), [a['name'] for a in actions])
        ax.invert_yaxis()
        ax.set_xlim(0, max(left) * 1.15 if max(left) else 1)
        for i, val in enumerate(left):
            ax.text(val + max(left) * .015, i, f'{val:.2f}', va='center')
        ax.set_title(f'{name}: p={sg["p"]:g}, H={sg["H"]:g}, F={sg["F"]:g}, d={sg["d"]:g}h, R={sg["R"]:g}, T={sg["T"]:g}h', fontsize=11)
        ax.set_xlabel('Assumed expected loss (points); panel x scales differ')
    handles, labs = axes.flat[0].get_legend_handles_labels()
    fig.legend(handles, labs, loc='lower center', ncol=2, frameon=False)
    fig.suptitle('Synthetic scenario decomposition — utilities assumed, outcomes NOT measured', fontsize=14)
    fig.tight_layout(rect=(0, .055, 1, .96))
    savefig(fig, out / '03-scenario-loss-components.png')


class ModelTests(unittest.TestCase):
    """Independent conditional-state algebra and edge/monotonicity checks."""
    def setUp(self):
        self.g = {x[0]: x[1] for x in GLOBALS}
        self.a = [dict(zip(ACTION_KEYS, a)) for a in ACTIONS]

    def test_conditional_enumeration(self):
        for p in (0., .1, 1.):
            for a in self.a:
                g = dict(self.g, p=p)
                f = min(g['d'] * a['m'] / g['T'], 1.)
                harm = g['H'] * (f * a['q'] + (1-f)*(1-a['e']))
                burden = g['F'] * a['b'] * (1-g['R']*a['r'])
                direct = (1-p)*(a['effort']+burden) + p*(a['effort']+harm+a['g']*burden)
                self.assertAlmostEqual(total(g, a), direct)

    def test_hand_calculated_baseline(self):
        np.testing.assert_allclose([total(self.g, a) for a in self.a], [8.7912, 9.9056, 23.8275], atol=1e-10)

    def test_nonnegative_and_saturation(self):
        for a in self.a:
            self.assertTrue(np.all(loss_parts(self.g, a) >= 0))
            if a['m'] > 0:
                self.assertAlmostEqual(total(dict(self.g, d=1000), a), total(dict(self.g, d=10000), a))

    def test_zero_incident_harm_and_burden(self):
        for a in self.a:
            self.assertAlmostEqual(total(dict(self.g, H=0, F=0), a), a['effort'])
            self.assertEqual(loss_parts(dict(self.g, p=0), a)[1:3].sum(), 0)

    def test_recovery_and_harm_monotonicity(self):
        for a in self.a:
            self.assertLessEqual(total(dict(self.g, R=1), a), total(dict(self.g, R=0), a))
            self.assertGreaterEqual(total(dict(self.g, H=200), a), total(dict(self.g, H=100), a))
            self.assertGreaterEqual(total(dict(self.g, F=40), a), total(dict(self.g, F=20), a))

    def test_bad_inputs(self):
        for k, v in [('p', -1), ('p', 2), ('R', 2), ('H', -1), ('T', 0), ('d', -1), ('F', float('nan'))]:
            with self.assertRaises(ValueError):
                validate(dict(self.g, **{k: v}), self.a)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--workbook', type=Path, default=ROOT / 'synthetic-assumptions.xlsx')
    parser.add_argument('--outdir', type=Path, default=ROOT)
    parser.add_argument('--init', action='store_true')
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(ModelTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        raise SystemExit(0 if result.wasSuccessful() else 1)
    if args.init:
        create_workbook(args.workbook)
    g, ranges, actions, scenarios = read_inputs(args.workbook)
    args.outdir.mkdir(parents=True, exist_ok=True)
    make_figures(g, ranges, actions, scenarios, args.outdir)
    print('SYNTHETIC ONLY: assumed expected loss; no real threat estimates or policy thresholds.')
    for name, sg in scenarios:
        print(name + ': ' + '; '.join(f'{a["name"]}={total(sg, a):.4f}' for a in actions))


if __name__ == '__main__':
    main()
