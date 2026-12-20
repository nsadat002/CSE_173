# Dhaka Bus Network as a Graph

## Group members

- Sk Nazmus Sadat ( ID: 2322614642 )
- Tahnima Islam Neha ( ID: 2322564042 )
- Zoheb Siddique ( ID: 2323739642 )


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

It also prints:

- a network overview (number of stops and links, and the top 5 hub stops by number of direct links)
- three example shortest routes (Uttara to Motijheel, Mirpur 1 to Sadarghat, Bashundhara to Dhanmondi)
- network statistics: average shortest distance over all stop pairs, network diameter and the most central stop
- the list of available stops

Then it starts an interactive mode where you can type any two stops and get the shortest route. If you misspell a stop, the program suggests the closest matching names ("Did you mean: Farmgate?").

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

## Running the tests

From the project folder, run:

```bash
python -m support.test_algorithms
```

If everything is correct, it prints `PASSED` for each test and then `All tests passed!`.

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
│   └── test_algorithms.py   # unit tests for the algorithms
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
| `main.py` | Loads the CSV, prints the overview, connectivity report, example routes, spanning tree and network statistics (average distance, diameter, most central stop), then runs the interactive route finder with a stop list and "Did you mean" suggestions for misspelled stops |
| `support/graph.py` | `Graph` class (adjacency list for BFS and Dijkstra, edge list for Kruskal) and `load_graph_from_csv()` |
| `support/algorithms.py` | `find_components()`, `count_components()`, `find_critical_stops()` (BFS), `dijkstra()`, `DSU` class (path compression + union by rank), `kruskal_mst()` |
| `support/test_algorithms.py` | Tests for BFS, Dijkstra and Kruskal on a small hand-checked graph, including edge cases (same stop, unreachable stop, disconnected graph) |

### `others/` folder

The final presentation (PPTX), final report (PDF), update presentation (PPTX), update report (PDF) and the one-minute demo video here.

## Complexity

- BFS (one run): O(V + E)
- Critical stop search (BFS once per stop): O(V x (V + E))
- Dijkstra: O(E log V)
- Kruskal: O(E log E)

## Limitations

- The distances are **approximate estimates**, not surveyed values. For accurate results, replace them in `data/dhaka_routes.csv` with measured data (for example from Google Maps or BRTA / DTCA route data).
- The graph covers only major areas of Dhaka, not every bus stop.
- Distances are treated as the same in both directions, and travel time, traffic and bus frequency are not considered.

## Example output

```
Uttara to Motijheel:
  Uttara -> Airport -> Banani -> ... -> Motijheel
  Total distance: 20.0 km, stops passed: 10
```
<img width="1460" height="408" alt="image" src="https://github.com/user-attachments/assets/ccbf4972-2ed2-45f6-94df-aa9983dff91b" />

