"""Визуализация решения: python viz.py задание.csv карта.png"""
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from solve import Solver, BS

inp = sys.argv[1] if len(sys.argv) > 1 else "task/задание.csv"
outp = sys.argv[2] if len(sys.argv) > 2 else "карта.png"

df = pd.read_csv(inp, sep=";")
s = Solver(df)
st = s.prune(s.greedy()[0])

covered = np.zeros(s.n, dtype=bool)
for i, t, hs in st:
    covered[hs] = True
xy = s.xy
col = {1: "tab:blue", 2: "tab:orange"}

# самый плотный район для увеличенного вида
big = max(st, key=lambda z: len(z[2]))
cx, cy = xy[big[0]]

fig, axes = plt.subplots(1, 2, figsize=(16, 8))
for ax, zoom in zip(axes, (False, True)):
    ax.scatter(*xy[covered].T, s=3, c="tab:green", alpha=.5, label="покрыт")
    ax.scatter(*xy[~covered].T, s=6, c="red", label="не покрыт")
    for i, t, hs in st:
        ax.add_patch(Circle(xy[i], BS[t]["radius"], fill=False, ec=col[t], lw=.8, alpha=.8))
        ax.plot(*xy[i], marker="^", ms=7 if zoom else 4, c=col[t], mec="k", mew=.4)
    ax.set_aspect("equal")
    ax.set_xlabel("x, км"); ax.set_ylabel("y, км")
    if zoom:
        ax.set_xlim(cx - 8, cx + 8); ax.set_ylim(cy - 8, cy + 8)
        ax.set_title("Увеличенный фрагмент")
    else:
        n1 = sum(t == 1 for _, t, _ in st); n2 = len(st) - n1
        ax.set_title(f"Весь город: БС-1 (синие) {n1}, БС-2 (оранжевые) {n2}, "
                     f"покрыто {covered.mean():.1%} домов")
        ax.legend(loc="upper left")
plt.tight_layout()
plt.savefig(outp, dpi=130)