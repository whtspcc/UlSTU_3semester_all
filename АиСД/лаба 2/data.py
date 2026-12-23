import math, random
from dataclasses import dataclass

@dataclass
class Problem:
    coords: list
    dist: list
    windows: list
    service_time: float
    speed: float

# index 0 - factory
def generate_problem(n, seed=0, speed=3.0, service_time=5.0, shift=None):
    if shift is None:
        shift = max(240, 40 * n)
    rng = random.Random(seed)
    coords = _generate_coords(n, rng)
    dist = _build_dist(coords)
    windows = _generate_windows(n, dist, speed, rng, shift=shift)
    return Problem(coords, dist, windows, service_time, speed)

def _generate_coords(n, rng, size=100):
    depot = (size / 2, size / 2)
    shops = [(rng.uniform(0, size), rng.uniform(0, size)) for _ in range(n)]
    return [depot] + shops

def _build_dist(coords):
    m = len(coords)
    dist = [[0.0] * m for _ in range(m)]
    for i in range(m):
        for j in range(i+1, m):
            d = math.dist(coords[i], coords[j])
            dist[i][j] = d
            dist[j][i] = d
    return dist

def _generate_windows(n, dist, speed, rng, shift=240, w_min=20, w_max=60):
    windows = [None]
    for i in range(1, n+1):
        earliest = dist[0][i] / speed
        center = rng.uniform(earliest, shift)
        half = rng.uniform(w_min, w_max) / 2
        start = max(0.0, center - half)
        end = center + half
        windows.append((start, end))
    return windows

if __name__ == "__main__":
    p = generate_problem(5, seed=1)
    for i, (c, w) in enumerate(zip(p.coords, p.windows)):
        print(i, tuple(round(v, 1) for v in c), w and tuple(round(v, 1) for v in w))

    p2 = generate_problem(5, seed=1)
    assert p.coords == p2.coords
    assert all(p.dist[i][i] == 0 for i in range(6))
    assert all(p.dist[i][j] == p.dist[j][i] for i in range(6) for j in range(6))
    assert all(w[0] < w[1] for w in p.windows[1:])
    print("OK")