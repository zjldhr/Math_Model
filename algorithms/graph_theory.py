"""Graph Theory algorithms – Dijkstra & Floyd-Warshall.

Port of the C++ implementations in GraphTheory(图)/.
"""

import heapq
import math
from typing import Dict, List, Optional, Tuple


INF = float("inf")


# ---------- Dijkstra ----------


def dijkstra(
    num_vertices: int,
    edges: List[Tuple[int, int, float]],
    source: int,
) -> Tuple[List[float], List[Optional[int]]]:
    """Compute shortest paths from *source* using Dijkstra's algorithm.

    Parameters
    ----------
    num_vertices : int
        Number of vertices (labelled 0 … num_vertices-1).
    edges : list of (u, v, w)
        Directed edges with non-negative weight *w*.
    source : int
        Source vertex.

    Returns
    -------
    dist : list[float]
        dist[v] is the shortest distance from *source* to *v*
        (INF if unreachable).
    prev : list[int | None]
        prev[v] is the predecessor of *v* on the shortest path
        (None for *source* and unreachable vertices).
    """
    if source < 0 or source >= num_vertices:
        raise ValueError("source must be in [0, num_vertices)")
    for u, v, w in edges:
        if w < 0:
            raise ValueError("Dijkstra does not support negative weights")

    adj: List[List[Tuple[int, float]]] = [[] for _ in range(num_vertices)]
    for u, v, w in edges:
        adj[u].append((v, w))

    dist = [INF] * num_vertices
    prev: List[Optional[int]] = [None] * num_vertices
    dist[source] = 0.0

    # Min-heap: (distance, vertex)
    heap: List[Tuple[float, int]] = [(0.0, source)]

    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                prev[v] = u
                heapq.heappush(heap, (nd, v))

    return dist, prev


def reconstruct_path(prev: List[Optional[int]], target: int) -> List[int]:
    """Reconstruct the shortest path from the *prev* array.

    Returns an empty list if *target* is unreachable.
    """
    if prev[target] is None and target != 0:
        # Check if target is unreachable (not the source with prev=None)
        path: List[int] = []
        node: Optional[int] = target
        visited = set()
        while node is not None:
            if node in visited:
                return []
            visited.add(node)
            path.append(node)
            node = prev[node]
        path.reverse()
        if not path:
            return []
        return path
    path = []
    node = target
    visited = set()
    while node is not None:
        if node in visited:
            return []
        visited.add(node)
        path.append(node)
        node = prev[node]
    path.reverse()
    return path


# ---------- Floyd-Warshall ----------


def floyd_warshall(
    num_vertices: int,
    edges: List[Tuple[int, int, float]],
) -> Tuple[List[List[float]], List[List[Optional[int]]]]:
    """Compute all-pairs shortest paths using Floyd-Warshall.

    Parameters
    ----------
    num_vertices : int
        Number of vertices (labelled 0 … num_vertices-1).
    edges : list of (u, v, w)
        Directed edges with weight *w* (negative weights allowed,
        but no negative cycles).

    Returns
    -------
    dist : list[list[float]]
        dist[i][j] is the shortest distance from *i* to *j*.
    nxt : list[list[int | None]]
        nxt[i][j] is the next vertex after *i* on the shortest
        path from *i* to *j* (None if no path).
    """
    n = num_vertices
    dist = [[INF] * n for _ in range(n)]
    nxt: List[List[Optional[int]]] = [[None] * n for _ in range(n)]

    for i in range(n):
        dist[i][i] = 0.0

    for u, v, w in edges:
        if dist[u][v] > w:
            dist[u][v] = w
            nxt[u][v] = v

    for k in range(n):
        for i in range(n):
            if dist[i][k] == INF:
                continue
            for j in range(n):
                if dist[k][j] == INF:
                    continue
                new_dist = dist[i][k] + dist[k][j]
                if new_dist < dist[i][j]:
                    dist[i][j] = new_dist
                    nxt[i][j] = nxt[i][k]

    return dist, nxt


def floyd_reconstruct_path(
    nxt: List[List[Optional[int]]], source: int, target: int
) -> List[int]:
    """Reconstruct the shortest path from the Floyd *nxt* matrix."""
    if nxt[source][target] is None:
        return []
    path = [source]
    cur = source
    while cur != target:
        cur = nxt[cur][target]
        if cur is None:
            return []
        path.append(cur)
    return path
