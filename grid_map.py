"""
Modélisation de l'environnement du robot : une grille 2D vue comme un graphe.

- Chaque case libre est un NOEUD (état = position (ligne, colonne)).
- Chaque déplacement possible vers une case voisine est une ARÊTE pondérée.
- Le poids d'une arête = coût du terrain de la case d'arrivée
  (multiplié par sqrt(2) pour un déplacement en diagonale).
"""
import math
import random
from collections import deque

# Types de cases
FREE, WALL, MUD, WATER = 0, 1, 2, 3
# Coût pour ENTRER dans une case (None = infranchissable)
TERRAIN_COST = {FREE: 1, WALL: None, MUD: 3, WATER: 5}
TERRAIN_NAME = {FREE: "libre", WALL: "mur", MUD: "boue", WATER: "eau"}

MOVES_4 = [(-1, 0), (1, 0), (0, -1), (0, 1)]
MOVES_8 = MOVES_4 + [(-1, -1), (-1, 1), (1, -1), (1, 1)]


class GridMap:
    def __init__(self, rows, cols, start=None, goal=None, diagonal=False):
        self.rows, self.cols = rows, cols
        self.cells = [[FREE] * cols for _ in range(rows)]
        self.start = start or (0, 0)
        self.goal = goal or (rows - 1, cols - 1)
        self.diagonal = diagonal

    # ---------- Accès aux cases ----------
    def in_bounds(self, pos):
        r, c = pos
        return 0 <= r < self.rows and 0 <= c < self.cols

    def passable(self, pos):
        r, c = pos
        return self.cells[r][c] != WALL

    def set_cell(self, pos, value):
        if pos not in (self.start, self.goal):
            self.cells[pos[0]][pos[1]] = value

    # ---------- Fonction successeur (le graphe) ----------
    def neighbors(self, pos):
        """Renvoie la liste des (voisin, coût_de_l'arête)."""
        r, c = pos
        result = []
        for dr, dc in (MOVES_8 if self.diagonal else MOVES_4):
            nxt = (r + dr, c + dc)
            if not self.in_bounds(nxt) or not self.passable(nxt):
                continue
            if dr and dc:  # diagonale : on interdit de "couper" un coin de mur
                if not self.passable((r + dr, c)) or not self.passable((r, c + dc)):
                    continue
            cost = TERRAIN_COST[self.cells[nxt[0]][nxt[1]]]
            result.append((nxt, cost * (math.sqrt(2) if dr and dc else 1)))
        return result

    def path_cost(self, path):
        """Coût total d'un chemin (somme des poids des arêtes)."""
        total = 0.0
        for a, b in zip(path, path[1:]):
            step = TERRAIN_COST[self.cells[b[0]][b[1]]]
            total += step * (math.sqrt(2) if a[0] != b[0] and a[1] != b[1] else 1)
        return total

    def is_solvable(self):
        seen, queue = {self.start}, deque([self.start])
        while queue:
            cur = queue.popleft()
            if cur == self.goal:
                return True
            for nxt, _ in self.neighbors(cur):
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)
        return False

    def copy(self):
        m = GridMap(self.rows, self.cols, self.start, self.goal, self.diagonal)
        m.cells = [row[:] for row in self.cells]
        return m

    # ---------- Générateurs de cartes ----------
    @staticmethod
    def random(rows, cols, wall_density=0.25, mud_density=0.10, water_density=0.05,
               diagonal=False, seed=None, max_tries=200):
        """Carte aléatoire garantie résoluble (on régénère sinon)."""
        rng = random.Random(seed)
        for _ in range(max_tries):
            m = GridMap(rows, cols, diagonal=diagonal)
            for r in range(rows):
                for c in range(cols):
                    x = rng.random()
                    if x < wall_density:
                        m.cells[r][c] = WALL
                    elif x < wall_density + mud_density:
                        m.cells[r][c] = MUD
                    elif x < wall_density + mud_density + water_density:
                        m.cells[r][c] = WATER
            m.cells[0][0] = m.cells[rows - 1][cols - 1] = FREE
            if m.is_solvable():
                return m
        raise RuntimeError("Impossible de générer une carte résoluble : densité trop élevée")

    @staticmethod
    def maze(rows, cols, seed=None, diagonal=False):
        """Labyrinthe parfait (DFS récursif) : un seul chemin entre deux cases."""
        rng = random.Random(seed)
        m = GridMap(rows, cols, diagonal=diagonal)
        m.cells = [[WALL] * cols for _ in range(rows)]
        stack = [(0, 0)]
        m.cells[0][0] = FREE
        while stack:
            r, c = stack[-1]
            options = [(r + dr, c + dc, dr, dc) for dr, dc in [(-2, 0), (2, 0), (0, -2), (0, 2)]
                       if 0 <= r + dr < rows and 0 <= c + dc < cols and m.cells[r + dr][c + dc] == WALL]
            if not options:
                stack.pop()
                continue
            nr, nc, dr, dc = rng.choice(options)
            m.cells[r + dr // 2][c + dc // 2] = FREE
            m.cells[nr][nc] = FREE
            stack.append((nr, nc))
        m.goal = (rows - 1 - (rows + 1) % 2, cols - 1 - (cols + 1) % 2)
        return m
