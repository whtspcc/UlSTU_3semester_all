"""
Сравнение подходов к размещению БС LoRaWAN и график сравнения.

Подходы:
  1. Жадный алгоритм + чистка (solve.py).
  2. Рекурсивная кластеризация k-means (k = 2) (cluster_solve.py).
  3. k-means с перебором числа кластеров K: для каждого K делаем разбиение,
     кластеры, не влезающие в радиус/ёмкость, дробим рекурсивно, затем берём
     самые выгодные до 95 %. Для каждого K считаем индекс Дэвиса-Боулдина
     (меньше - лучше); лучшее K выбираем по минимальной стоимости.

Запуск:
    python compare.py задание.csv [--metric houses|devices] [--ks 50,100,200,400]
                      [--png сравнение.png] [--csv сравнение.csv]
Файлы solve.py и cluster_solve.py должны лежать рядом.
"""
import argparse
import time
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.cluster.vq import kmeans2
from scipy.spatial.distance import cdist

from cluster_solve import ClusterSolver
from solve import BS


def davies_bouldin(xy, labels):
    """Индекс Дэвиса-Боулдина: среднее по кластерам max (S_i + S_j) / d(c_i, c_j)."""
    ids = np.unique(labels)
    if ids.size < 2:
        return float("nan")
    cent = np.array([xy[labels == k].mean(axis=0) for k in ids])
    scat = np.array([np.hypot(*(xy[labels == k] - cent[j]).T).mean() for j, k in enumerate(ids)])
    d = cdist(cent, cent)
    np.fill_diagonal(d, np.inf)
    return float(np.mean(((scat[:, None] + scat[None, :]) / d).max(axis=1)))


def evaluate(s, st, seconds):
    cost, cov_h, cov_d = s.verify(st)  # заодно проверка всех ограничений
    n1 = sum(1 for _, t, _ in st if t == 1)
    n2 = sum(1 for _, t, _ in st if t == 2)
    return dict(stations_1=n1, stations_2=n2, stations=n1 + n2, cost=cost,
                coverage_houses=cov_h, coverage_devices=cov_d, seconds=seconds)


def timed(f):
    t0 = time.perf_counter()
    res = f()
    return res, time.perf_counter() - t0


def kmeans_for_k(s, k, seed):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        _, lab = kmeans2(s.xy, k, minit="++", seed=seed)
    parts = [np.where(lab == c)[0] for c in np.unique(lab)]
    db = davies_bouldin(s.xy, lab)
    return s.select(s.clusters(parts)), db


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input", nargs="?", default="task/задание.csv")
    ap.add_argument("--metric", choices=["houses", "devices"], default="houses")
    ap.add_argument("--ks", default="", help="значения K через запятую (по умолчанию - от доли n)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--png", default="сравнение.png")
    ap.add_argument("--csv", default="сравнение.csv")
    a = ap.parse_args()

    s = ClusterSolver(pd.read_csv(a.input, sep=";"), a.metric)
    ks = [int(x) for x in a.ks.split(",") if x] or \
        sorted({max(2, int(s.n * f)) for f in (0.005, 0.01, 0.02, 0.05, 0.1, 0.2)})
    ks = [k for k in ks if k < s.n]

    rows = {}
    # 1. жадный + чистка
    def greedy():
        st, _ = s.greedy()
        return s.prune(st)
    st, sec = timed(greedy)
    rows["Жадный + чистка"] = evaluate(s, st, sec)
    # 2. рекурсивная кластеризация
    st, sec = timed(s.solve)
    rows["Рекурсивный k-means"] = evaluate(s, st, sec)
    # 3. k-means с перебором K
    sweep = []
    for k in ks:
        (st, db), sec = timed(lambda: kmeans_for_k(s, k, a.seed))
        r = evaluate(s, st, sec)
        r.update(K=k, db=db)
        sweep.append(r)
        print(f"K={k:>5}: станций {r['stations']:>5}, стоимость {r['cost']:>12,}, DB={db:.3f}".replace(",", " "))
    best = min(sweep, key=lambda r: r["cost"])
    best_db = min(sweep, key=lambda r: r["db"])
    rows[f"k-means, K={best['K']} (лучшая стоимость)"] = {k: v for k, v in best.items() if k not in ("K", "db")}

    table = pd.DataFrame(rows).T.astype({"stations_1": int, "stations_2": int, "stations": int, "cost": int})
    table.to_csv(a.csv, sep=";", encoding="utf-8-sig")
    show = table.copy()
    show["cost"] = show["cost"].map(lambda v: f"{int(v):,}".replace(",", " "))
    for c in ("coverage_houses", "coverage_devices"):
        show[c] = show[c].map(lambda v: f"{v:.2%}")
    show["seconds"] = show["seconds"].map(lambda v: f"{v:.1f}")
    print("\n" + show.to_string())
    print(f"\nЛучшее K по стоимости: {best['K']}, по индексу Дэвиса-Боулдина: {best_db['K']}")

    # ---------- график ----------
    names = list(rows)
    short = ["Жадный\n+ чистка", "Рекурс.\nk-means", f"k-means\nK={best['K']}"]
    colors = ["#2a9d8f", "#e9c46a", "#e76f51"]
    fig, ax = plt.subplots(2, 2, figsize=(13, 9))

    a0 = ax[0, 0]
    costs = [rows[n]["cost"] / 1e6 for n in names]
    bars = a0.bar(short, costs, color=colors)
    a0.bar_label(bars, fmt="%.2f", padding=3)
    a0.set_title("Суммарная стоимость, млн руб. (меньше - лучше)")
    a0.set_ylim(0, max(costs) * 1.15)

    a1 = ax[0, 1]
    n1 = [rows[n]["stations_1"] for n in names]
    n2 = [rows[n]["stations_2"] for n in names]
    a1.bar(short, n1, color="#457b9d", label=f"БС-1 (радиус {BS[1]['radius']:g} км)")
    a1.bar(short, n2, bottom=n1, color="#f4a261", label=f"БС-2 (радиус {BS[2]['radius']:g} км)")
    for i, (u, v) in enumerate(zip(n1, n2)):
        a1.text(i, u + v, str(u + v), ha="center", va="bottom")
    a1.set_title("Число станций")
    a1.legend()

    a2 = ax[1, 0]
    cov = [rows[n]["coverage_houses"] * 100 for n in names]
    bars = a2.bar(short, cov, color=colors)
    a2.bar_label(bars, fmt="%.2f%%", padding=3)
    a2.axhline(95, color="red", ls="--", label="порог 95 %")
    a2.set_ylim(min(cov + [95]) - 2, max(cov) + 1.5)
    a2.set_title("Покрытие домов, %")
    a2.legend()

    a3 = ax[1, 1]
    kk = [r["K"] for r in sweep]
    a3.plot(kk, [r["cost"] / 1e6 for r in sweep], "o-", color="#e76f51", label="стоимость, млн руб.")
    a3.axhline(rows[names[0]]["cost"] / 1e6, color="#2a9d8f", ls="--", label="жадный алгоритм")
    a3.set_xlabel("K - число кластеров в начальном разбиении")
    a3.set_ylabel("стоимость, млн руб.")
    a3.set_xscale("log")
    b = a3.twinx()
    b.plot(kk, [r["db"] for r in sweep], "s:", color="#264653", label="индекс Дэвиса-Боулдина")
    b.set_ylabel("индекс Дэвиса-Боулдина (меньше - лучше)")
    h1, l1 = a3.get_legend_handles_labels()
    h2, l2 = b.get_legend_handles_labels()
    a3.legend(h1 + h2, l1 + l2, loc="upper center", fontsize=8)
    a3.set_title("k-means: подбор числа кластеров K")

    fig.suptitle(f"Сравнение подходов (n = {s.n} домов, покрытие по: {a.metric})", fontsize=14)
    fig.tight_layout()
    fig.savefig(a.png, dpi=150)
    print(f"График: {a.png}, таблица: {a.csv}")


if __name__ == "__main__":
    main()