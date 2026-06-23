"""Tests for the Graph Theory (Dijkstra, Floyd-Warshall) module."""

import math

import pytest

from algorithms.graph_theory import (
    dijkstra,
    floyd_reconstruct_path,
    floyd_warshall,
    reconstruct_path,
)


INF = float("inf")


class TestDijkstra:
    """Tests for dijkstra."""

    def test_simple_chain(self):
        # 0 -> 1 -> 2
        edges = [(0, 1, 1.0), (1, 2, 2.0)]
        dist, prev = dijkstra(3, edges, 0)
        assert dist == [0.0, 1.0, 3.0]

    def test_shortest_path_choice(self):
        # 0->1 (10), 0->2 (1), 2->1 (1)  →  shortest 0->1 is via 2
        edges = [(0, 1, 10.0), (0, 2, 1.0), (2, 1, 1.0)]
        dist, prev = dijkstra(3, edges, 0)
        assert dist[1] == pytest.approx(2.0)
        assert prev[1] == 2

    def test_unreachable_vertex(self):
        edges = [(0, 1, 1.0)]
        dist, prev = dijkstra(3, edges, 0)
        assert dist[2] == INF

    def test_source_distance_zero(self):
        edges = [(0, 1, 5.0)]
        dist, _ = dijkstra(2, edges, 0)
        assert dist[0] == 0.0

    def test_single_vertex(self):
        dist, prev = dijkstra(1, [], 0)
        assert dist == [0.0]
        assert prev == [None]

    def test_negative_weight_raises(self):
        with pytest.raises(ValueError, match="negative"):
            dijkstra(2, [(0, 1, -1.0)], 0)

    def test_invalid_source_raises(self):
        with pytest.raises(ValueError, match="source"):
            dijkstra(3, [], 5)

    def test_diamond_graph(self):
        #   0 -> 1 (1)
        #   0 -> 2 (4)
        #   1 -> 2 (2)
        #   1 -> 3 (6)
        #   2 -> 3 (3)
        edges = [(0, 1, 1), (0, 2, 4), (1, 2, 2), (1, 3, 6), (2, 3, 3)]
        dist, prev = dijkstra(4, edges, 0)
        assert dist == [0.0, 1.0, 3.0, 6.0]

    def test_parallel_edges(self):
        edges = [(0, 1, 5.0), (0, 1, 3.0)]
        dist, _ = dijkstra(2, edges, 0)
        assert dist[1] == pytest.approx(3.0)


class TestReconstructPath:
    """Tests for reconstruct_path."""

    def test_simple_path(self):
        _, prev = dijkstra(3, [(0, 1, 1), (1, 2, 1)], 0)
        path = reconstruct_path(prev, 2)
        assert path == [0, 1, 2]

    def test_source_path(self):
        _, prev = dijkstra(3, [(0, 1, 1)], 0)
        path = reconstruct_path(prev, 0)
        assert path == [0]

    def test_direct_edge(self):
        _, prev = dijkstra(2, [(0, 1, 1)], 0)
        path = reconstruct_path(prev, 1)
        assert path == [0, 1]


class TestFloydWarshall:
    """Tests for floyd_warshall."""

    def test_simple_triangle(self):
        edges = [(0, 1, 1), (1, 2, 2), (0, 2, 10)]
        dist, nxt = floyd_warshall(3, edges)
        assert dist[0][2] == pytest.approx(3.0)  # 0->1->2

    def test_no_path(self):
        edges = [(0, 1, 1)]
        dist, _ = floyd_warshall(3, edges)
        assert dist[1][0] == INF

    def test_self_distance_zero(self):
        dist, _ = floyd_warshall(3, [(0, 1, 1), (1, 2, 1)])
        for i in range(3):
            assert dist[i][i] == 0.0

    def test_direct_edge_preserved(self):
        edges = [(0, 1, 5), (1, 2, 3)]
        dist, _ = floyd_warshall(3, edges)
        assert dist[0][1] == pytest.approx(5.0)

    def test_negative_weight(self):
        """Floyd supports negative weights (no negative cycles here)."""
        edges = [(0, 1, 4), (1, 2, -2), (0, 2, 3)]
        dist, _ = floyd_warshall(3, edges)
        assert dist[0][2] == pytest.approx(2.0)  # 0->1->2 = 4 + (-2) = 2

    def test_single_vertex(self):
        dist, nxt = floyd_warshall(1, [])
        assert dist == [[0.0]]

    def test_complete_graph(self):
        # K3 with equal weights
        edges = [(0, 1, 1), (1, 0, 1), (1, 2, 1), (2, 1, 1), (0, 2, 1), (2, 0, 1)]
        dist, _ = floyd_warshall(3, edges)
        for i in range(3):
            for j in range(3):
                if i == j:
                    assert dist[i][j] == 0
                else:
                    assert dist[i][j] == 1


class TestFloydReconstructPath:
    """Tests for floyd_reconstruct_path."""

    def test_direct_path(self):
        _, nxt = floyd_warshall(3, [(0, 1, 1), (1, 2, 1)])
        path = floyd_reconstruct_path(nxt, 0, 2)
        assert path == [0, 1, 2]

    def test_no_path_returns_empty(self):
        _, nxt = floyd_warshall(3, [(0, 1, 1)])
        path = floyd_reconstruct_path(nxt, 2, 0)
        assert path == []

    def test_same_vertex(self):
        _, nxt = floyd_warshall(2, [(0, 1, 1)])
        path = floyd_reconstruct_path(nxt, 0, 0)
        # nxt[0][0] is None, so empty path
        assert path == []

    def test_shortcut_path(self):
        edges = [(0, 1, 1), (1, 2, 1), (0, 2, 10)]
        _, nxt = floyd_warshall(3, edges)
        path = floyd_reconstruct_path(nxt, 0, 2)
        assert path == [0, 1, 2]
