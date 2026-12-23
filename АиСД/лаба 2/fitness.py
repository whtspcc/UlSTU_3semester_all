def route_stats(route, problem):
    dist = problem.dist
    time = 0.0
    total_dist = 0.0
    total_late = 0.0
    prev = 0  # выезжаем с завода

    for shop in route:
        d = dist[prev][shop]
        total_dist += d
        time += d / problem.speed

        start, end = problem.windows[shop]
        if time < start:
            time = start               # приехали рано: ждём открытия окна
        elif time > end:
            total_late += time - end   # опоздали: копим опоздание

        time += problem.service_time   # разгрузка
        prev = shop

    total_dist += dist[prev][0]        # возвращаемся на завод
    return total_dist, total_late


def fitness(route, problem, penalty_coef=10.0 ): #!!!
    total_dist, total_late = route_stats(route, problem)
    return total_dist + penalty_coef * total_late


if __name__ == "__main__":
    from itertools import permutations
    from data import generate_problem

    p = generate_problem(7, seed=1)

    # 1. ручная проверка на одном маршруте
    r = list(range(1, 8))
    print("порядок 1..7:", route_stats(r, p), fitness(r, p))

    # 2. эталон: полный перебор (7! = 5040 вариантов)
    best = min(permutations(range(1, 8)), key=lambda r: fitness(r, p))
    print("лучший:", best)
    print("статистика:", route_stats(best, p), "fitness =", fitness(best, p))
    # ожидаемо: fitness ≈ 427.86, маршрут (4, 7, 2, 6, 1, 3, 5)