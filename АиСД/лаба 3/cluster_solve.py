"""
Размещение БС LoRaWAN методом кластеризации (рекурсивный k-means с k = 2).

Идея:
  1. Все дома - один кластер. Пока кластер нельзя обслужить одной станцией
     (не влезает в радиус или в ёмкость), делим его на два (k-means, k = 2).
  2. Для "влезающего" кластера станция ставится на дом, ближайший к центроиду
     (станция может стоять только на крыше), тип - самый дешёвый из подходящих.
  3. Из получившихся листьев берём самые выгодные (вес / стоимость), пока не
     покрыто >= 95 %.
Запуск:
    python cluster_solve.py задание.csv ответ_кластеры.csv [--metric houses|devices]
"""
import argparse
import sys

import numpy as np
import pandas as pd

from solve import BS, MAX_STATIONS, Solver


class ClusterSolver(Solver):
    def _fits(self, idx, c):
        """Подходит ли станция на доме c для кластера idx: возвращает тип или None."""
        dist = np.hypot(*(self.xy[idx] - self.xy[c]).T)
        load = int(self.dev[idx].sum())
        for t in sorted(BS, key=lambda k: BS[k]["cost"]):
            if load <= BS[t]["cap"] and dist.max() <= BS[t]["radius"] - 1e-9:
                return t
        return None

    def _leaf(self, idx):
        """Пробуем поставить станцию на один из домов, ближайших к центроиду."""
        center = self.xy[idx].mean(axis=0)
        order = idx[np.argsort(np.hypot(*(self.xy[idx] - center).T))][:10]
        best = None
        for c in order:
            t = self._fits(idx, c)
            if t is not None and (best is None or BS[t]["cost"] < BS[best[1]]["cost"]):
                best = (int(c), t)
        return best

    def _split(self, idx):
        """k-means с k = 2 (несколько итераций Ллойда)."""
        p = self.xy[idx]
        a = p[np.argmax(np.hypot(*(p - p.mean(axis=0)).T))]      # самая дальняя от центра
        b = p[np.argmax(np.hypot(*(p - a).T))]                    # самая дальняя от неё
        cent = np.array([a, b])
        for _ in range(10):
            lab = np.hypot(*(p[:, None, :] - cent[None]).transpose(2, 0, 1)).argmin(axis=1)
            if lab.min() == lab.max():
                break
            cent = np.array([p[lab == k].mean(axis=0) for k in (0, 1)])
        if lab.min() == lab.max():  # вырожденный случай: режем пополам по x
            lab = (p[:, 0] > np.median(p[:, 0])).astype(int)
            if lab.min() == lab.max():
                lab = (np.arange(len(idx)) % 2)
        return idx[lab == 0], idx[lab == 1]

    def clusters(self, parts=None):
        """Листья-кластеры. parts - начальное разбиение (список массивов индексов);
        по умолчанию все дома - один кластер."""
        leaves = []
        stack = [np.asarray(p) for p in parts] if parts is not None else [np.arange(self.n)]
        while stack:
            idx = stack.pop()
            if idx.size == 0:
                continue
            leaf = self._leaf(idx)
            if leaf is not None:
                leaves.append([leaf[0], leaf[1], sorted(int(h) for h in idx)])
            elif idx.size > 1:
                stack.extend(self._split(idx))
            # иначе: один дом с устройствами > ёмкости - покрыть нельзя
        return leaves

    def solve(self):
        return self.select(self.clusters())

    def select(self, leaves):
        """Берём самые выгодные листья (вес / стоимость), пока не покрыто >= 95 %."""
        leaves = list(leaves)
        leaves.sort(key=lambda s: -self.w[s[2]].sum() / BS[s[1]]["cost"])
        res, got = [], 0
        for s in leaves:
            if got >= self.need or len(res) >= MAX_STATIONS:
                break
            res.append(s)
            got += int(self.w[s[2]].sum())
        return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input", nargs="?", default="task/задание.csv")
    ap.add_argument("output", nargs="?", default="ответ_кластеры.csv")
    ap.add_argument("--metric", choices=["houses", "devices"], default="houses")
    a = ap.parse_args()

    s = ClusterSolver(pd.read_csv(a.input, sep=";"), a.metric)
    st = s.solve()
    cost, cov_h, cov_d = s.verify(st)
    out = pd.DataFrame({"house_uuid": [s.df.house_uuid[i] for i, _, _ in st],
                        "type": [t for _, t, _ in st]}).sort_values("house_uuid")
    out.to_csv(a.output, sep=";", index=False)
    print(f"БС-1: {int((out.type == 1).sum())}, БС-2: {int((out.type == 2).sum())}, всего: {len(out)}")
    print(f"Стоимость: {cost:,} руб".replace(",", " "))
    print(f"Покрытие домов: {cov_h:.2%}, устройств: {cov_d:.2%}")


if __name__ == "__main__":
    main()