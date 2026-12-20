"""
Simple tests for the graph algorithms.
Run from the project folder with:  python -m support.test_algorithms
"""

from support.graph import Graph
from support.algorithms import (
    find_components,
    count_components,
    find_critical_stops,
    dijkstra,
    kruskal_mst,
)


def make_small_graph():
    """
    A tiny network we can check by hand:

        A --1-- B --2-- C --1-- D        E (alone, no links)
         \\_____5______/

    Stop ids are given in the order they are first added: A=0, B=1, C=2, D=3, E=4
    """
    g = Graph()
    g.add_route("A", "B", 1)
    g.add_route("B", "C", 2)
    g.add_route("A", "C", 5)
    g.add_route("C", "D", 1)
    g.add_stop("E")          # a stop with no bus link
    return g


def test_stop_lookup():
    g = make_small_graph()
    assert g.get_id("A") == 0
    assert g.get_id("a") == 0        # names are not case sensitive
    assert g.get_id("Mars") == -1    # unknown stop gives -1


def test_dijkstra_shortest_path():
    g = make_small_graph()
    distance, path = dijkstra(g, 0, 3)       # A to D
    # A-B-C-D = 1 + 2 + 1 = 4, which beats A-C-D = 5 + 1 = 6
    assert distance == 4.0
    assert path == [0, 1, 2, 3]


def test_dijkstra_same_stop():
    g = make_small_graph()
    distance, path = dijkstra(g, 2, 2)       # C to C
    assert distance == 0.0
    assert path == [2]


def test_dijkstra_no_route():
    g = make_small_graph()
    assert dijkstra(g, 0, 4) is None         # E cannot be reached from A


def test_components():
    g = make_small_graph()
    comp = find_components(g)
    assert count_components(comp) == 2       # {A,B,C,D} and {E}


def test_critical_stops():
    g = Graph()                              # a straight line: A - B - C - D
    g.add_route("A", "B", 1)
    g.add_route("B", "C", 1)
    g.add_route("C", "D", 1)
    critical = find_critical_stops(g)
    # closing B or C cuts the line into 2 parts; closing A or D does not
    assert critical == [(1, 2), (2, 2)]


def test_kruskal_mst():
    g = make_small_graph()
    tree = kruskal_mst(g)
    total = sum(km for _u, _v, km in tree)
    assert len(tree) == 3                    # 4 connected stops need 3 links
    assert total == 4.0                      # links of 1 + 1 + 2 (the 5 km link is skipped)


if __name__ == "__main__":
    tests = [
        test_stop_lookup,
        test_dijkstra_shortest_path,
        test_dijkstra_same_stop,
        test_dijkstra_no_route,
        test_components,
        test_critical_stops,
        test_kruskal_mst,
    ]
    for test in tests:
        test()
        print("PASSED:", test.__name__)
    print("All tests passed!")
