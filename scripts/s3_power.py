"""Simulation-based power for the one-sided Wilcoxon signed-rank tests in H1-H3 (normal approx., pure Python)."""
import math, random
random.seed(1)

def wilcoxon_z(d):
    d = [x for x in d if x != 0]
    n = len(d)
    order = sorted(range(n), key=lambda i: abs(d[i]))
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and abs(d[order[j + 1]]) == abs(d[order[i]]):
            j += 1
        for k in range(i, j + 1):
            ranks[order[k]] = (i + j) / 2 + 1
        i = j + 1
    w = sum(r for r, x in zip(ranks, d) if x > 0)
    mu, sd = n * (n + 1) / 4, math.sqrt(n * (n + 1) * (2 * n + 1) / 24)
    return (w - mu - 0.5) / sd

def power(n, dz, alpha, dist, sims=6000):
    zcrit = {0.05: 1.645, 0.0125: 2.2414}[alpha]
    hit = 0
    for _ in range(sims):
        if dist == "normal":
            d = [random.gauss(dz, 1) for _ in range(n)]
        else:  # heavy-tailed: scaled t(3)-like via normal/sqrt(chi2/3)
            d = []
            for _ in range(n):
                c = sum(random.gauss(0, 1) ** 2 for _ in range(3)) / 3
                d.append(dz * 0.8 + random.gauss(0, 1) / math.sqrt(c) / 1.7)
        hit += wilcoxon_z(d) > zcrit
    return hit / sims

for n in (40, 62, 75):
    for dz in (0.4, 0.5):
        print(n, dz, "alpha=.0125 normal:", round(power(n, dz, 0.0125, "normal"), 3))
