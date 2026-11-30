
import pytest

from main import Graph


def build_graph(vertices, edges):
    """Build an undirected graph from an edge list."""
    adj_dict = {v: set() for v in vertices}

    for u, v in edges:
        adj_dict[u].add(v)
        adj_dict[v].add(u)

    return Graph(vertices, adj_dict)


def assert_valid_cycle(graph, cycle):
    """Check that the returned vertices form a simple cycle."""
    assert cycle is not None
    assert len(cycle) >= 3
    assert len(cycle) == len(set(cycle))

    # Check every edge, including the closing edge.
    for u, v in zip(cycle, cycle[1:] + cycle[:1]):
        assert v in graph.get_adj_vertices(u)


def test_tree_has_no_cycle():
    graph = build_graph(
        vertices={1, 2, 3, 4},
        edges=[(1, 2), (1, 3), (3, 4)]
    )

    assert graph.cycle_searcher() is None


def test_single_edge_has_no_cycle():
    graph = build_graph(
        vertices={1, 2},
        edges=[(1, 2)]
    )

    assert graph.cycle_searcher() is None


def test_triangle_has_cycle():
    graph = build_graph(
        vertices={1, 2, 3},
        edges=[(1, 2), (2, 3), (3, 1)]
    )

    cycle = graph.cycle_searcher()
    assert_valid_cycle(graph, cycle)


def test_square_has_cycle():
    graph = build_graph(
        vertices={1, 2, 3, 4},
        edges=[(1, 2), (2, 3), (3, 4), (4, 1)]
    )

    cycle = graph.cycle_searcher()
    assert_valid_cycle(graph, cycle)


def test_cycle_in_disconnected_component():
    graph = build_graph(
        vertices={1, 2, 3, 4, 5, 6},
        edges=[
            (1, 2),
            (2, 3),
            (4, 5),
            (5, 6),
            (6, 4)
        ]
    )

    cycle = graph.cycle_searcher()
    assert_valid_cycle(graph, cycle)


def test_disconnected_acyclic_graph():
    graph = build_graph(
        vertices={1, 2, 3, 4, 5},
        edges=[(1, 2), (2, 3), (4, 5)]
    )

    assert graph.cycle_searcher() is None


def test_isolated_vertices():
    graph = build_graph(
        vertices={1, 2, 3},
        edges=[]
    )

    assert graph.cycle_searcher() is None
