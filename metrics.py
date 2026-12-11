"""Mesure des performances d'un algorithme : coût, noeuds, temps, mémoire."""
import time
import tracemalloc

from algorithms import ALGORITHMS, USES_HEURISTIC


def run(name, grid, heuristic="manhattan", measure_memory=True):
    """
    Exécute l'algorithme `name` sur `grid` et renvoie (résultat, dictionnaire de métriques).
    Le temps est mesuré SANS tracemalloc (qui ralentit fortement Python),
    puis la mémoire crête est mesurée lors d'une seconde exécution.
    """
    algo = ALGORITHMS[name]
    kwargs = {"heuristic": heuristic} if name in USES_HEURISTIC else {}

    t0 = time.perf_counter()
    result = algo(grid, **kwargs)
    elapsed = time.perf_counter() - t0

    peak = None
    if measure_memory:
        tracemalloc.start()
        algo(grid, **kwargs)
        peak = tracemalloc.get_traced_memory()[1] / 1024
        tracemalloc.stop()

    return result, {
        "algorithme": name,
        "trouvé": result.found,
        "coût": round(grid.path_cost(result.path), 2) if result.found else None,
        "longueur": len(result.path) - 1 if result.found else None,
        "noeuds développés": result.expanded,
        "frontière max": result.max_frontier,
        "temps (ms)": round(elapsed * 1000, 2),
        "mémoire (Ko)": round(peak, 1) if peak is not None else None,
    }
