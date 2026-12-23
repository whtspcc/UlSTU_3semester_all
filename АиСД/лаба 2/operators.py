import random
from fitness import fitness

from collections import Counter

TOURNAMENT_SIZES = Counter()   # сколько раз выбран турнир каждого размера

def init_population(n, pop_size, rng):
    """pop_size случайных перестановок магазинов 1..n."""
    shops = list(range(1, n + 1))
    return [rng.sample(shops, n) for _ in range(pop_size)]

def evaluate(population, problem, penalty_coef=10.0):
    """Список fitness в том же порядке, что и особи."""
    return [fitness(route, problem, penalty_coef) for route in population]

def tournament_select(population, scores, k_max, rng):
    k = rng.randint(2, min(k_max, len(population)))
    TOURNAMENT_SIZES[k] += 1
    contenders = rng.sample(range(len(population)), k)
    winner = min(contenders, key=lambda i: scores[i])
    return population[winner][:]

def order_crossover(p1, p2, rng):
    n = len(p1)
    a, b = sorted(rng.sample(range(n + 1), 2))
    child = [None] * n
    child[a:b] = p1[a:b]                      # кусок первого родителя копируем как есть
    used = set(p1[a:b])
    fill = [g for g in p2 if g not in used]   # остальные гены берём в порядке второго родителя
    it = iter(fill)
    for i in range(n):
        if child[i] is None:
            child[i] = next(it)
    return child

def pmx_crossover(p1, p2, rng):
    n = len(p1)
    a, b = sorted(rng.sample(range(n + 1), 2))
    child = [None] * n
    child[a:b] = p1[a:b]
    for i in range(a, b):
        gene = p2[i]
        if gene in child[a:b]:
            continue
        pos = i
        while a <= pos < b:                   
            pos = p2.index(p1[pos])
        child[pos] = gene
    for i in range(n):                        
        if child[i] is None:
            child[i] = p2[i]
    return child

def swap_mutation(route, rng):
    r = route[:]
    i, j = rng.sample(range(len(r)), 2)
    r[i], r[j] = r[j], r[i]
    return r

def inversion_mutation(route, rng):
    r = route[:]
    i, j = sorted(rng.sample(range(len(r)), 2))
    r[i:j + 1] = reversed(r[i:j + 1])
    return r


def mutate(route, rate, rng, method=swap_mutation):
    """Мутация происходит не всегда, а с вероятностью rate."""
    if rng.random() < rate:
        return method(route, rng)
    return route[:]

if __name__ == "__main__":
    from data import generate_problem

    p = generate_problem(7, seed=1, speed=3.0)
    rng = random.Random(0)
    n = 7
    target = list(range(1, n + 1))

    # 1. всё, что возвращают операторы, должно быть валидной перестановкой
    for _ in range(2000):
        p1 = rng.sample(target, n)
        p2 = rng.sample(target, n)
        for cx in (order_crossover, pmx_crossover):
            assert sorted(cx(p1, p2, rng)) == target, cx.__name__
        for mt in (swap_mutation, inversion_mutation):
            assert sorted(mt(p1, rng)) == target, mt.__name__
    print("операторы дают валидные перестановки")

    # 2. родители не должны портиться
    p1 = [1, 2, 3, 4, 5, 6, 7]
    p2 = [7, 6, 5, 4, 3, 2, 1]
    order_crossover(p1, p2, rng); pmx_crossover(p1, p2, rng)
    swap_mutation(p1, rng); inversion_mutation(p1, rng)
    assert p1 == [1, 2, 3, 4, 5, 6, 7] and p2 == [7, 6, 5, 4, 3, 2, 1]

    # 3. потомок действительно наследует что-то от родителей
    print("OX :", order_crossover(p1, p2, rng))
    print("PMX:", pmx_crossover(p1, p2, rng))
    print("OK")