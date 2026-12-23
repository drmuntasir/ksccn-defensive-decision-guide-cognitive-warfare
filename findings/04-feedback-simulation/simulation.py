#!/usr/bin/env python3
"""Illustrative feedback model; synthetic parameters, NOT an efficacy estimate.

Run from any working directory:
    python3 <path-to-this-file>/simulation.py --self-test
    python3 <path-to-this-file>/simulation.py
Optional: --out <output-directory> (defaults to this script's directory).
Requires Python 3.10+, numpy, matplotlib, pandas, openpyxl.
No downloads, randomness, calibration, or input data. Regenerates one workbook
and three PNG figures, not the interpretive memo. Workbook is an output snapshot;
change parameters here and rerun, rather than editing workbook result cells.

x[t+1] = (1-d)*x[t] + (1-x[t])*(1-s[t])*(a*e[t] + b*x[t])
Time steps and the dimensionless state x have no empirical calibration.
"""
from pathlib import Path
import argparse
import unittest
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

T = 300
STOP = 20
A = 0.35
B = 0.24
D = 0.12
S = 0.65
AMPLITUDE = 0.60
THRESHOLD = 0.05
COLORS = ['#405b8c', '#b85827', '#007f77', '#8758a5']
LABELS = ['One-off shock', 'Repeated overload', 'Repeated + verification',
          'Repeated, matched total input']


def simulate(exposure, feedback=B, decay=D, safeguard=0.0, gain=A, x0=0.0):
    """Return x[0..T]. Inputs e and s apply to transitions t -> t+1.

    No clipping is used. gain*max(e)+feedback <= 1 is a conservative
    sufficient bound for the update to preserve [0,1].
    """
    e = np.asarray(exposure, dtype=float)
    if e.ndim != 1 or not len(e) or not np.isfinite(e).all() or (e < 0).any():
        raise ValueError('exposure must be a finite, nonnegative 1D sequence')
    s = np.broadcast_to(np.asarray(safeguard, dtype=float), e.shape)
    vals = [feedback, decay, gain, x0]
    if not np.isfinite(vals).all() or not (0 <= decay <= 1 and 0 <= x0 <= 1):
        raise ValueError('invalid decay or initial state')
    if feedback < 0 or gain < 0 or gain * e.max() + feedback > 1 + 1e-12:
        raise ValueError('require nonnegative gain/feedback and gain*max(e)+feedback <= 1')
    if not np.isfinite(s).all() or (s < 0).any() or (s > 1).any():
        raise ValueError('safeguard must lie in [0,1]')
    x = np.empty(len(e) + 1)
    x[0] = x0
    for t in range(len(e)):
        x[t+1] = (1-decay)*x[t] + (1-x[t])*(1-s[t])*(gain*e[t] + feedback*x[t])
    if not ((x >= -1e-12) & (x <= 1+1e-12)).all():
        raise AssertionError('state escaped [0,1]')
    return x


def schedules(horizon=T, amplitude=AMPLITUDE):
    if horizon < STOP:
        raise ValueError('horizon must include all exposure steps')
    shock = np.zeros(horizon)
    shock[0] = amplitude
    repeated = np.zeros(horizon)
    repeated[:STOP] = amplitude
    return [shock, repeated, repeated.copy(), repeated/STOP]


def equilibrium(feedback, decay, safeguard):
    """Seeded post-input attractor for tested decay>0; x=0 remains absorbing."""
    effective = feedback*(1-safeguard)
    return max(0.0, 1-decay/effective) if effective > 0 else 0.0


def metrics(name, x, e, feedback, decay, safeguard, setting='baseline'):
    above = np.flatnonzero(x[STOP:] >= THRESHOLD)
    # First post-input time remaining strictly below threshold through T.
    # This is finite-horizon, not proof of permanent recovery if parameters change.
    recovery = STOP if not len(above) else STOP + int(above[-1]) + 1
    if recovery > len(e):
        recovery = np.nan
    return dict(setting=setting, scenario=name, feedback=feedback, decay=decay,
                safeguard=safeguard, input_sum=float(e.sum()), peak=float(x.max()),
                x20=float(x[20]), x60=float(x[60]), x300=float(x[300]),
                burden_sum_x1_to_x300=float(x[1:].sum()),
                below_0_05_through_horizon_at=recovery,
                seeded_post_input_equilibrium=equilibrium(feedback, decay, safeguard))


def assumptions():
    rows = [
        ('State', 'x[t]', '0..1', 'Abstract disruption index, NOT probability, belief, neural change or a measured construct.'),
        ('Time', 'T=300; stop=20', 'arbitrary steps', 'Exposure at t=0..19; no mapping to hours, years or long-range memory.'),
        ('Initial state', 'x[0]=0', 'dimensionless', 'No pre-existing disruption; zero is absorbing with no exposure.'),
        ('Input gain', 'a=0.35', 'per input unit', 'Identical response law for all scenarios; no intrinsic PSYOP/CW distinction.'),
        ('Feedback', 'b=0.24', 'per step', 'Scalar closure for assumed reinforcement, not a simulated social network.'),
        ('Recovery/decay', 'd=0.12', 'fraction per step', 'Constant proportional recovery; no irreversible damage or separate memory state.'),
        ('Verification', 's=0.65', 'fraction 0..1', 'Assumed equal attenuation of input and feedback; no time, cost, delay or adverse effect.'),
        ('Safeguard duration', 'all 300 transitions', 'steps', 'Maintained after input ends, except explicit withdrawal counterexample.'),
        ('Shock input', 'e[0]=0.60; otherwise 0', 'synthetic input', 'One-off persuasion-labelled perturbation; not a persuasion efficacy model.'),
        ('Repeated input', 'e[0:20]=0.60', 'synthetic input', 'Total input 12 vs shock 0.6: unequal-dose comparison, not causal mechanism evidence.'),
        ('Matched-dose repeated', 'e[0:20]=0.03', 'synthetic input', 'Total input 0.6, same as shock. Still same feedback law.'),
        ('Saturation', '(1-x)', 'dimensionless', 'Capacity cap by construction. No clipping; gain*max(e)+b <= 1.'),
        ('Feedback sweep', '0..0.36, step 0.03', 'per step', '13 synthetic values; not confidence intervals or plausible-range estimates.'),
        ('Decay sweep', '0.04..0.24, step 0.02', 'fraction per step', '11 synthetic values.'),
        ('Safeguard sweep', '0..1, step 0.05', 'fraction', '21 synthetic values; full Cartesian grid: 3,003 repeated-input runs.'),
        ('Exposure sweep', '0..1, step 0.05', 'synthetic amplitude', '21 amplitudes at b=0.24, d=0.12; s=0 or 0.65 (42 runs).'),
        ('Reporting cutoff', 'x < 0.05', 'synthetic state', 'Arbitrary descriptive cutoff, NOT a clinical, safety or incident-escalation threshold.'),
        ('Exclusions', 'not operationalized', 'not applicable', 'Fractal dimension, neural reprogramming, NBIC, attacker intent, attribution, radicalization and societal collapse.'),
        ('Source of all numbers', 'synthetic author choices', 'not estimated', 'Paper pp. 3–6 supplies qualitative motivation only. Guide supplies defensive framing only.'),
        ('Computational structure', 'deterministic and homogeneous', 'not applicable', 'No agents, network topology, uncertainty distribution, heterogeneity, or statistical inference.'),
    ]
    return pd.DataFrame(rows, columns=['item', 'value_or_range', 'units', 'assumption_or_limit'])


def decorate(ax):
    ax.set(xlabel='Arbitrary time step', ylabel='Synthetic disruption x', ylim=(-0.015, 1.015))
    ax.axvspan(0, STOP, color='#e5e8e9', alpha=.45, zorder=0)
    ax.axvline(STOP, color='#777777', lw=.7, ls=':')
    ax.grid(alpha=.18)


def generate(out):
    out.mkdir(parents=True, exist_ok=True)
    es = schedules()
    ss = [0.0, 0.0, S, 0.0]
    xs = [simulate(e, safeguard=s) for e, s in zip(es, ss)]
    baseline = pd.DataFrame([metrics(n, x, e, B, D, s)
                            for n, x, e, s in zip(LABELS, xs, es, ss)])
    trajectories = pd.DataFrame({'t': np.arange(T+1), **dict(zip(LABELS, xs))})
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10,
                         'axes.spines.top': False, 'axes.spines.right': False})
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.7), constrained_layout=True)
    for ax in axes:
        for name, x, c in zip(LABELS, xs, COLORS):
            ax.plot(x, label=name, color=c, lw=2)
        decorate(ax)
    axes[0].set(xlim=(0, 65), title='Transient differences (same feedback law)')
    axes[1].set(xlim=(0, T), title='Unsafeguarded paths converge to the same state')
    axes[1].axhline(.5, color='#666666', lw=.8, ls='--')
    axes[0].legend(fontsize=8, loc='upper right')
    fig.suptitle('Illustrative scenarios — synthetic, not calibrated\nb=0.24; d=0.12; a=0.35; sustained verification s=0.65', fontsize=12)
    fig.savefig(out/'scenario-trajectories.png', dpi=180)
    plt.close(fig)

    grid = []
    for b in np.round(np.arange(0, .36001, .03), 8):
        for d in np.round(np.arange(.04, .24001, .02), 8):
            for s in np.round(np.arange(0, 1.0001, .05), 8):
                x = simulate(es[1], feedback=b, decay=d, safeguard=s)
                grid.append(dict(feedback=b, decay=d, safeguard=s, x300=x[-1],
                                 burden_sum_x1_to_x300=x[1:].sum(),
                                 seeded_post_input_equilibrium=equilibrium(b, d, s)))
    grid = pd.DataFrame(grid)
    exposure_rows = []
    for amp in np.round(np.arange(0, 1.0001, .05), 8):
        for s in [0.0, S]:
            e = schedules(amplitude=amp)[1]
            x = simulate(e, safeguard=s)
            exposure_rows.append(dict(amplitude=amp, safeguard=s, peak=x.max(),
                                      x300=x[-1], burden_sum_x1_to_x300=x[1:].sum()))
    exposure = pd.DataFrame(exposure_rows)
    fig, axes = plt.subplots(2, 2, figsize=(11, 8.8), constrained_layout=True)
    for ax, s in zip(axes.flat, [0.0, .65, 1.0]):
        pivot = grid[np.isclose(grid.safeguard, s)].pivot(index='decay', columns='feedback', values='x300')
        im = ax.pcolormesh(pivot.columns, pivot.index, pivot.values, shading='nearest',
                           cmap='viridis', vmin=0, vmax=1)
        bline = np.linspace(0, .36, 100)
        ax.plot(bline, bline*(1-s), color='white', ls='--', lw=1.4)
        ax.set(xlabel='Feedback b', ylabel='Recovery d', xlim=(0, .36), ylim=(.04, .24),
               title=f'Residual x at t=300; verification s={s:g}')
        fig.colorbar(im, ax=ax, label='Synthetic x[300]', shrink=.85)
    ax = axes[1, 1]
    for s, c in [(0.0, COLORS[1]), (S, COLORS[2])]:
        z = exposure[np.isclose(exposure.safeguard, s)]
        ax.plot(z.amplitude, z.x300, marker='o', ms=3, color=c, label=f's={s:g}')
    ax.set(xlabel='Repeated input amplitude', ylabel='Synthetic x[300]', ylim=(-.02, 1),
           title='Exposure sensitivity; b=0.24, d=0.12')
    ax.legend()
    ax.grid(alpha=.18)
    fig.suptitle('Synthetic sensitivity sweep — 3,003 grid runs + 42 amplitude runs\nWhite d=b(1−s) line: asymptotic boundary, not an empirical threshold', fontsize=12)
    fig.savefig(out/'sensitivity.png', dpi=180)
    plt.close(fig)

    cases = [('No feedback: b=0', 0.0, D, False),
             ('Recovery dominates: b=0.06', .06, D, False),
             ('Critical case: b=d=0.12 (slow recovery)', .12, D, False),
             ('Safeguard withdrawn at t=20', B, D, True)]
    counter_rows, counter_traces = [], []
    fig, axes = plt.subplots(2, 2, figsize=(11, 8), constrained_layout=True)
    for ax, (case, b, d, withdraw) in zip(axes.flat, cases):
        for n, e, s, c in zip(LABELS[:3], es[:3], ss[:3], COLORS[:3]):
            s_path = np.full(T, s)
            if withdraw:
                s_path[STOP:] = 0.0
            x = simulate(e, feedback=b, decay=d, safeguard=s_path)
            effective_final_s = 0.0 if withdraw else s
            m = metrics(n, x, e, b, d, effective_final_s, case)
            m['safeguard_during_exposure'] = s
            counter_rows.append(m)
            counter_traces.extend(dict(setting=case, scenario=n, t=t, x=v)
                                  for t, v in enumerate(x))
            ax.plot(x, color=c, label=n, lw=1.8)
        decorate(ax)
        ax.set(title=case, xlim=(0, T))
    axes[0, 0].legend(fontsize=8)
    fig.suptitle('Counterexamples to “repetition necessarily causes lasting disruption”\nSame synthetic response law; shaded region marks the input window', fontsize=12)
    fig.savefig(out/'counterexamples.png', dpi=180)
    plt.close(fig)

    sheets = {'Assumptions': assumptions(), 'Scenario metrics': baseline,
              'Scenario trajectories': trajectories, 'Sensitivity grid': grid,
              'Exposure sensitivity': exposure, 'Counterexample metrics': pd.DataFrame(counter_rows),
              'Counterexample traces': pd.DataFrame(counter_traces)}
    with pd.ExcelWriter(out/'assumptions-and-results.xlsx', engine='openpyxl') as writer:
        for name, frame in sheets.items():
            frame.to_excel(writer, sheet_name=name, index=False)
            ws = writer.sheets[name]
            ws.freeze_panes = 'B2'
            ws.auto_filter.ref = ws.dimensions
            for cell in ws[1]:
                cell.fill = PatternFill('solid', fgColor='163C4A')
                cell.font = Font(name='Arial', color='FFFFFF', bold=True)
                cell.alignment = Alignment(wrap_text=True, vertical='top')
            ws.row_dimensions[1].height = 45
            for row in ws.iter_rows(min_row=2):
                for cell in row:
                    cell.font = Font(name='Arial', size=10)
                    cell.alignment = Alignment(vertical='top', wrap_text=name == 'Assumptions')
                    if isinstance(cell.value, float):
                        cell.number_format = '0.000000'
            for i, col in enumerate(frame.columns, 1):
                ws.column_dimensions[get_column_letter(i)].width = min(35, max(17, len(str(col))+2))
            if name == 'Assumptions':
                for i, w in enumerate([26, 37, 23, 100], 1):
                    ws.column_dimensions[get_column_letter(i)].width = w
                for row in range(2, ws.max_row+1):
                    ws.row_dimensions[row].height = 42
    print('BASELINE METRICS (blank recovery time means horizon-censored)')
    print(baseline.to_string(index=False))
    print('\nCOUNTEREXAMPLE METRICS')
    print(pd.DataFrame(counter_rows).to_string(index=False))
    print(f'\nWrote 3 figures and workbook to {out}; grid runs={len(grid)}; amplitude runs={len(exposure)}')


class ModelTests(unittest.TestCase):
    def test_zero_is_absorbing(self):
        np.testing.assert_array_equal(simulate(np.zeros(300)), np.zeros(301))

    def test_no_feedback_closed_form(self):
        x = simulate(schedules()[0], feedback=0)
        expected = A*AMPLITUDE*(1-D)**np.arange(T)
        np.testing.assert_allclose(x[1:], expected, rtol=1e-12, atol=1e-15)

    def test_full_safeguard_pure_decay(self):
        x = simulate(schedules()[1], safeguard=1, x0=.3)
        np.testing.assert_allclose(x, .3*(1-D)**np.arange(T+1), atol=1e-15)

    def test_seeded_positive_equilibrium(self):
        xstar = equilibrium(B, D, 0)
        x = simulate(np.zeros(T), x0=xstar)
        np.testing.assert_allclose(x, xstar, atol=1e-14)
        self.assertAlmostEqual(simulate(schedules()[0])[-1], xstar, places=12)

    def test_subcritical_and_critical_recover(self):
        e = np.r_[schedules()[1], np.zeros(10000)]
        self.assertLess(simulate(e, feedback=.06)[-1], 1e-20)
        self.assertLess(simulate(e, feedback=D)[-1], .001)

    def test_dose_and_timing(self):
        es = schedules()
        self.assertAlmostEqual(es[0].sum(), es[3].sum())
        self.assertAlmostEqual(es[1].sum(), 20*es[0].sum())
        self.assertEqual(np.flatnonzero(es[1])[-1], STOP-1)
        self.assertAlmostEqual(simulate(es[0])[1], A*AMPLITUDE)

    def test_bounds_grid(self):
        for b in [0, .24, .36]:
            for d in [0, .04, .12, .24, 1]:
                for s in [0, .65, 1]:
                    x = simulate(schedules(amplitude=1)[1], feedback=b, decay=d, safeguard=s)
                    self.assertTrue(((x >= 0) & (x <= 1)).all())

    def test_verification_order(self):
        e = schedules()[1]
        self.assertTrue((simulate(e, safeguard=S) <= simulate(e)+1e-14).all())

    def test_invalid_inputs(self):
        for kwargs in [dict(decay=-.1), dict(safeguard=1.1), dict(feedback=1), dict(x0=2)]:
            with self.assertRaises(ValueError):
                simulate(schedules()[1], **kwargs)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--out', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--self-test', action='store_true', help='run embedded tests only')
    args = parser.parse_args()
    if args.self_test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(ModelTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        raise SystemExit(0 if result.wasSuccessful() else 1)
    generate(args.out)
