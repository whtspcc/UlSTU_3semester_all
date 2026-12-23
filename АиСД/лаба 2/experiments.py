import time
import statistics

import matplotlib.pyplot as plt

from operators import TOURNAMENT_SIZES

from data import generate_problem
from ga import run_ga
from fitness import route_stats
from operators import (
    order_crossover, pmx_crossover, swap_mutation, inversion_mutation,
)

PENALTY = 10.0


def make_problems(n, data_seeds=(1, 2, 3)):
    return [generate_problem(n, seed=s) for s in data_seeds]


def diagnose(n, seed=1, **params):
    p = generate_problem(n, seed=seed)
    route, score, hist = run_ga(p, seed=0, **params)
    dist, late = route_stats(route, p)
    print(f"n={n}: fitness={score:.0f} | длина={dist:.0f} | "
          f"опоздание={late:.0f} мин | штраф={PENALTY * late:.0f}")
    mid = hist[min(100, len(hist) - 1)]
    print(f"   лучший в начале: {hist[0]:.0f}, "
          f"на 100-м поколении: {mid:.0f}, в конце: {hist[-1]:.0f}")


def run_many(problems, runs=5, **params):
    if not isinstance(problems, (list, tuple)):
        problems = [problems]

    scores, dists, lates, gens, times, ratios, histories = [], [], [], [], [], [], []
    stds, bests = [], []
    for problem in problems:
        problem_scores = []
        p_params = dict(params)
        if callable(p_params.get("target")):          # target как функция от задачи
            p_params["target"] = p_params["target"](problem)
        for seed in range(runs):
            t0 = time.time()
            route, score, hist = run_ga(problem, seed=seed, **p_params)
            times.append(time.time() - t0)
            d, late = route_stats(route, problem)
            scores.append(score)
            problem_scores.append(score)
            dists.append(d)
            lates.append(late)
            gens.append(len(hist) - 1)
            ratios.append(hist[0] / hist[-1])   # во сколько раз ГА улучшил старт
            histories.append(hist)
        stds.append(statistics.pstdev(problem_scores))
        bests.append(min(problem_scores))

    return {
        "mean": statistics.mean(scores),
        "best": statistics.mean(bests),         # лучший из seed, усреднённый по наборам данных
        "std": statistics.mean(stds),           # разброс между seed внутри одного набора данных
        "dist": statistics.mean(dists),
        "late": statistics.mean(lates),
        "ratio": statistics.mean(ratios),
        "gens": statistics.mean(gens),
        "time": statistics.mean(times),
        "histories": histories,
    }


# как ведет себя ГА когда магазинов становится больше
def experiment_genes():
    print("n | fitness | лучший | std | длина | опоздание | улучшение, раз | поколений | время, с")
    for n in (10, 20, 30, 50):
        r = run_many(make_problems(n), runs=5, max_gen=1000, stall_limit=100)
        print(f"{n} | {r['mean']:.0f} | {r['best']:.0f} | {r['std']:.0f} | "
              f"{r['dist']:.0f} | {r['late']:.0f} | {r['ratio']:.0f} | "
              f"{r['gens']:.0f} | {r['time']:.1f}")

def compare(title, problems, configs, runs=5, **common):
    print(f"\n{title}")
    print("конфигурация | fitness | лучший | std | длина | опоздание | поколений | время, с")
    results = {}
    for label, params in configs.items():
        TOURNAMENT_SIZES.clear()
        r = run_many(problems, runs=runs, **{**common, **params})
        results[label] = r
        print(f"{label} | {r['mean']:.0f} | {r['best']:.0f} | {r['std']:.0f} | "
              f"{r['dist']:.0f} | {r['late']:.0f} | {r['gens']:.0f} | {r['time']:.2f}")
        if TOURNAMENT_SIZES:
            print("   размеры турниров:", dict(sorted(TOURNAMENT_SIZES.items())))
    return results

# сравниваем кроссовер ox и pmx
def experiment_crossover(n=30):
    compare(f"Кроссовер (n={n}, max_gen=300)", make_problems(n), {
        "OX":  {"crossover": order_crossover},
        "PMX": {"crossover": pmx_crossover},
    }, max_gen=300)

# сравниваем разные варианты мутации с разными вероятностями
def experiment_mutation(n=30):
    compare(f"Мутация (n={n}, max_gen=300)", make_problems(n), {
        "без мутации":         {"mutation_rate": 0.0},
        "swap, 0.05":          {"mutation": swap_mutation, "mutation_rate": 0.05},
        "swap, 0.2":           {"mutation": swap_mutation, "mutation_rate": 0.2},
        "swap, 0.5":           {"mutation": swap_mutation, "mutation_rate": 0.5},
        "инверсия, 0.05":      {"mutation": inversion_mutation, "mutation_rate": 0.05},
        "инверсия, 0.2":       {"mutation": inversion_mutation, "mutation_rate": 0.2},
        "инверсия, 0.5":       {"mutation": inversion_mutation, "mutation_rate": 0.5},
    }, max_gen=300)

# сравниваем какое количество элиты переносить в след поколение
def experiment_elite(n=30, mutation_rate=0.2):
    compare(f"Элитизм: % особей без изменений (n={n}, мутация {mutation_rate}, max_gen=300)",
            make_problems(n), {
        "0%":  {"elite_pct": 0.0},
        "5%":  {"elite_pct": 0.05},
        "10%": {"elite_pct": 0.10},
        "30%": {"elite_pct": 0.30},
        "60%": {"elite_pct": 0.60},
    }, max_gen=300, mutation_rate=mutation_rate)

# сравниваем лимиты: когда алгоритм должен прекратить работу
def experiment_exit(n=30):
    problems = make_problems(n)
    # эталон качества для каждого набора: лучший результат длинного запуска
    refs = {id(p): min(run_ga(p, seed=s, max_gen=1000)[1] for s in range(3))
            for p in problems}
    compare(f"Условия выхода (n={n})", problems, {
        "лимит 100 поколений":       {"max_gen": 100},
        "лимит 300 поколений":       {"max_gen": 300},
        "лимит 1000 поколений":      {"max_gen": 1000},
        "без улучшения 20":          {"max_gen": 1000, "stall_limit": 20},
        "без улучшения 50":          {"max_gen": 1000, "stall_limit": 50},
        "без улучшения 100":         {"max_gen": 1000, "stall_limit": 100},
        "цель: эталон +10%":         {"max_gen": 1000,
                                      "target": lambda p: 1.10 * refs[id(p)]},
    })

# сравниваем разные размеры популяции
def experiment_population(n=30):
    compare(f"Размер популяции (n={n}, max_gen=300)", make_problems(n), {
        f"pop={k}": {"pop_size": k} for k in (20, 50, 100, 200, 400)
    }, max_gen=300)

# сравниваем разные размеры турнира
def experiment_tournament(n=30):
    compare(f"Размер турнира (n={n}, max_gen=300)", make_problems(n), {
        f"k={k}": {"tournament_k": k} for k in (2, 3, 5, 10)
    }, max_gen=300)

def plot_convergence(problems, configs, title, filename, logy=True):
    plt.figure(figsize=(8, 5))
    for label, params in configs.items():
        r = run_many(problems, runs=5, **params)
        length = max(len(h) for h in r["histories"])
        padded = [h + [h[-1]] * (length - len(h)) for h in r["histories"]]
        avg = [statistics.mean(h[i] for h in padded) for i in range(length)]
        plt.plot(avg, label=label)
    if logy:
        plt.yscale("log")   # старт на порядки хуже финала: в линейной шкале кривые слипаются
    plt.xlabel("Поколение")
    plt.ylabel("Лучший fitness (среднее по запускам)")
    plt.title(title)
    plt.legend()
    plt.grid(alpha=0.3)
    plt.savefig(filename, dpi=150)
    plt.close()

def experiment_plots(n=30):
    problems = make_problems(n)
    plot_convergence(problems, {
        "OX": {"crossover": order_crossover},
        "PMX": {"crossover": pmx_crossover},
    }, f"Кроссоверы, n={n}", "crossover.png")
    plot_convergence(problems, {
        "без мутации": {"mutation_rate": 0.0},
        "swap, 0.2": {"mutation": swap_mutation, "mutation_rate": 0.2},
        "инверсия, 0.2": {"mutation": inversion_mutation, "mutation_rate": 0.2},
        "инверсия, 0.5": {"mutation": inversion_mutation, "mutation_rate": 0.5},
    }, f"Мутации, n={n}", "mutation.png")


if __name__ == "__main__":
    experiment_exit()
    experiment_population()
    experiment_tournament()
    experiment_elite(mutation_rate=0.05)
    experiment_plots()