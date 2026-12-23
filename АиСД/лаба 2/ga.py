import random

from operators import (
    init_population, evaluate, tournament_select,
    order_crossover, pmx_crossover,
    swap_mutation, inversion_mutation, mutate,
)


def run_ga(problem,
           pop_size=100,
           elite_pct=0.1,          # доля лучших, переходящих без изменений
           crossover=order_crossover,
           crossover_rate=0.9,
           mutation=swap_mutation,
           mutation_rate=0.2,
           tournament_k=None,
           tournament_k_range=(2, 6),
           max_gen=300,            # условие выхода 1: лимит поколений
           stall_limit=None,       # условие выхода 2: N поколений без улучшения
           target=None,            # условие выхода 3: достигнуто нужное качество
           penalty_coef=10.0,
           seed=0):
    rng = random.Random(seed)
    n = len(problem.coords) - 1

    population = init_population(n, pop_size, rng)
    scores = evaluate(population, problem, penalty_coef)

    best_score = min(scores)
    best_route = population[scores.index(best_score)][:]
    history = [best_score]          # лучшее значение по поколениям (для графиков)
    stall = 0
    elite_n = int(round(elite_pct * pop_size))

    for gen in range(1, max_gen + 1):
        if tournament_k is None:
            k = rng.randint(*tournament_k_range)
        else:
            k = tournament_k

        # 1. элита переходит без изменений
        order = sorted(range(pop_size), key=lambda i: scores[i])
        new_pop = [population[i][:] for i in order[:elite_n]]

        # 2. остальных получаем селекцией, кроссовером и мутацией
        while len(new_pop) < pop_size:
            p1 = tournament_select(population, scores, k, rng)
            p2 = tournament_select(population, scores, k, rng)
            if rng.random() < crossover_rate:
                child = crossover(p1, p2, rng)
            else:
                child = p1[:]
            child = mutate(child, mutation_rate, rng, mutation)
            new_pop.append(child)

        population = new_pop
        scores = evaluate(population, problem, penalty_coef)

        # 3. учёт лучшего и проверка условий выхода
        gen_best = min(scores)
        if gen_best < best_score:
            best_score = gen_best
            best_route = population[scores.index(gen_best)][:]
            stall = 0
        else:
            stall += 1
        history.append(best_score)

        if target is not None and best_score <= target:
            break
        if stall_limit is not None and stall >= stall_limit:
            break

    return best_route, best_score, history


if __name__ == "__main__":
    from data import generate_problem

    p = generate_problem(7, seed=1)
    print("эталон (перебор): 427.86")

    for seed in range(5):
        route, score, hist = run_ga(p, seed=seed)
        print(f"seed={seed}: {score:.2f}, маршрут={route}, "
              f"поколений={len(hist) - 1}")

    # тот же запуск с другим кроссовером и условием выхода
    route, score, hist = run_ga(p, crossover=pmx_crossover,
                                stall_limit=30, seed=0)
    print(f"PMX + stall_limit=30: {score:.2f}, поколений={len(hist) - 1}")