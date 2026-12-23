"""
Размещение базовых станций LoRaWAN на крышах домов.
 
Идея (жадный set cover с ёмкостями + чистка):
  1. Координаты -> километры (локальная проекция).
  2. Кандидаты: каждый дом x каждый тип БС. Для каждого кандидата заранее
     находим соседей в радиусе (cKDTree).
  3. Жадно (ленивая куча) выбираем кандидата с лучшим отношением
     "новые покрытые дома / стоимость". Если дома не влезают по ёмкости,
     берём ближайшие к станции, пока не упрёмся в лимит устройств.
  4. Останавливаемся, когда покрыто >= 95 % (самые невыгодные дома -
     одиночки на окраинах - как раз и остаются непокрытыми).
  5. Чистка: пытаемся удалить станции, чьи дома можно перераспределить
     по другим станциям или чья потеря укладывается в запас над 95 %.
  6. Независимая проверка всех ограничений и запись CSV.
 
Запуск:
    python solve.py задание.csv ответ.csv [--metric houses|devices]
"""
import argparse
import heapq
import math
 
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
 
BS = {
    1: dict(radius=1.0, cap=2000, cost=50_000),
    2: dict(radius=2.0, cap=10_000, cost=180_000),
}
MAX_STATIONS = 1000
MIN_COVERAGE = 0.95  # 95,00 %
EARTH_R = 6371.0088  # км
 
 
def project(lat, lon):
    """Широта/долгота -> плоские координаты в км."""
    lat0 = np.radians(lat.mean())
    # EARTH_R * np.radians(lon)- длина дуги
    # но чем дальше от экватора, тем короче параллели: на широте 54° градус долготы примерно на 40 % короче,
    # чем на экваторе. Эту разницу учитывает множитель cos(lat0 )
    x = EARTH_R * np.radians(lon) * math.cos(lat0)
    y = EARTH_R * np.radians(lat)
    return np.column_stack([x, y])


class Solver:
    def __init__(self, df, metric="houses"):
        self.df = df.reset_index(drop=True)
        self.n = len(self.df)
        self.xy = project(self.df.latitude.values, self.df.longitude.values)
        self.dev = self.df.end_devices_count.values.astype(np.int64)
        # вес дома в процентах покрытия: 1 дом или число устройств
        self.w = np.ones(self.n, dtype=np.int64) if metric == "houses" else self.dev.copy()
        self.total_w = int(self.w.sum())
        self.need = math.ceil(MIN_COVERAGE * self.total_w - 1e-9)
 
        tree = cKDTree(self.xy)
        self.neigh = {
            t: [np.asarray(a, dtype=np.int32)
                for a in tree.query_ball_point(self.xy, p["radius"])]
            for t, p in BS.items()
        }
 
    # жадный шаг
    def _take(self, i, t, covered):
        """Какие непокрытые дома станция (i, t) реально заберёт (с учётом ёмкости)."""
        nb = self.neigh[t][i]
        nb = nb[~covered[nb]]
        if nb.size == 0:
            return nb
        d = np.hypot(*(self.xy[nb] - self.xy[i]).T)
        nb = nb[np.argsort(d, kind="stable")]
        fit = np.cumsum(self.dev[nb]) <= BS[t]["cap"]
        return nb[fit]
 
    def greedy(self):
        covered = np.zeros(self.n, dtype=bool)
        used = np.zeros(self.n, dtype=bool)
        stations = []  # (house_idx, type, [assigned houses])
        got = 0
 
        heap = []
        for t in BS:
            for i in range(self.n):
                taken = self._take(i, t, covered)
                if taken.size:
                    heapq.heappush(heap, (-self.w[taken].sum() / BS[t]["cost"], i, t))
 
        while heap and got < self.need and len(stations) < MAX_STATIONS:
            _, i, t = heapq.heappop(heap)
            if used[i]:
                continue
            taken = self._take(i, t, covered)
            if taken.size == 0:
                continue
            ratio = self.w[taken].sum() / BS[t]["cost"]
            if heap and ratio < -heap[0][0] - 1e-15:
                heapq.heappush(heap, (-ratio, i, t))  # устарело - пересчитали
                continue
            used[i] = True
            covered[taken] = True
            got += int(self.w[taken].sum())
            stations.append([i, t, list(taken)])
        return stations, covered
 
    # чистка
    def prune(self, stations):
        assigned = {s[0]: set(s[2]) for s in stations}
        stype = {s[0]: s[1] for s in stations}
        load = {i: int(self.dev[list(a)].sum()) for i, a in assigned.items()}
        got = sum(int(self.w[list(a)].sum()) for a in assigned.values())
 
        order = sorted(stype, key=lambda i: -BS[stype[i]]["cost"])
        for s in order:
            houses = list(assigned[s])
            # пробуем перераспределить дома по другим станциям
            moves, extra = {}, dict(load)
            ok = True
            for h in houses:
                dest = None
                for o in stype:
                    if o == s:
                        continue
                    r = BS[stype[o]]["radius"]
                    if np.hypot(*(self.xy[h] - self.xy[o])) <= r and \
                            extra[o] + self.dev[h] <= BS[stype[o]]["cap"]:
                        dest = o
                        break
                if dest is None:
                    ok = False
                    break
                extra[dest] += int(self.dev[h])
                moves[h] = dest
            lost = int(self.w[houses].sum())
            if ok:  # всё перераспределили
                for h, o in moves.items():
                    assigned[o].add(h)
                load = extra
                got = got  # покрытие не изменилось
            elif got - lost >= self.need:  # потеря укладывается в запас над 95 %
                got -= lost
            else:
                continue
            del assigned[s], stype[s], load[s]
        return [[i, stype[i], sorted(assigned[i])] for i in stype]
 
    # проверка
    def verify(self, stations):
        seen = set()
        cost = 0
        for i, t, hs in stations:
            assert i not in seen, "две БС на одном доме"
            seen.add(i)
            p = BS[t]
            assert self.dev[hs].sum() <= p["cap"], "превышена ёмкость"
            assert (np.hypot(*(self.xy[hs] - self.xy[i]).T) <= p["radius"] + 1e-9).all(), "вне радиуса"
            cost += p["cost"]
        all_h = [h for _, _, hs in stations for h in hs]
        assert len(all_h) == len(set(all_h)), "дом подключён дважды"
        assert len(stations) <= MAX_STATIONS, "больше 1000 БС"
        cov_h = len(all_h) / self.n
        cov_d = self.dev[all_h].sum() / self.dev.sum()
        return cost, cov_h, cov_d
 
 
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input", nargs="?", default="task/задание.csv")
    ap.add_argument("output", nargs="?", default="ответ.csv")
    ap.add_argument("--metric", choices=["houses", "devices"], default="houses",
                    help="по чему считать 95 %% покрытия: по домам или по устройствам")
    a = ap.parse_args()
 
    df = pd.read_csv(a.input, sep=";")
    s = Solver(df, a.metric)
    st, _ = s.greedy()
    cost0, *_ = s.verify(st)
    st = s.prune(st)
    cost, cov_h, cov_d = s.verify(st)
 
    out = pd.DataFrame({"house_uuid": [s.df.house_uuid[i] for i, _, _ in st],
                        "type": [t for _, t, _ in st]}).sort_values("house_uuid")
    out.to_csv(a.output, sep=";", index=False)
 
    n1 = int((out.type == 1).sum())
    n2 = int((out.type == 2).sum())
    print(f"БС-1: {n1}, БС-2: {n2}, всего: {len(out)}")
    print(f"Стоимость: {cost:,} руб (до чистки {cost0:,})".replace(",", " "))
    print(f"Покрытие домов: {cov_h:.2%}, устройств: {cov_d:.2%}")
 
 
if __name__ == "__main__":
    main()
