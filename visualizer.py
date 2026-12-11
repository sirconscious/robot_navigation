"""
Démonstration interactive (Pygame) de la navigation du robot.

Lancer :  python visualizer.py
Toutes les commandes sont rappelées dans le panneau de droite.
"""
import sys

import pygame

from algorithms import ALGORITHMS, HEURISTICS, USES_HEURISTIC
from grid_map import FREE, MUD, WALL, WATER, GridMap
from metrics import run

ROWS, COLS, CELL = 30, 30, 24
GRID_W, GRID_H = COLS * CELL, ROWS * CELL
PANEL_W = 380
W, H = GRID_W + PANEL_W, max(GRID_H, 720)

# Palette
BG = (24, 26, 32)
COLORS = {FREE: (236, 238, 242), WALL: (45, 48, 58), MUD: (176, 137, 92), WATER: (102, 160, 220)}
GRID_LINE = (210, 214, 222)
VISITED = (255, 214, 120)
FRONT = (255, 170, 70)
PATH = (40, 190, 120)
START, GOAL, ROBOT = (60, 110, 230), (220, 60, 70), (30, 30, 30)
TEXT, MUTED, ACCENT = (235, 237, 242), (150, 156, 170), (255, 190, 80)

TOOLS = {pygame.K_w: ("Mur", WALL), pygame.K_b: ("Boue (x3)", MUD), pygame.K_e: ("Eau (x5)", WATER),
         pygame.K_x: ("Gomme", FREE), pygame.K_s: ("Départ", "start"), pygame.K_g: ("But", "goal")}
ALGO_NAMES = list(ALGORITHMS)
HEUR_NAMES = list(HEURISTICS)

HELP = [
    "1-7  choisir l'algorithme", "ESPACE  lancer (animation)", "A  comparer tous",
    "H  heuristique   D  diagonales", "+/-  vitesse   C  effacer",
    "R  carte aléatoire   L  labyrinthe", "N  carte vide",
    "W mur  B boue  E eau  X gomme", "S déplacer départ  G déplacer but",
    "Clic gauche: outil  Clic droit: gomme",
]


class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Navigation d'un robot - Algorithmes de recherche")
        self.screen = pygame.display.set_mode((W, H))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("dejavusans", 15)
        self.small = pygame.font.SysFont("dejavusans", 13)
        self.big = pygame.font.SysFont("dejavusans", 20, bold=True)
        self.grid = GridMap.random(ROWS, COLS, seed=42)
        self.algo_i, self.heur_i = 4, 0  # A* + Manhattan par défaut
        self.tool = ("Mur", WALL)
        self.speed = 4  # cases développées par image
        self.comparison = []
        self.clear()

    # ---------- état de l'animation ----------
    def clear(self):
        self.result, self.stats = None, None
        self.step = 0           # nombre de cases visitées affichées
        self.path_step = 0      # nombre de cases du chemin affichées
        self.comparison = []

    def launch(self):
        name = ALGO_NAMES[self.algo_i]
        self.clear()
        self.message("Calcul en cours..." if name == "Génétique" else None)
        self.result, self.stats = run(name, self.grid, HEUR_NAMES[self.heur_i])

    def compare_all(self):
        self.clear()
        self.message("Comparaison de tous les algorithmes...")
        self.comparison = [run(n, self.grid, HEUR_NAMES[self.heur_i], measure_memory=False)[1]
                           for n in ALGO_NAMES]

    def message(self, text):
        if text:
            self.draw()
            label = self.big.render(text, True, ACCENT)
            self.screen.blit(label, (GRID_W // 2 - label.get_width() // 2, GRID_H // 2))
            pygame.display.flip()

    # ---------- entrées ----------
    def handle_key(self, key):
        if pygame.K_1 <= key <= pygame.K_7:
            self.algo_i = key - pygame.K_1
            self.clear()
        elif key == pygame.K_SPACE:
            self.launch()
        elif key == pygame.K_a:
            self.compare_all()
        elif key == pygame.K_h:
            self.heur_i = (self.heur_i + 1) % len(HEUR_NAMES)
            self.clear()
        elif key == pygame.K_d:
            self.grid.diagonal = not self.grid.diagonal
            self.clear()
        elif key in (pygame.K_PLUS, pygame.K_KP_PLUS, pygame.K_EQUALS):
            self.speed = min(self.speed * 2, 256)
        elif key in (pygame.K_MINUS, pygame.K_KP_MINUS):
            self.speed = max(self.speed // 2, 1)
        elif key == pygame.K_c:
            self.clear()
        elif key in (pygame.K_r, pygame.K_l, pygame.K_n):
            diag = self.grid.diagonal
            if key == pygame.K_r:
                self.grid = GridMap.random(ROWS, COLS, diagonal=diag)
            elif key == pygame.K_l:
                self.grid = GridMap.maze(ROWS, COLS, diagonal=diag)
            else:
                self.grid = GridMap(ROWS, COLS, diagonal=diag)
            self.clear()
        elif key in TOOLS:
            self.tool = TOOLS[key]

    def handle_mouse(self):
        buttons = pygame.mouse.get_pressed()
        if not (buttons[0] or buttons[2]):
            return
        x, y = pygame.mouse.get_pos()
        if x >= GRID_W or y >= GRID_H:
            return
        pos = (y // CELL, x // CELL)
        value = FREE if buttons[2] else self.tool[1]
        if value == "start" and self.grid.passable(pos) and pos != self.grid.goal:
            self.grid.start = pos
        elif value == "goal" and self.grid.passable(pos) and pos != self.grid.start:
            self.grid.goal = pos
        elif isinstance(value, int):
            self.grid.set_cell(pos, value)
        else:
            return
        self.clear()

    # ---------- dessin ----------
    def rect(self, pos, shrink=0):
        r, c = pos
        return pygame.Rect(c * CELL + shrink, r * CELL + shrink, CELL - 2 * shrink, CELL - 2 * shrink)

    def draw_grid(self):
        g = self.grid
        for r in range(g.rows):
            for c in range(g.cols):
                pygame.draw.rect(self.screen, COLORS[g.cells[r][c]], self.rect((r, c)))
        if self.result:
            visited = self.result.visited
            for p in visited[: self.step]:
                if g.cells[p[0]][p[1]] == FREE:
                    pygame.draw.rect(self.screen, VISITED, self.rect(p))
                else:  # terrain coûteux : on garde sa couleur, avec un point
                    pygame.draw.rect(self.screen, VISITED, self.rect(p, CELL // 3))
            if self.step < len(visited):
                pygame.draw.rect(self.screen, FRONT, self.rect(visited[self.step - 1] if self.step else g.start))
            path = self.result.path[: self.path_step]
            if len(path) > 1:
                pts = [self.rect(p).center for p in path]
                pygame.draw.lines(self.screen, PATH, False, pts, 5)
            if path:
                pygame.draw.circle(self.screen, ROBOT, self.rect(path[-1]).center, CELL // 3)
        for i in range(g.rows + 1):
            pygame.draw.line(self.screen, GRID_LINE, (0, i * CELL), (GRID_W, i * CELL))
        for i in range(g.cols + 1):
            pygame.draw.line(self.screen, GRID_LINE, (i * CELL, 0), (i * CELL, GRID_H))
        pygame.draw.rect(self.screen, START, self.rect(g.start, 3), border_radius=4)
        pygame.draw.rect(self.screen, GOAL, self.rect(g.goal, 3), border_radius=4)

    def text(self, s, x, y, color=TEXT, font=None):
        self.screen.blit((font or self.font).render(s, True, color), (x, y))

    def draw_panel(self):
        x, y = GRID_W + 18, 14
        self.text("Navigation d'un robot", x, y, ACCENT, self.big)
        y += 34
        for i, name in enumerate(ALGO_NAMES):
            sel = i == self.algo_i
            self.text(f"{i + 1}. {name}", x, y, ACCENT if sel else MUTED)
            y += 20
        y += 6
        heur = HEUR_NAMES[self.heur_i] if ALGO_NAMES[self.algo_i] in USES_HEURISTIC else "-"
        self.text(f"Heuristique : {heur}", x, y); y += 20
        self.text(f"Diagonales : {'oui' if self.grid.diagonal else 'non'}", x, y); y += 20
        self.text(f"Outil : {self.tool[0]}    Vitesse : x{self.speed}", x, y); y += 28

        if self.stats:
            s = self.stats
            lines = [("Chemin trouvé", "oui" if s["trouvé"] else "NON"), ("Coût du chemin", s["coût"]),
                     ("Longueur (pas)", s["longueur"]), ("Noeuds développés", s["noeuds développés"]),
                     ("Frontière max", s["frontière max"]), ("Temps", f"{s['temps (ms)']} ms"),
                     ("Mémoire crête", f"{s['mémoire (Ko)']} Ko")]
            self.text("Résultats", x, y, ACCENT); y += 22
            for k, v in lines:
                self.text(k, x, y, MUTED); self.text(str(v if v is not None else "-"), x + 190, y); y += 19
        elif self.comparison:
            self.text("Comparaison (même carte)", x, y, ACCENT); y += 22
            for label, dx in (("Algorithme", 0), ("Coût", 150), ("Noeuds", 210), ("ms", 280)):
                self.text(label, x + dx, y, MUTED, self.small); y += 18
            for s in self.comparison:
                cost = s["coût"] if s["coût"] is not None else "échec"
                self.text(s["algorithme"], x, y, TEXT, self.small)
                self.text(str(cost), x + 150, y, TEXT, self.small)
                self.text(str(s["noeuds développés"]), x + 210, y, TEXT, self.small)
                self.text(str(s["temps (ms)"]), x + 280, y, TEXT, self.small)
                y += 18

        y = H - 20 * len(HELP) - 40
        legend = [(START, "départ"), (GOAL, "but"), (COLORS[MUD], "boue"), (COLORS[WATER], "eau"),
                  (VISITED, "exploré"), (PATH, "chemin")]
        for i, (color, label) in enumerate(legend):
            lx = x + (i % 3) * 115
            ly = y + (i // 3) * 18 - 44
            pygame.draw.rect(self.screen, color, (lx, ly + 3, 12, 12))
            self.text(label, lx + 18, ly, MUTED, self.small)
        for line in HELP:
            self.text(line, x, y, MUTED, self.small)
            y += 20

    def draw(self):
        self.screen.fill(BG)
        self.draw_grid()
        self.draw_panel()

    # ---------- boucle principale ----------
    def update(self):
        if not self.result:
            return
        if self.step < len(self.result.visited):
            self.step = min(self.step + self.speed, len(self.result.visited))
        elif self.path_step < len(self.result.path):
            self.path_step += 1

    def loop(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    self.handle_key(event.key)
            self.handle_mouse()
            self.update()
            self.draw()
            pygame.display.flip()
            self.clock.tick(60)


if __name__ == "__main__":
    App().loop()
