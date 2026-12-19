"""
The three graph algorithms used by the project:

  1. Connectivity   -> BFS (connected components, critical stops)
  2. Shortest path  -> Dijkstra's algorithm
  3. Spanning tree  -> Kruskal's algorithm + Union-Find (DSU)
"""

import heapq                      # priority queue. i need it for Dijkstra as it use min heap
import math                       # math.inf = infinity
from collections import deque     # fast queue (used by BFS)


# =====================================================================
# 1. CONNECTIVITY (BFS)
# =====================================================================

def find_components(g, removed=-1):
    """
    Labels every stop with a component number using BFS.
    'removed' is a stop to pretend does not exist. Here -1 = remove nothing.
    Stops in the same component get the same label and the removed stop keeps -1.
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


def find_critical_stops(g):
    """
    Returns a list of (stop_id, parts_after_closing) for every stop whose
    closure would split the network into more parts than it has now.
    (In graph theory these are called articulation points.)
    """
    base = count_components(find_components(g))
    critical = []
    for v in range(g.size()):
        after = count_components(find_components(g, removed=v))
        if after > base:
            critical.append((v, after))
    return critical


# =====================================================================
# 2. SHORTEST PATH (Dijkstra)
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
# 3. SPANNING TREE (Kruskal + Union-Find)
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
