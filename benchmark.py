"""
Comparaison expérimentale des algorithmes.

Lancer :  python benchmark.py            (complet, quelques minutes)
          python benchmark.py --rapide   (moins de cartes, pour tester)

Produit dans le dossier results/ :
  - resultats_bruts.csv        : une ligne par (carte, algorithme)
  - tableau_moyennes.md        : moyennes par algorithme et par taille
  - graphiques *.png           : noeuds, temps, coût, heuristiques, densité
"""
import argparse
import csv
import os
import statistics
from collections import defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from algorithms import ALGORITHMS
from grid_map import GridMap
from metrics import run

OUT = "results"


def mean(values):
    values = [v for v in values if v is not None]
    return statistics.mean(values) if values else None


def experiment_sizes(sizes, n_maps):
    """Expérience 1 : tous les algorithmes, tailles croissantes, densité de murs 25 %."""
    rows = []
    for size in sizes:
        for seed in range(n_maps):
            grid = GridMap.random(size, size, wall_density=0.25, seed=seed)
            for name in ALGORITHMS:
                if name == "Génétique" and size > 40:
                    continue  # trop lent et inefficace sur grandes cartes
                _, m = run(name, grid)
                m.update(taille=size, densité=0.25, seed=seed)
                rows.append(m)
        print(f"  taille {size} terminée")
    return rows


def experiment_density(densities, n_maps, size=50):
    """Expérience 2 : effet de la densité d'obstacles (algorithmes exacts + glouton)."""
    rows = []
    for d in densities:
        for seed in range(n_maps):
            grid = GridMap.random(size, size, wall_density=d, seed=seed)
            for name in ["BFS", "Dijkstra (UCS)", "Glouton", "A*"]:
                _, m = run(name, grid, measure_memory=False)
                m.update(taille=size, densité=d, seed=seed)
                rows.append(m)
    return rows


def experiment_heuristics(n_maps, size=50):
    """Expérience 3 : comparaison des heuristiques de A* (4 et 8 voisins)."""
    rows = []
    for diagonal in (False, True):
        for seed in range(n_maps):
            grid = GridMap.random(size, size, seed=seed, diagonal=diagonal)
            optimal = grid.path_cost(ALGORITHMS["Dijkstra (UCS)"](grid).path)
            for h in ["manhattan", "euclidienne", "octile"]:
                for name in ["A*", "A* pondéré (w=2)"]:
                    _, m = run(name, grid, heuristic=h, measure_memory=False)
                    m.update(heuristique=h, diagonales=diagonal,
                             écart_optimal_pct=round(100 * (m["coût"] - optimal) / optimal, 2))
                    rows.append(m)
    return rows


def save_csv(rows, path):
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(rows)


def group(rows, *keys):
    groups = defaultdict(list)
    for r in rows:
        groups[tuple(r[k] for k in keys)].append(r)
    return groups


def line_chart(rows, x_key, y_key, title, filename, log=False):
    plt.figure(figsize=(8, 5))
    for name, items in group(rows, "algorithme").items():
        by_x = group(items, x_key)
        xs = sorted(k[0] for k in by_x)
        ys = [mean(r[y_key] for r in by_x[(x,)]) for x in xs]
        plt.plot(xs, ys, marker="o", label=name[0])
    plt.title(title)
    plt.xlabel(x_key)
    plt.ylabel(y_key)
    if log:
        plt.yscale("log")
    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, filename), dpi=120)
    plt.close()


def write_tables(size_rows, density_rows, heur_rows):
    metrics = ["coût", "noeuds développés", "frontière max", "temps (ms)", "mémoire (Ko)"]
    lines = ["# Résultats du benchmark\n"]
    for (size,), items in sorted(group(size_rows, "taille").items()):
        lines.append(f"\n## Carte {size}x{size}, 25 % de murs ({len(items) // len(group(items, 'algorithme'))} cartes)\n")
        lines.append("| Algorithme | Taux de succès | " + " | ".join(metrics) + " |")
        lines.append("|" + "---|" * (len(metrics) + 2))
        for (name,), rs in group(items, "algorithme").items():
            ok = 100 * sum(r["trouvé"] for r in rs) / len(rs)
            vals = [mean(r[m] for r in rs) for m in metrics]
            lines.append(f"| {name} | {ok:.0f} % | " + " | ".join("-" if v is None else f"{v:.1f}" for v in vals) + " |")

    lines.append("\n## Heuristiques de A* (carte 50x50)\n")
    lines.append("| Voisinage | Algorithme | Heuristique | Noeuds développés | Écart à l'optimal (%) |")
    lines.append("|---|---|---|---|---|")
    for (diag, name, h), rs in group(heur_rows, "diagonales", "algorithme", "heuristique").items():
        lines.append(f"| {'8 voisins' if diag else '4 voisins'} | {name} | {h} | "
                     f"{mean(r['noeuds développés'] for r in rs):.0f} | {mean(r['écart_optimal_pct'] for r in rs):.2f} |")

    lines.append("\n## Effet de la densité de murs (carte 50x50, noeuds développés)\n")
    algos = list(dict.fromkeys(r["algorithme"] for r in density_rows))
    lines.append("| Densité | " + " | ".join(algos) + " |")
    lines.append("|" + "---|" * (len(algos) + 1))
    for (d,), items in sorted(group(density_rows, "densité").items()):
        g = group(items, "algorithme")
        lines.append(f"| {d:.0%} | " + " | ".join(f"{mean(r['noeuds développés'] for r in g[(a,)]):.0f}" for a in algos) + " |")

    with open(os.path.join(OUT, "tableau_moyennes.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rapide", action="store_true", help="version courte pour tester")
    args = parser.parse_args()
    os.makedirs(OUT, exist_ok=True)

    sizes = [20, 30, 50] if args.rapide else [20, 30, 50, 75, 100]
    n_maps = 3 if args.rapide else 10

    print("Expérience 1 : taille de la carte")
    size_rows = experiment_sizes(sizes, n_maps)
    print("Expérience 2 : densité d'obstacles")
    density_rows = experiment_density([0.0, 0.1, 0.2, 0.3, 0.35], n_maps)
    print("Expérience 3 : heuristiques")
    heur_rows = experiment_heuristics(n_maps)

    save_csv(size_rows + density_rows + heur_rows, os.path.join(OUT, "resultats_bruts.csv"))
    write_tables(size_rows, density_rows, heur_rows)

    line_chart(size_rows, "taille", "noeuds développés", "Noeuds développés selon la taille", "1_noeuds_taille.png", log=True)
    line_chart(size_rows, "taille", "temps (ms)", "Temps d'exécution selon la taille", "2_temps_taille.png", log=True)
    line_chart(size_rows, "taille", "coût", "Coût du chemin trouvé selon la taille", "3_cout_taille.png", log=True)
    line_chart(size_rows, "taille", "mémoire (Ko)", "Mémoire crête selon la taille", "4_memoire_taille.png", log=True)
    line_chart(density_rows, "densité", "noeuds développés", "Effet de la densité de murs (50x50)", "5_noeuds_densite.png")

    # Diagramme en barres : heuristiques
    plt.figure(figsize=(9, 5))
    labels, nodes = [], []
    for (diag, name, h), rs in group(heur_rows, "diagonales", "algorithme", "heuristique").items():
        labels.append(f"{'8v' if diag else '4v'} {name.replace(' pondéré (w=2)', ' w=2')}\n{h}")
        nodes.append(mean(r["noeuds développés"] for r in rs))
    plt.bar(range(len(nodes)), nodes, color=["#4a7bd0" if "4v" in l else "#e08a3c" for l in labels])
    plt.xticks(range(len(nodes)), labels, rotation=60, ha="right", fontsize=8)
    plt.ylabel("noeuds développés (moyenne)")
    plt.title("A* : comparaison des heuristiques (bleu = 4 voisins, orange = 8 voisins)")
    plt.tight_layout()
    plt.savefig(os.path.join(OUT, "6_heuristiques.png"), dpi=120)
    plt.close()

    print(f"Terminé. Résultats dans le dossier '{OUT}/'")


if __name__ == "__main__":
    main()
