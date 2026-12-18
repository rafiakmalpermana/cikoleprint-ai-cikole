"""
Implementasi Algoritma Uniform Cost Search (UCS) dan A* (A-Star)
dengan Fungsi Heuristik Jarak Garis Lurus Haversine.
"""

import heapq
import math
import time


def haversine(node_a: dict, node_b: dict) -> float:
    """Menghitung jarak garis lurus (meter) antara dua koordinat GPS."""
    r = 6371000.0
    lat1, lon1 = math.radians(node_a["lat"]), math.radians(node_a["lon"])
    lat2, lon2 = math.radians(node_b["lat"]), math.radians(node_b["lon"])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    )
    return 2 * r * math.asin(math.sqrt(a))


def ucs(graph: dict, start: str, goal: str):
    """Uniform Cost Search: mengekspansi simpul berdasarkan path cost g(n) terkecil."""
    pq = [(0, start, [start])]
    visited = set()
    expanded = 0

    while pq:
        cost, curr, path = heapq.heappop(pq)
        if curr in visited:
            continue
        visited.add(curr)
        expanded += 1

        if curr == goal:
            return path, cost, expanded

        for nxt, weight in graph[curr]:
            if nxt not in visited:
                heapq.heappush(pq, (cost + weight, nxt, path + [nxt]))

    return None, float("inf"), expanded


def astar(graph: dict, nodes: dict, start: str, goal: str):
    """A* Search: mengekspansi simpul berdasarkan f(n) = g(n) + h(n)."""
    h0 = haversine(nodes[start], nodes[goal])
    pq = [(h0, 0, start, [start])]
    visited = set()
    expanded = 0

    while pq:
        f, g, curr, path = heapq.heappop(pq)
        if curr in visited:
            continue
        visited.add(curr)
        expanded += 1

        if curr == goal:
            return path, g, expanded

        for nxt, weight in graph[curr]:
            if nxt not in visited:
                ng = g + weight
                nf = ng + haversine(nodes[nxt], nodes[goal])
                heapq.heappush(pq, (nf, ng, nxt, path + [nxt]))

    return None, float("inf"), expanded


def benchmark_search(graph: dict, nodes: dict, start: str, goal: str, iterations: int = 1000):
    """Menjalankan UCS dan A* sebanyak `iterations` kali untuk mengukur rata-rata waktu (ms)."""
    t0 = time.perf_counter()
    for _ in range(iterations):
        path_ucs, cost_ucs, exp_ucs = ucs(graph, start, goal)
    time_ucs_ms = ((time.perf_counter() - t0) / iterations) * 1000.0

    t0 = time.perf_counter()
    for _ in range(iterations):
        path_ast, cost_ast, exp_ast = astar(graph, nodes, start, goal)
    time_ast_ms = ((time.perf_counter() - t0) / iterations) * 1000.0

    return {
        "ucs": {"path": path_ucs, "cost": cost_ucs, "expanded": exp_ucs, "time_ms": round(time_ucs_ms, 4)},
        "astar": {"path": path_ast, "cost": cost_ast, "expanded": exp_ast, "time_ms": round(time_ast_ms, 4)},
    }
