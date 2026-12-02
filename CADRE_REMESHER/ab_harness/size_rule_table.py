"""Tables from size_rule.py's .npz files (plain python3 + numpy).

python3 size_rule_table.py <work/size_rule> [code ...]
"""
import sys, os, glob
import numpy as np

BINS = [0, 5, 10, 20, 40, 80, 1e9]
LABELS = ['0-5', '5-10', '10-20', '20-40', '40-80', '80+']


def load(folder, codes):
    tools = {}
    for path in sorted(glob.glob(os.path.join(folder, '*.npz'))):
        code = os.path.basename(path)[:-4]
        if codes and code not in codes:
            continue
        z = np.load(path)
        for name in sorted({k.split('|')[0] for k in z.files if '|' in k}):
            tool = 'exoside' if 'exoside' in name else name[len(code) + 1:].split('_')[0]
            d = {k: z[name + '|' + k] for k in ('Lu', 'Lv', 'Tu', 'Tv', 'ramp', 'faces')}
            tools.setdefault(tool, {})[code] = d
    return tools


def pooled(shapes):
    L = np.concatenate([np.concatenate([d['Lu'], d['Lv']]) for d in shapes.values()])
    own = np.concatenate([np.concatenate([d['Tu'], d['Tv']]) for d in shapes.values()])
    cross = np.concatenate([np.concatenate([d['Tv'], d['Tu']]) for d in shapes.values()])
    ramp = np.concatenate([d['ramp'] for d in shapes.values()])
    return L, own, cross, ramp


def p(a, q):
    return float(np.percentile(a, q)) if len(a) else float('nan')


def report(tool, shapes):
    L, own, cross, ramp = pooled(shapes)
    print(f"\n=== {tool}: {len(shapes)} shapes, {len(L) // 2} quads ===")
    print("faces delivered for 5,000 typed: " + ", ".join(f"{c.split('_')[1]} {int(d['faces'])}" for c, d in shapes.items()))
    print("\nquad length (in even-quad edges) against bend ALONG that length (degrees per even-quad edge)")
    print(f"{'bend':>8s}{'share%':>8s}{'p10':>7s}{'median':>8s}{'p90':>7s}")
    for i, lab in enumerate(LABELS):
        m = (own >= BINS[i]) & (own < BINS[i + 1])
        print(f"{lab:>8s}{100 * m.mean():8.1f}{p(L[m], 10):7.2f}{p(L[m], 50):8.2f}{p(L[m], 90):7.2f}")
    print("\nmedian quad length: rows = bend along the length, columns = bend the other way")
    print(f"{'':>8s}" + "".join(f"{lab:>8s}" for lab in LABELS))
    for i, lab in enumerate(LABELS):
        row = f"{lab:>8s}"
        for j in range(len(LABELS)):
            m = (own >= BINS[i]) & (own < BINS[i + 1]) & (cross >= BINS[j]) & (cross < BINS[j + 1])
            row += f"{p(L[m], 50):8.2f}" if m.sum() >= 30 else f"{'.':>8s}"
        print(row)
    turn = own * L
    print(f"\ndegrees turned across one quad edge: median {p(turn, 50):.1f}, p90 {p(turn, 90):.1f}, p99 {p(turn, 99):.1f}")
    print(f"size range: p5 {p(L, 5):.2f}, p50 {p(L, 50):.2f}, p95 {p(L, 95):.2f} (p95/p5 = {p(L, 95) / p(L, 5):.1f})")
    print(f"ramp (next quad along the strip, longer/shorter): median {p(ramp, 50):.2f}, p90 {p(ramp, 90):.2f}, p99 {p(ramp, 99):.2f}, max {ramp.max():.2f}")
    print("\nper shape: median length where flat (bend under 5 both ways) / where bend along is 40+ / ramp p90 / ramp p99")
    for c, d in shapes.items():
        l = np.concatenate([d['Lu'], d['Lv']]); o = np.concatenate([d['Tu'], d['Tv']]); x = np.concatenate([d['Tv'], d['Tu']])
        flat = (o < 5) & (x < 5); tight = o >= 40
        print(f"  {c:18s} flat {p(l[flat], 50):5.2f} ({100 * flat.mean():4.1f}%)  tight {p(l[tight], 50):5.2f} ({100 * tight.mean():4.1f}%)"
              f"  ramp {p(d['ramp'], 90):.2f} / {p(d['ramp'], 99):.2f}")


if __name__ == '__main__':
    tools = load(sys.argv[1], set(sys.argv[2:]))
    for tool in sorted(tools):
        report(tool, tools[tool])
