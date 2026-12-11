"""
Algorithmes de recherche pour la navigation du robot.

Tous les algorithmes ont la même signature : algo(grid) -> SearchResult
  - path     : liste de positions du départ au but (vide si échec)
  - visited  : ordre dans lequel les noeuds ont été développés (pour l'animation)
  - expanded : nombre de noeuds développés
  - max_frontier : taille maximale de la frontière (indicateur mémoire)
"""
import heapq
import math
import random
from collections import deque
from dataclasses import dataclass, field


@dataclass
class SearchResult:
    path: list = field(default_factory=list)
    visited: list = field(default_factory=list)
    max_frontier: int = 0

    @property
    def expanded(self):
        return len(self.visited)

    @property
    def found(self):
        return bool(self.path)


def reconstruct(parent, goal):
    path, node = [], goal
    while node is not None:
        path.append(node)
        node = parent[node]
    return path[::-1]


# ---------------- Heuristiques ----------------
def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def euclidean(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def octile(a, b):
    """Distance exacte sur une grille 8-connexe sans obstacle."""
    dx, dy = abs(a[0] - b[0]), abs(a[1] - b[1])
    return max(dx, dy) + (math.sqrt(2) - 1) * min(dx, dy)


HEURISTICS = {"manhattan": manhattan, "euclidienne": euclidean, "octile": octile}


# ---------------- Recherche non informée ----------------
def bfs(grid):
    """Parcours en largeur : file FIFO. Optimal en nombre de pas (pas en coût)."""
    parent = {grid.start: None}
    frontier = deque([grid.start])
    res = SearchResult()
    while frontier:
        res.max_frontier = max(res.max_frontier, len(frontier))
        node = frontier.popleft()
        res.visited.append(node)
        if node == grid.goal:
            res.path = reconstruct(parent, node)
            return res
        for nxt, _ in grid.neighbors(node):
            if nxt not in parent:
                parent[nxt] = node
                frontier.append(nxt)
    return res


def dfs(grid):
    """Parcours en profondeur : pile LIFO. Rapide à trouver UN chemin, souvent mauvais."""
    parent = {grid.start: None}
    frontier = [grid.start]
    closed = set()
    res = SearchResult()
    while frontier:
        res.max_frontier = max(res.max_frontier, len(frontier))
        node = frontier.pop()
        if node in closed:
            continue
        closed.add(node)
        res.visited.append(node)
        if node == grid.goal:
            res.path = reconstruct(parent, node)
            return res
        for nxt, _ in reversed(grid.neighbors(node)):
            if nxt not in closed:
                parent[nxt] = node
                frontier.append(nxt)
    return res


# ---------------- Recherche guidée par le coût / l'heuristique ----------------
def best_first(grid, g_weight, h_func=None, h_weight=1.0):
    """
    Recherche meilleur-d'abord générique : f(n) = g_weight * g(n) + h_weight * h(n)
      - Dijkstra / UCS : g_weight=1, h=0
      - Glouton        : g_weight=0, h_weight=1
      - A*             : g_weight=1, h_weight=1
      - A* pondéré     : g_weight=1, h_weight=w>1
    """
    h = (lambda n: h_func(n, grid.goal)) if h_func else (lambda n: 0)
    g = {grid.start: 0.0}
    parent = {grid.start: None}
    # Départage des égalités de f : on préfère le noeud le plus proche du but (h petit),
    # puis l'ordre d'insertion. Cela évite d'explorer des "plateaux" de f égal.
    counter = 0
    frontier = [(h_weight * h(grid.start), h(grid.start), counter, grid.start)]
    closed = set()
    res = SearchResult()
    while frontier:
        res.max_frontier = max(res.max_frontier, len(frontier))
        _, _, _, node = heapq.heappop(frontier)
        if node in closed:
            continue
        closed.add(node)
        res.visited.append(node)
        if node == grid.goal:
            res.path = reconstruct(parent, node)
            return res
        for nxt, cost in grid.neighbors(node):
            new_g = g[node] + cost
            if nxt not in closed and new_g < g.get(nxt, float("inf")):
                g[nxt] = new_g
                parent[nxt] = node
                counter += 1
                h_n = h(nxt)
                heapq.heappush(frontier, (g_weight * new_g + h_weight * h_n, h_n, counter, nxt))
    return res


def dijkstra(grid):
    return best_first(grid, g_weight=1)


def greedy(grid, heuristic="manhattan"):
    return best_first(grid, g_weight=0, h_func=HEURISTICS[heuristic])


def astar(grid, heuristic="manhattan", weight=1.0):
    return best_first(grid, g_weight=1, h_func=HEURISTICS[heuristic], h_weight=weight)


# ---------------- Métaheuristique : algorithme génétique ----------------
def genetic(grid, pop_size=100, generations=150, mutation_rate=0.05, seed=0):
    """
    Un individu = une suite de directions (gènes). On "fait marcher" le robot :
    un mouvement vers un mur est ignoré, on s'arrête quand le but est atteint.
    Fitness (à minimiser) = 10 * distance restante au but + coût du chemin.
    Pas de garantie d'optimalité ni même de trouver le but : sert de contraste.
    """
    rng = random.Random(seed)
    moves = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    if grid.diagonal:
        moves += [(-1, -1), (-1, 1), (1, -1), (1, 1)]
    length = 3 * (grid.rows + grid.cols)
    res = SearchResult()

    # Pré-calcul des voisins accessibles de chaque case (accélère l'évaluation)
    reachable = {}
    explored = set()  # cases visitées par au moins un individu (pour l'animation)

    def valid_from(pos):
        if pos not in reachable:
            reachable[pos] = {n for n, _ in grid.neighbors(pos)}
        return reachable[pos]

    def walk(genes):
        pos, path = grid.start, [grid.start]
        for dr, dc in genes:
            nxt = (pos[0] + dr, pos[1] + dc)
            if nxt in valid_from(pos):
                pos = nxt
                path.append(pos)
                if pos not in explored:
                    explored.add(pos)
                    res.visited.append(pos)
                if pos == grid.goal:
                    break
        return path

    def fitness(genes):
        path = walk(genes)
        return 10 * manhattan(path[-1], grid.goal) + grid.path_cost(path), path

    population = [[rng.choice(moves) for _ in range(length)] for _ in range(pop_size)]
    best_score, best_path = float("inf"), []
    for _ in range(generations):
        scored = sorted((fitness(ind) + (ind,) for ind in population), key=lambda t: t[0])
        if scored[0][0] < best_score:
            best_score, best_path = scored[0][0], scored[0][1]
        elite = [ind for _, _, ind in scored[: pop_size // 5]]  # sélection : 20 % meilleurs
        population = elite[:]
        while len(population) < pop_size:
            a, b = rng.sample(elite, 2)
            cut = rng.randrange(1, length)  # croisement en un point
            child = a[:cut] + b[cut:]
            child = [rng.choice(moves) if rng.random() < mutation_rate else gene for gene in child]
            population.append(child)
    res.max_frontier = pop_size
    if best_path and best_path[-1] == grid.goal:
        res.path = simplify_loops(best_path)
    return res


def simplify_loops(path):
    """Supprime les boucles d'un chemin (si une case est revisitée)."""
    out, index = [], {}
    for p in path:
        if p in index:
            out = out[: index[p] + 1]
            index = {q: i for i, q in enumerate(out)}
        else:
            index[p] = len(out)
            out.append(p)
    return out


# Registre utilisé par l'interface et le benchmark
ALGORITHMS = {
    "BFS": bfs,
    "DFS": dfs,
    "Dijkstra (UCS)": dijkstra,
    "Glouton": greedy,
    "A*": astar,
    "A* pondéré (w=2)": lambda g, heuristic="manhattan": astar(g, heuristic, weight=2.0),
    "Génétique": genetic,
}
USES_HEURISTIC = {"Glouton", "A*", "A* pondéré (w=2)"}
