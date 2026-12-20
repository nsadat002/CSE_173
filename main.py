"""
Nodes  = bus stops or major areas
Edges  = a direct bus link between two stops and here weight = approximate distance in km

Computes:
  1. Connectivity  (connected components + critical stops)
  2. Shortest path (Dijkstra's algorithm)
  3. Spanning tree (Minimum Spanning Tree using Kruskal + Union-Find)

"""

import sys
import difflib
from pathlib import Path

from support.graph import load_graph_from_csv
from support.algorithms import (
    find_components,
    count_components,
    find_critical_stops,
    dijkstra,
    kruskal_mst,
)

# The CSV is found relative to this file, so the program works from any folder.
DATA_FILE = Path(__file__).resolve().parent / "data" / "dhaka_routes.csv"


# =====================================================================
# REPORTING (printing the results)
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
    critical = find_critical_stops(g)
    if not critical:
        print("  None.")
    for v, parts in critical:
        print(f"  {g.names[v]} -> network would split into {parts} parts")
    print()


def print_path(g, start, end):
    src = g.get_id(start)
    dst = g.get_id(end)
    if src == -1 or dst == -1:
        print("  Unknown stop name. Kindly check the spelling.")
        for typed in (start, end):
            if g.get_id(typed) == -1:
                close = difflib.get_close_matches(typed.strip().title(), g.names, n=3)
                if close:
                    print(f"  Did you mean: {', '.join(close)}?")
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


def print_statistics(g):
    print("==================== NETWORK STATISTICS ====================")
    n = g.size()
    total = 0.0                  # sum of all shortest distances
    pairs = 0                    # number of stop pairs counted
    longest = 0.0                # the biggest shortest distance (the diameter)
    longest_pairs = []           # which pairs have that distance
    farthest = [0.0] * n         # for each stop, its farthest stop

    for a in range(n):
        for b in range(a + 1, n):            # b > a so each pair is counted once
            result = dijkstra(g, a, b)
            if result is None:
                continue                     # no route between them
            distance, _path = result
            total += distance
            pairs += 1
            farthest[a] = max(farthest[a], distance)
            farthest[b] = max(farthest[b], distance)
            if distance > longest:
                longest = distance
                longest_pairs = [(a, b)]
            elif distance == longest:
                longest_pairs.append((a, b))

    print(f"Stop pairs checked: {pairs}")
    print(f"Average shortest distance: {total / pairs:.2f} km")
    print(f"Network diameter: {longest:.1f} km")
    for a, b in longest_pairs:
        print(f"  {g.names[a]} to {g.names[b]}")

    center = min(range(n), key=lambda i: farthest[i])
    print(f"Most central stop: {g.names[center]} (farthest stop is {farthest[center]:.1f} km away)")
    print()


def print_stops(g):
    print("Available stops:")
    for name in sorted(g.names):
        print(f"  {name}")
    print()

# =====================================================================
# MAIN
# =====================================================================


def main():
    try:
        g = load_graph_from_csv(DATA_FILE)
    except FileNotFoundError:
        print(f"Error: data file not found: {DATA_FILE}")
        sys.exit(1)
    except ValueError as err:
        print(f"Error in data file: {err}")
        sys.exit(1)

    print_overview(g)
    print_connectivity(g)

    print("==================== EXAMPLE ROUTES ====================")
    examples = [
        ("Uttara", "Motijheel"),
        ("Mirpur 1", "Sadarghat"),
        ("Bashundhara", "Dhanmondi"),
    ]
    for start, end in examples:
        print(f"{start} to {end}:")
        print_path(g, start, end)
        print()
      
    print_mst(g)
    print_statistics(g)
  
    # Interactive mode
    print_stops(g)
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
