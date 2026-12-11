# Navigation d'un robot dans un environnement avec obstacles

Projet du module d'Intelligence Artificielle : un robot doit trouver un chemin entre un point de départ et un but sur une carte contenant des murs et des terrains plus ou moins coûteux. On compare des **algorithmes de recherche non informée**, **informée (heuristique)** et une **métaheuristique** (algorithme génétique).

## Installation et lancement

```bash
python3 -m venv venv && source venv/bin/activate   # optionnel
pip install -r requirements.txt

python visualizer.py          # démonstration interactive
python benchmark.py --rapide  # comparaison rapide (~20 s)
python benchmark.py           # comparaison complète (~2 min) -> dossier results/
```

### Commandes de la démonstration

| Touche | Action |
|---|---|
| `1` à `7` | choisir l'algorithme (BFS, DFS, Dijkstra, Glouton, A*, A* pondéré, Génétique) |
| `ESPACE` | lancer l'algorithme avec animation (cases explorées puis chemin) |
| `A` | lancer **tous** les algorithmes sur la même carte et afficher un tableau comparatif |
| `H` | changer d'heuristique (Manhattan, euclidienne, octile) |
| `D` | activer/désactiver les déplacements en diagonale |
| `+` / `-` | vitesse de l'animation |
| `R` / `L` / `N` | carte aléatoire / labyrinthe / carte vide |
| `W` `B` `E` `X` | outil : mur, boue, eau, gomme (puis clic gauche pour dessiner) |
| `S` / `G` | déplacer le départ / le but (puis clic gauche) |
| clic droit | effacer une case |
| `C` / `Échap` | effacer les résultats / quitter |

**Scénario conseillé pour la vidéo et la démo en direct :**
1. Carte aléatoire, lancer `1` BFS puis `5` A* : A* explore beaucoup moins de cases pour le même coût.
2. Lancer `2` DFS : le chemin est très long et sinueux.
3. Dessiner une grande zone de boue (`B`) sur la ligne droite : BFS la traverse (il ignore les coûts), Dijkstra et A* la contournent.
4. Lancer `4` Glouton puis `6` A* pondéré : très rapides mais chemin plus cher.
5. Touche `A` : tableau comparatif de tous les algorithmes.
6. Touche `L` : labyrinthe, où l'heuristique aide beaucoup moins.

## Structure du code (architecture)

```
grid_map.py     Modèle : la grille, les terrains, la fonction successeur (graphe), générateurs de cartes
algorithms.py   BFS, DFS, Dijkstra, Glouton, A*, A* pondéré, algorithme génétique + heuristiques
metrics.py      Exécute un algorithme et mesure coût, noeuds développés, frontière, temps, mémoire
visualizer.py   Interface Pygame (édition de la carte, animation, comparaison)
benchmark.py    Expériences automatiques -> CSV, tableaux Markdown, graphiques matplotlib
results/        Sorties du benchmark
```

```
            +-------------+
            | grid_map.py |  (modèle du problème = graphe)
            +------+------+
                   |
            +------v-------+       +------------+
            | algorithms.py|<------| metrics.py |
            +------+-------+       +-----+------+
                   |                     |
         +---------v-----+        +------v-------+
         | visualizer.py |        | benchmark.py |
         |  (démo live)  |        | (expériences)|
         +---------------+        +--------------+
```

Chaque algorithme a la même interface `algo(grille) -> SearchResult` (chemin, ordre de visite, taille max de la frontière). L'interface et le benchmark n'ont donc pas besoin de connaître les détails des algorithmes.

**Choix des outils.** Python : lisible, recommandé par le module, et suffisant pour des grilles de quelques milliers de cases. Pygame : animation simple et fluide pour la démonstration. Matplotlib : graphiques des résultats. `heapq` et `collections.deque` (bibliothèque standard) : file de priorité et file FIFO efficaces. `tracemalloc` : mesure de la mémoire crête.

---

## 1. Formulation du problème

Un robot autonome se trouve sur une case de départ d'un environnement connu. Il doit rejoindre une case but **en évitant les obstacles** et en **minimisant le coût total du trajet**, certains terrains étant plus difficiles à traverser que d'autres.

## 2. Description du problème

- L'environnement est une grille 2D (30×30 dans la démo, de 20×20 à 100×100 dans les tests).
- Types de cases : **libre** (coût 1), **boue** (coût 3), **eau** (coût 5), **mur** (infranchissable).
- Le robot se déplace dans 4 directions (haut, bas, gauche, droite) ou, en option, 8 directions (diagonales de coût ×√2, sans « couper » le coin d'un mur).
- L'environnement est statique et entièrement connu.

## 3. Modélisation et représentation

Le problème est modélisé comme une **recherche dans un graphe** :

| Élément | Modélisation |
|---|---|
| État | position du robot `(ligne, colonne)` |
| État initial | case de départ |
| Actions | déplacements vers une case voisine franchissable |
| Fonction successeur | `GridMap.neighbors(pos)` renvoie les voisins et le coût de chaque arête |
| Test de but | `pos == but` |
| Coût d'un chemin | somme des coûts des cases traversées (×√2 en diagonale) |

Chaque case libre est un **noeud**, chaque déplacement possible une **arête pondérée**. Le graphe n'est jamais construit entièrement en mémoire : il est généré à la demande par la fonction successeur. L'exploration d'un algorithme forme un **arbre de recherche** (mémorisé par le dictionnaire `parent`, qui sert à reconstruire le chemin).

Taille de l'espace d'états : au plus `lignes × colonnes` états (2 500 pour 50×50, 10 000 pour 100×100), facteur de branchement b ≤ 4 (ou 8).

## 4. Algorithmes choisis

| Algorithme | Famille | Structure | Complet | Optimal (coût) |
|---|---|---|---|---|
| **BFS** (largeur) | non informée | file FIFO | oui | seulement si tous les coûts sont égaux |
| **DFS** (profondeur) | non informée | pile LIFO | oui (graphe fini) | non |
| **Dijkstra / UCS** | non informée, coût uniforme | file de priorité sur g(n) | oui | oui |
| **Glouton (Best-First)** | heuristique | priorité sur h(n) | oui (graphe fini) | non |
| **A\*** | heuristique | priorité sur f(n) = g(n) + h(n) | oui | oui si h admissible |
| **A\* pondéré** | heuristique | f(n) = g(n) + w·h(n), w = 2 | oui | non, coût ≤ w × optimal |
| **Algorithme génétique** | métaheuristique | population de suites de déplacements | non | non |

**Heuristiques** (distance estimée jusqu'au but) :
- **Manhattan** `|dx| + |dy|` : exacte sans obstacle en 4 voisins, donc admissible et la plus informée en 4 voisins. **Non admissible** en 8 voisins (une diagonale coûte √2 < 2).
- **Euclidienne** `√(dx² + dy²)` : toujours admissible, mais plus faible (sous-estime davantage).
- **Octile** `max + (√2 − 1)·min` : exacte sans obstacle en 8 voisins, admissible dans les deux cas.

Comme le coût minimal d'une case est 1, ces heuristiques restent admissibles malgré la boue et l'eau (elles sous-estiment seulement plus).

**Justification.** BFS et DFS servent de référence non informée. Dijkstra garantit le chemin le moins cher quand les terrains ont des coûts différents. A\* garde cette garantie tout en guidant la recherche vers le but : c'est l'algorithme de référence en robotique et dans les jeux vidéo. Le glouton et A\* pondéré montrent le compromis rapidité/qualité. L'algorithme génétique illustre une approche métaheuristique : un individu est une suite de directions, la fitness vaut `10 × distance restante + coût du chemin`, avec sélection des 20 % meilleurs, croisement en un point et mutation.

**Optimisation implémentée.** En cas d'égalité de f, A\* choisit le noeud de plus petit h (le plus proche du but). Sur une carte sans mur, cela fait passer A\* de ~1 590 à ~220 noeuds développés sur 50×50, sans changer le coût du chemin.

## 5. Architecture globale

Voir la section « Structure du code » ci-dessus : modèle (grille/graphe) → algorithmes → mesures → interface ou benchmark.

## 6. Implémentation et simulation

- Toutes les recherches à file de priorité (Dijkstra, Glouton, A\*, A\* pondéré) partagent une seule fonction `best_first(grid, g_weight, h_func, h_weight)` : seul le calcul de f(n) change. Cela montre bien qu'il s'agit de la même famille d'algorithmes.
- Chaque algorithme enregistre l'ordre des noeuds développés : la démo anime cette exploration (cases jaunes) puis le chemin final (vert) et le robot.
- Les cartes aléatoires sont générées avec une graine (seed) pour être reproductibles, et régénérées si elles n'ont pas de solution.

## 7. Optimisation et comparaison

`benchmark.py` lance trois expériences, 10 cartes par configuration :
1. **Taille** de la carte (20 à 100), 25 % de murs, 10 % de boue, 5 % d'eau : tous les algorithmes (génétique jusqu'à 30×30 seulement, car trop lent ensuite).
2. **Densité** de murs (0 % à 35 %) sur 50×50.
3. **Heuristiques** de A\* et A\* pondéré, en 4 et 8 voisins, avec l'écart au coût optimal.

Mesures : coût du chemin, longueur, noeuds développés, taille max de la frontière, temps (ms), mémoire crête (Ko, via `tracemalloc`).

## 8. Présentation des résultats

Tableaux complets : [`results/tableau_moyennes.md`](results/tableau_moyennes.md). Graphiques : `results/*.png`.

**Carte 50×50, 25 % de murs (moyenne de 10 cartes)**

| Algorithme | Coût | Noeuds développés | Temps (ms) | Mémoire (Ko) |
|---|---|---|---|---|
| BFS | 152.8 | 1855 | 2.9 | 188 |
| DFS | 1086.2 | 1444 | 2.7 | 287 |
| Dijkstra (UCS) | **114.2** | 1853 | 4.5 | 425 |
| Glouton | 180.6 | 163 | 0.5 | 37 |
| A\* (Manhattan) | **114.2** | 973 | 2.7 | 187 |
| A\* pondéré (w=2) | 129.8 | 183 | 0.6 | 41 |

**Carte 100×100** : Dijkstra et A\* trouvent tous deux un coût moyen de 225.8, mais A\* développe 3 876 noeuds contre 7 438 pour Dijkstra. DFS donne un coût moyen de 5 039, soit plus de 22 fois l'optimal.

**Heuristiques (50×50)** : en 4 voisins, A\* avec Manhattan développe 973 noeuds, contre 1 449 avec octile et 1 517 avec euclidienne, pour le même coût optimal. En 8 voisins, Manhattan développe moins de noeuds (558) mais trouve un chemin 1,2 % plus cher que l'optimal.

**Génétique** : trouve le but sur 9 cartes 20×20 et 30×30 sur 10, en environ 1 seconde (≈ 1 000 fois plus lent que A\*).

![noeuds](results/1_noeuds_taille.png)
![heuristiques](results/6_heuristiques.png)

## 9. Interprétation des résultats

- **BFS** trouve le chemin le plus court en **nombre de pas**, mais pas le moins cher : il traverse la boue et l'eau sans tenir compte de leur coût (152.8 contre 114.2).
- **DFS** explore à peu près autant que BFS mais donne des chemins très mauvais : il suit une direction jusqu'au bout sans aucune notion de distance. Sa frontière est aussi la plus grande ici, car il empile beaucoup de voisins.
- **Dijkstra** est optimal mais explore presque toute la carte : il s'étend en « cercle » autour du départ sans savoir où est le but.
- **A\*** obtient **le même coût que Dijkstra** (preuve pratique de l'optimalité avec une heuristique admissible) en développant environ **2 fois moins de noeuds**. Le gain est moins fort qu'en terrain uniforme, car l'heuristique ignore la boue et l'eau et sous-estime donc beaucoup le coût réel. Sans aucun mur (densité 0 %), A\* développe 216 noeuds contre 2 500 pour Dijkstra, soit un gain d’environ 10 fois.
- **Glouton** et **A\* pondéré** sont 5 à 10 fois plus rapides, mais leurs chemins sont plus chers (+58 % et +14 % sur 50×50). A\* pondéré est un bon compromis quand le temps de calcul est critique.
- **Heuristiques** : plus une heuristique est proche du coût réel tout en restant admissible, moins A\* explore. Manhattan est la meilleure en 4 voisins. En 8 voisins elle surestime et A\* perd l'optimalité : il faut utiliser octile.
- **Densité de murs** : pour BFS et Dijkstra, plus il y a de murs, moins il y a de cases à explorer. Pour A\* et le glouton c'est l'inverse : les murs « trompent » l'heuristique et obligent à des détours.
- **Labyrinthe** : il n'y a qu'un chemin, donc tous les algorithmes trouvent le même, et l'heuristique aide peu car la distance à vol d'oiseau ne reflète pas le vrai trajet.
- **Génétique** : inadapté à ce problème. L'espace de recherche (suites de déplacements) est énorme alors qu'un algorithme exact résout le graphe en quelques millisecondes. Les métaheuristiques sont utiles quand l'espace est trop grand pour une recherche exhaustive (voyageur de commerce, emploi du temps), pas pour un plus court chemin dans un graphe de quelques milliers de noeuds.

## 10. Discussion et perspectives

**Limites.** L'environnement est statique et entièrement connu, le robot est un point qui occupe une case, et les mesures de temps en Python dépendent de la machine (seuls les ordres de grandeur comptent).

**Perspectives.**
- Obstacles mobiles et replanification avec **D\* Lite** ou **LPA\***.
- Environnement partiellement connu (capteurs) : le robot découvre la carte en avançant.
- **Jump Point Search** pour accélérer A\* sur des grilles uniformes.
- Plusieurs robots sans collision (Conflict-Based Search).
- Lissage du chemin et passage à un vrai robot via **ROS**.
