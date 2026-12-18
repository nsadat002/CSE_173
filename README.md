# Dhaka Bus Network as a Graph

A Python project that models part of Dhaka's bus network as a weighted, undirected graph and analyses it with classic graph algorithms.

- **Vertices (nodes):** bus stops / major areas (Uttara, Farmgate, Motijheel, ...)
- **Edges:** a direct bus link between two stops
- **Weights:** approximate distance between the two stops, in km

## What the project does

| Task | Algorithm | Question it answers |
|---|---|---|
| Connectivity | BFS (Breadth-First Search) | Can you travel between any two stops? Which stops are critical (if closed, the network splits)? |
| Shortest path | Dijkstra's algorithm (min-heap) | What is the shortest route between two stops, and how long is it? |
| Spanning tree | Kruskal's algorithm + Union-Find | What is the smallest set of links that keeps every stop reachable with the least total road length? |

It also prints a network overview (number of stops and links, and the top 5 hub stops by number of direct links) and has an interactive mode where you can type any two stops and get the shortest route.

## How to run

1. Install Python 3.8 or newer.
2. No extra libraries are needed (see `requirements.txt`).
3. From the project folder, run:

```bash
python main.py
```

The program loads the network from `data/dhaka_routes.csv`, then prints the overview, connectivity report, three example shortest paths and the minimum spanning tree. After that it enters interactive mode:

```
From: Uttara
To:   Motijheel
```

Stop names are case-insensitive. Press Enter on an empty line to quit.

## Repository structure

```
.
├── main.py                  # main code file: loads data, runs everything, prints results
├── README.md                # this file
├── requirements.txt         # tools / libraries needed
├── data/
│   └── dhaka_routes.csv     # dataset: one bus link per row (stop_a, stop_b, km)
├── support/
│   ├── __init__.py
│   ├── graph.py             # Graph class + CSV loader
│   └── algorithms.py        # BFS, Dijkstra, Union-Find (DSU), Kruskal
└── others/                  # presentations, reports and demo video
```

### The dataset (`data/dhaka_routes.csv`)

Each row is one two-way bus link:

```
stop_a,stop_b,km
Uttara,Airport,5.0
```

Lines starting with `#` are comments. To add a new link or fix a distance, just edit this file; no code change is needed. The loader reports a clear error (with the row number) if a row is empty or the distance is not a positive number.

### Code overview

| File | Contents |
|---|---|
| `main.py` | Loads the CSV, prints the overview, connectivity report, example paths, spanning tree, and runs the interactive route finder |
| `support/graph.py` | `Graph` class (adjacency list for BFS and Dijkstra, edge list for Kruskal) and `load_graph_from_csv()` |
| `support/algorithms.py` | `find_components()`, `count_components()`, `find_critical_stops()` (BFS), `dijkstra()`, `DSU` class (path compression + union by rank), `kruskal_mst()` |

### `others/` folder

Place the final presentation (PPTX), final report (PDF), update presentation (PPTX), update report (PDF) and the one-minute demo video here.

## Complexity

- BFS (one run): O(V + E)
- Critical stop search (BFS once per stop): O(V x (V + E))
- Dijkstra: O(E log V)
- Kruskal: O(E log E)

## Limitations

- The distances are **approximate estimates**, not surveyed values. For accurate results, replace them in `data/dhaka_routes.csv` with measured data (for example from Google Maps or BRTA / DTCA route data).
- The graph covers only major areas of Dhaka, not every bus stop.
- Distances are treated as the same in both directions, and travel time, traffic and bus frequency are not considered.

## Group members

- Sk Nazmus Sadat ( ID: 2322614642 )
- Name 2 (ID)
- Name 3 (ID)

## Course

Course name and code: _add here_
