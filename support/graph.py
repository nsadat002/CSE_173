"""
The Graph data structure and the function that fills it from a CSV file.

Nodes  = bus stops or major areas
Edges  = a direct bus link between two stops. Here weight = distance in km. Those are not real data. We assumed it
"""

import csv


class Graph:
    """Undirected weighted graph stored as an adjacency list."""

    def __init__(self):
        self.names = []       # stop id -> stop name
        self.id_of = {}       # stop name (lowercase) -> stop id
        self.adj = []         # stop id -> list of (neighbour_id, km)
        self.edges = []       # every link exactly once: (u, v, km), used by Kruskal

    def add_stop(self, name):
        """ it adds a stop if it does not exist yet and returns its id."""
        key = name.strip().lower()
        if key in self.id_of:
            return self.id_of[key]
        stop_id = len(self.names)
        self.names.append(name.strip())
        self.id_of[key] = stop_id
        self.adj.append([])
        return stop_id

    def add_route(self, a, b, km):
        """it adds a two way bus link between stops a and b. caz we are designing a undirected graph"""
        u = self.add_stop(a)
        v = self.add_stop(b)
        self.adj[u].append((v, km))     # u -> v
        self.adj[v].append((u, km))     # v -> u  caaz buses run both ways
        self.edges.append((u, v, km))   # stored once for Kruskal

    def size(self):
        return len(self.names)

    def get_id(self, name):
        """Returns the id of a stop name, or -1 if unknown (case-insensitive)."""
        return self.id_of.get(name.strip().lower(), -1)


def load_graph_from_csv(path):
    """
    Reads a CSV file with the columns. It will rad like stop_a, stop_b, km
    and returns a Graph.

    - Lines starting with '#' and blank lines are ignored.
    - Raises FileNotFoundError if the file does not exist.
    - Raises ValueError if a row is wrong.
    """
    g = Graph()

    with open(path, newline="", encoding="utf-8") as f:
        #It will keep only real data lines. It will skip comments and blank lines.
        lines = [line for line in f if line.strip() and not line.lstrip().startswith("#")]

    reader = csv.DictReader(lines)
    required = {"stop_a", "stop_b", "km"}
    if reader.fieldnames is None or not required.issubset(reader.fieldnames):
        raise ValueError(f"CSV header must contain the columns: {', '.join(sorted(required))}")

    for row_number, row in enumerate(reader, start=1):
        a = (row["stop_a"] or "").strip()
        b = (row["stop_b"] or "").strip()
        if not a or not b:
            raise ValueError(f"Data row {row_number}: a stop name is empty")

        try:
            km = float(row["km"])
        except (TypeError, ValueError):
            raise ValueError(f"Data row {row_number}: distance '{row['km']}' is not a number")
        if km <= 0:
            # Dijkstra needs non negative weights. zero or negative distances make no sense here
            raise ValueError(f"Data row {row_number}: distance must be greater than 0")

        g.add_route(a, b, km)

    return g
