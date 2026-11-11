"""
Dhaka Bus Network as a Graph
----------------------------
Nodes  = bus stops / major areas
Edges  = a direct bus link between two stops (weight = approximate distance in km)

Computes:
  1. Connectivity  (connected components + critical stops)
  2. Shortest path (Dijkstra's algorithm)
  3. Spanning tree (Minimum Spanning Tree using Kruskal + Union-Find)

Run:  python dhaka_bus_network.py      (Python 3.8 or newer, no extra libraries)
"""

import heapq                      # priority queue (used by Dijkstra)
import math                       # math.inf = infinity
from collections import deque     # fast queue (used by BFS)


# =====================================================================
# PART 1: DATA STRUCTURES
# =====================================================================

class Graph:
    """Undirected weighted graph stored as an adjacency list."""

    def __init__(self):
        self.names = []       # stop id -> stop name
        self.id_of = {}       # stop name (lowercase) -> stop id
        self.adj = []         # stop id -> list of (neighbour_id, km)
        self.edges = []       # every link exactly once: (u, v, km), used by Kruskal

    def add_stop(self, name):
        """Adds a stop if it does not exist yet and returns its id."""
        key = name.strip().lower()
        if key in self.id_of:
            return self.id_of[key]
        stop_id = len(self.names)
        self.names.append(name.strip())
        self.id_of[key] = stop_id
        self.adj.append([])
        return stop_id

    def add_route(self, a, b, km):
        """Adds a two-way bus link between stops a and b."""
        u = self.add_stop(a)
        v = self.add_stop(b)
        self.adj[u].append((v, km))     # u -> v
        self.adj[v].append((u, km))     # v -> u (buses run both ways)
        self.edges.append((u, v, km))   # stored once for Kruskal

    def size(self):
        return len(self.names)

    def get_id(self, name):
        """Returns the id of a stop name, or -1 if unknown (case-insensitive)."""
        return self.id_of.get(name.strip().lower(), -1)


# =====================================================================
# PART 2: BUILD THE DHAKA NETWORK
# =====================================================================

def build_dhaka_network():
    """
    NOTE: distances are rough estimates for demonstration.
    For a real submission, replace them with measured values
    (Google Maps, BRTA / DTCA route data, or your own survey).
    """
    g = Graph()

    # --- North: Uttara, Airport, Khilkhet, Kuril ---
    g.add_route("Uttara", "Airport", 5.0)
    g.add_route("Airport", "Khilkhet", 2.0)
    g.add_route("Airport", "Kuril", 2.5)
    g.add_route("Khilkhet", "Kuril", 2.5)
    g.add_route("Airport", "Banani", 4.0)

    # --- North-east: Bashundhara, Badda, Gulshan, Banani ---
    g.add_route("Kuril", "Bashundhara", 1.5)
    g.add_route("Kuril", "Badda", 3.5)
    g.add_route("Bashundhara", "Badda", 3.0)
    g.add_route("Badda", "Gulshan 1", 3.0)
    g.add_route("Badda", "Rampura", 3.5)
    g.add_route("Gulshan 1", "Gulshan 2", 1.5)
    g.add_route("Gulshan 2", "Banani", 2.0)
    g.add_route("Banani", "Mohakhali", 1.5)
    g.add_route("Gulshan 1", "Mohakhali", 3.0)

    # --- Central-north: Tejgaon, Farmgate, Karwan Bazar, Rampura, Malibagh ---
    g.add_route("Mohakhali", "Tejgaon", 1.5)
    g.add_route("Tejgaon", "Farmgate", 2.0)
    g.add_route("Farmgate", "Karwan Bazar", 1.0)
    g.add_route("Rampura", "Malibagh", 2.0)
    g.add_route("Malibagh", "Karwan Bazar", 4.0)
    g.add_route("Malibagh", "Kamalapur", 3.0)

    # --- North-west: Mirpur, Agargaon, Shyamoli ---
    g.add_route("Farmgate", "Agargaon", 2.0)
    g.add_route("Agargaon", "Shyamoli", 1.5)
    g.add_route("Agargaon", "Mirpur 10", 4.5)
    g.add_route("Mirpur 10", "Mirpur 1", 2.5)
    g.add_route("Mirpur 1", "Shyamoli", 4.0)
    g.add_route("Mirpur 10", "Mirpur 14", 2.5)
    g.add_route("Mirpur 10", "Uttara", 9.0)

    # --- West / south-west: Mohammadpur, Asad Gate, Dhanmondi, New Market ---
    g.add_route("Shyamoli", "Asad Gate", 1.5)
    g.add_route("Asad Gate", "Mohammadpur", 1.5)
    g.add_route("Asad Gate", "Dhanmondi", 3.0)
    g.add_route("Mohammadpur", "Dhanmondi", 2.5)
    g.add_route("Dhanmondi", "Farmgate", 3.0)
    g.add_route("Dhanmondi", "New Market", 1.5)

    # --- Old Dhaka / Motijheel: Shahbag, Paltan, Gulistan, Sadarghat, Jatrabari ---
    g.add_route("New Market", "Shahbag", 2.5)
    g.add_route("New Market", "Gulistan", 2.5)
    g.add_route("Shahbag", "Karwan Bazar", 2.5)
    g.add_route("Shahbag", "Paltan", 1.5)
    g.add_route("Paltan", "Motijheel", 1.0)
    g.add_route("Paltan", "Gulistan", 1.0)
    g.add_route("Motijheel", "Kamalapur", 1.5)
    g.add_route("Motijheel", "Jatrabari", 3.5)
    g.add_route("Kamalapur", "Jatrabari", 3.0)
    g.add_route("Gulistan", "Sadarghat", 2.5)
    g.add_route("Gulistan", "Jatrabari", 3.5)
    g.add_route("Sadarghat", "Jatrabari", 4.0)

    return g


# =====================================================================
# PART 3: CONNECTIVITY
# =====================================================================

def find_components(g, removed=-1):
    """
    Labels every stop with a component number using BFS.
    'removed' is a stop to pretend does not exist (-1 = remove nothing).
    Stops in the same component get the same label; the removed stop keeps -1.
    """
    n = g.size()
    comp = [-1] * n                  # -1 means "not visited yet"
    count = 0                        # number of components found so far

    for start in range(n):
        if start == removed or comp[start] != -1:
            continue                 # skip removed / already visited stops

        queue = deque([start])
        comp[start] = count          # start a new component

        while queue:
            u = queue.popleft()
            for v, _km in g.adj[u]:
                if v == removed or comp[v] != -1:
                    continue
                comp[v] = count      # same component as u
                queue.append(v)

        count += 1                   # finished one full component

    return comp


def count_components(comp):
    """Number of components = highest label + 1."""
    return max(comp, default=-1) + 1


# =====================================================================
# PART 4: SHORTEST PATH (Dijkstra)
# =====================================================================

def dijkstra(g, src, dst):
    """Returns (distance, path_of_ids), or None if dst cannot be reached from src."""
    n = g.size()
    dist = [math.inf] * n            # everything unreachable at first
    prev = [-1] * n                  # -1 = no previous stop yet

    dist[src] = 0.0
    pq = [(0.0, src)]                # priority queue of (distance, stop id)

    while pq:
        d, u = heapq.heappop(pq)     # closest unprocessed stop

        if d > dist[u]:
            continue                 # outdated entry, a better one was already processed
        if u == dst:
            break                    # shortest distance to destination is final

        for v, km in g.adj[u]:
            new_dist = d + km
            if new_dist < dist[v]:   # found a shorter way to v
                dist[v] = new_dist
                prev[v] = u
                heapq.heappush(pq, (new_dist, v))

    if dist[dst] == math.inf:
        return None                  # not reachable

    # Rebuild the path by walking backwards from dst to src
    path = []
    at = dst
    while at != -1:
        path.append(at)
        at = prev[at]
    path.reverse()
    return dist[dst], path


# =====================================================================
# PART 5: SPANNING TREE (Kruskal + Union-Find)
# =====================================================================

class DSU:
    """Union-Find (Disjoint Set Union): tells us if two stops are already connected."""

    def __init__(self, n):
        self.parent = list(range(n))   # every stop starts as its own group
        self.rank = [0] * n

    def find(self, x):
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])   # path compression
        return self.parent[x]

    def union(self, a, b):
        """Merges the groups of a and b. Returns False if they were already in the same group."""
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False                                 # adding this edge would make a cycle
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra                              # make ra the taller tree
        self.parent[rb] = ra                             # attach smaller tree under larger
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        return True


def kruskal_mst(g):
    """Returns the edges of a minimum spanning tree (a forest if the graph is disconnected)."""
    sorted_edges = sorted(g.edges, key=lambda e: e[2])   # cheapest edges first
    dsu = DSU(g.size())
    tree = []
    for u, v, km in sorted_edges:
        if dsu.union(u, v):                              # keep only edges that do not form a cycle
            tree.append((u, v, km))
    return tree


# =====================================================================
# PART 6: REPORTING (printing the results)
# =====================================================================

def print_overview(g):
    print("==================== NETWORK OVERVIEW ====================")
    print(f"Stops (vertices): {g.size()}")
    print(f"Bus links (edges): {len(g.edges)}")

    # Sort stops by number of direct links (degree) to find the busiest hubs
    ids = sorted(range(g.size()), key=lambda i: len(g.adj[i]), reverse=True)

    print("Top 5 hub stops (most direct links):")
    for i in ids[:5]:
        print(f"  {g.names[i]} -> {len(g.adj[i])} links")
    print()


def print_connectivity(g):
    print("==================== CONNECTIVITY ====================")
    count = count_components(find_components(g))
    print(f"Connected components: {count}")
    if count == 1:
        print("The network is CONNECTED: you can travel between any two stops.")
    else:
        print("The network is NOT connected: some stops are cut off from others.")
    print()

    # Critical stops: removing them splits the network further
    print("Critical stops (if closed, the network splits):")
    found_any = False
    for v in range(g.size()):
        after = count_components(find_components(g, removed=v))
        if after > count:
            found_any = True
            print(f"  {g.names[v]} -> network would split into {after} parts")
    if not found_any:
        print("  None.")
    print()


def print_path(g, start, end):
    src = g.get_id(start)
    dst = g.get_id(end)
    if src == -1 or dst == -1:
        print("  Unknown stop name. Check the spelling.")
        return

    result = dijkstra(g, src, dst)
    if result is None:
        print(f"  No route exists between {g.names[src]} and {g.names[dst]}")
        return

    distance, path = result
    route_text = " -> ".join(g.names[i] for i in path)
    print(f"  {route_text}")
    print(f"  Total distance: {distance:.1f} km, stops passed: {len(path)}")


def print_mst(g):
    print("==================== MINIMUM SPANNING TREE ====================")
    tree = kruskal_mst(g)
    total = 0.0
    for u, v, km in tree:
        print(f"  {g.names[u]:<14} -- {g.names[v]:<14} {km:.1f} km")
        total += km

    whole_network = sum(km for _u, _v, km in g.edges)
    print(f"Edges in tree: {len(tree)} (a tree on {g.size()} stops needs exactly {g.size() - 1})")
    print(f"Total length of tree: {total:.1f} km (whole network: {whole_network:.1f} km)")
    print("Meaning: these are the links that keep every stop reachable with the least total road length.")
    print()


# =====================================================================
# PART 7: MAIN
# =====================================================================

def main():
    g = build_dhaka_network()

    print_overview(g)
    print_connectivity(g)

    print("==================== SHORTEST PATH (examples) ====================")
    print_path(g, "Uttara", "Motijheel")
    print_path(g, "Mirpur 1", "Sadarghat")
    print_path(g, "Bashundhara", "Dhanmondi")
    print()

    print_mst(g)

    # Interactive mode
    print("==================== TRY YOUR OWN ROUTE ====================")
    print("Type stop names (example: Uttara). Press Enter on an empty line to quit.")
    while True:
        try:
            start = input("From: ")
            if not start.strip():
                break
            end = input("To:   ")
            if not end.strip():
                break
        except EOFError:                 # input ended (e.g. no keyboard input available)
            break
        print_path(g, start, end)
        print()
    print("Goodbye!")


if __name__ == "__main__":
    main()
