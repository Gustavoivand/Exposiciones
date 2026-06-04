"""
Tema 1: TSP por Backtracking.
Ejemplo aplicativo con cuatro ciudades: A, B, C, D.
"""

from math import inf
from typing import List, Tuple


def tsp_backtracking(W: List[List[int]], start: int = 0) -> Tuple[int, List[int], List[str]]:
    """Resuelve el TSP exacto con backtracking y poda por mejor costo."""
    n = len(W)
    visited = [False] * n
    path = [None] * n
    best_cost = inf
    best_path: List[int] = []
    trace: List[str] = []

    visited[start] = True
    path[0] = start

    def backtrack(u: int, k: int, current_cost: int) -> None:
        nonlocal best_cost, best_path

        if k == n:
            total_cost = current_cost + W[u][start]
            candidate = path[:] + [start]
            trace.append(f"Ruta completa {candidate} con costo {total_cost}")
            if total_cost < best_cost:
                best_cost = total_cost
                best_path = candidate
                trace.append(f"  -> Nueva mejor ruta: {best_path}, costo = {best_cost}")
            return

        for v in range(n):
            if not visited[v]:
                new_cost = current_cost + W[u][v]
                partial = path[:k] + [v]

                if new_cost < best_cost:
                    trace.append(f"Exploro parcial {partial}, costo parcial = {new_cost}")
                    path[k] = v
                    visited[v] = True
                    backtrack(v, k + 1, new_cost)
                    visited[v] = False
                    path[k] = None
                else:
                    trace.append(
                        f"Poda parcial {partial}: {new_cost} >= mejor costo {best_cost}"
                    )

    backtrack(start, 1, 0)
    return int(best_cost), best_path, trace


def route_names(route: List[int], names: List[str]) -> List[str]:
    return [names[i] for i in route]


if __name__ == "__main__":
    W = [
        [0, 10, 15, 20],
        [10, 0, 35, 25],
        [15, 35, 0, 30],
        [20, 25, 30, 0],
    ]
    names = ["A", "B", "C", "D"]

    cost, route, trace = tsp_backtracking(W, start=0)

    print("=== TSP por Backtracking ===")
    print("Mejor costo:", cost)
    print("Mejor ruta:", route_names(route, names))
    print("\nTraza resumida:")
    for line in trace:
        print(line)
