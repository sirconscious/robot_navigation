# Résultats du benchmark


## Carte 20x20, 25 % de murs (10 cartes)

| Algorithme | Taux de succès | coût | noeuds développés | frontière max | temps (ms) | mémoire (Ko) |
|---|---|---|---|---|---|---|
| BFS | 100 % | 64.2 | 288.9 | 17.8 | 0.5 | 17.8 |
| DFS | 100 % | 206.4 | 259.5 | 111.9 | 0.5 | 25.4 |
| Dijkstra (UCS) | 100 % | 47.6 | 285.0 | 20.8 | 0.7 | 38.0 |
| Glouton | 100 % | 67.6 | 55.4 | 33.5 | 0.2 | 12.0 |
| A* | 100 % | 47.6 | 151.5 | 46.8 | 0.4 | 29.0 |
| A* pondéré (w=2) | 100 % | 51.2 | 60.0 | 35.1 | 0.2 | 12.1 |
| Génétique | 90 % | 50.0 | 265.9 | 100.0 | 625.9 | 1359.9 |

## Carte 30x30, 25 % de murs (10 cartes)

| Algorithme | Taux de succès | coût | noeuds développés | frontière max | temps (ms) | mémoire (Ko) |
|---|---|---|---|---|---|---|
| BFS | 100 % | 87.8 | 658.6 | 29.4 | 1.1 | 34.3 |
| DFS | 100 % | 418.0 | 566.4 | 241.7 | 1.1 | 62.5 |
| Dijkstra (UCS) | 100 % | 71.4 | 654.8 | 34.7 | 1.7 | 93.7 |
| Glouton | 100 % | 100.2 | 83.2 | 53.3 | 0.3 | 20.6 |
| A* | 100 % | 71.4 | 311.6 | 83.9 | 0.9 | 69.0 |
| A* pondéré (w=2) | 100 % | 75.2 | 94.1 | 55.5 | 0.3 | 21.9 |
| Génétique | 90 % | 83.8 | 565.3 | 100.0 | 1036.5 | 2088.5 |

## Carte 50x50, 25 % de murs (10 cartes)

| Algorithme | Taux de succès | coût | noeuds développés | frontière max | temps (ms) | mémoire (Ko) |
|---|---|---|---|---|---|---|
| BFS | 100 % | 152.8 | 1855.4 | 47.1 | 2.9 | 188.4 |
| DFS | 100 % | 1086.2 | 1444.2 | 638.1 | 2.7 | 287.2 |
| Dijkstra (UCS) | 100 % | 114.2 | 1852.5 | 60.8 | 4.5 | 425.0 |
| Glouton | 100 % | 180.6 | 163.3 | 95.4 | 0.5 | 37.2 |
| A* | 100 % | 114.2 | 972.7 | 201.6 | 2.7 | 186.9 |
| A* pondéré (w=2) | 100 % | 129.8 | 183.3 | 103.1 | 0.6 | 40.5 |

## Carte 75x75, 25 % de murs (10 cartes)

| Algorithme | Taux de succès | coût | noeuds développés | frontière max | temps (ms) | mémoire (Ko) |
|---|---|---|---|---|---|---|
| BFS | 100 % | 227.6 | 4189.1 | 72.6 | 6.7 | 413.4 |
| DFS | 100 % | 2669.2 | 3383.1 | 1545.2 | 6.7 | 526.0 |
| Dijkstra (UCS) | 100 % | 169.2 | 4188.7 | 91.8 | 11.8 | 780.1 |
| Glouton | 100 % | 278.2 | 234.4 | 145.1 | 0.8 | 61.6 |
| A* | 100 % | 169.2 | 2313.7 | 387.2 | 7.5 | 536.9 |
| A* pondéré (w=2) | 100 % | 193.8 | 236.2 | 148.5 | 0.8 | 59.2 |

## Carte 100x100, 25 % de murs (10 cartes)

| Algorithme | Taux de succès | coût | noeuds développés | frontière max | temps (ms) | mémoire (Ko) |
|---|---|---|---|---|---|---|
| BFS | 100 % | 313.0 | 7439.4 | 94.1 | 11.9 | 778.7 |
| DFS | 100 % | 5039.4 | 5909.5 | 2876.4 | 14.4 | 1326.7 |
| Dijkstra (UCS) | 100 % | 225.8 | 7437.8 | 123.9 | 18.7 | 1731.5 |
| Glouton | 100 % | 372.8 | 300.1 | 201.0 | 1.0 | 77.5 |
| A* | 100 % | 225.8 | 3876.2 | 523.4 | 11.7 | 859.4 |
| A* pondéré (w=2) | 100 % | 263.0 | 323.4 | 198.6 | 1.0 | 79.6 |

## Heuristiques de A* (carte 50x50)

| Voisinage | Algorithme | Heuristique | Noeuds développés | Écart à l'optimal (%) |
|---|---|---|---|---|
| 4 voisins | A* | manhattan | 973 | 0.00 |
| 4 voisins | A* pondéré (w=2) | manhattan | 183 | 13.72 |
| 4 voisins | A* | euclidienne | 1517 | 0.00 |
| 4 voisins | A* pondéré (w=2) | euclidienne | 234 | 3.10 |
| 4 voisins | A* | octile | 1449 | 0.00 |
| 4 voisins | A* pondéré (w=2) | octile | 193 | 4.59 |
| 8 voisins | A* | manhattan | 558 | 1.20 |
| 8 voisins | A* pondéré (w=2) | manhattan | 124 | 13.71 |
| 8 voisins | A* | euclidienne | 1308 | 0.00 |
| 8 voisins | A* pondéré (w=2) | euclidienne | 183 | 6.13 |
| 8 voisins | A* | octile | 1192 | 0.00 |
| 8 voisins | A* pondéré (w=2) | octile | 160 | 6.99 |

## Effet de la densité de murs (carte 50x50, noeuds développés)

| Densité | BFS | Dijkstra (UCS) | Glouton | A* |
|---|---|---|---|---|
| 0% | 2500 | 2500 | 99 | 216 |
| 10% | 2251 | 2250 | 110 | 308 |
| 20% | 1993 | 1992 | 129 | 791 |
| 30% | 1705 | 1689 | 176 | 1118 |
| 35% | 1326 | 1322 | 228 | 1016 |
