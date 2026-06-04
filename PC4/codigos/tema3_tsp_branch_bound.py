"""
Tema 3: TSP por Branch & Bound.
Cota inferior: costo acumulado + salida mínima + MST de pendientes + regreso mínimo.
"""

from dataclasses import dataclass, field
import heapq
from math import inf
from typing import List, Set, Tuple


@dataclass(order=True)
class Node:
    lb: float
    route: List[int] = field(compare=False)
    current: int = field(compare=False)
    unvisited: Set[int] = field(compare=False)
    g: float = field(compare=False)


def mst_cost(W: List[List[int]], U: Set[int]) -> int:
    """Costo de un MST sobre U usando Prim simple."""
    U = set(U)
    if len(U) <= 1:
        return 0

    start = next(iter(U))
    connected = {start}
    cost = 0

    while connected != U:
        best = inf
        best_city = None
        for a in connected:
            for b in U - connected:
                if W[a][b] < best:
                    best = W[a][b]
                    best_city = b
        cost += int(best)
        connected.add(best_city)

    return cost


def lower_bound(W: List[List[int]], s: int, current: int, unvisited: Set[int], g: float) -> float:
    if not unvisited:
        return g + W[current][s]

    exit_cost = min(W[current][v] for v in unvisited)
    pending_mst = mst_cost(W, unvisited)
    return_cost = min(W[v][s] for v in unvisited)
    return g + exit_cost + pending_mst + return_cost


def branch_bound_tsp(W: List[List[int]], s: int = 0) -> Tuple[List[int], int, List[str]]:
    n = len(W)
    cities = set(range(n))
    best_cost = inf
    best_route: List[int] = []
    trace: List[str] = []

    root_unvisited = cities - {s}
    root_lb = lower_bound(W, s, s, root_unvisited, 0)
    queue: List[Node] = []
    heapq.heappush(queue, Node(root_lb, [s], s, root_unvisited, 0))
    trace.append(f"Raíz: ruta {[s]}, LB = {root_lb}")

    while queue:
        node = heapq.heappop(queue)
        trace.append(f"Extrae {node.route}, g = {node.g}, LB = {node.lb}")

        if node.lb >= best_cost:
            trace.append(f"  -> Poda: LB {node.lb} >= mejor costo {best_cost}")
            continue

        if not node.unvisited:
            total = node.g + W[node.current][s]
            complete_route = node.route + [s]
            trace.append(f"  -> Ruta completa {complete_route}, costo = {total}")
            if total < best_cost:
                best_cost = total
                best_route = complete_route
                trace.append(f"  -> Nueva mejor ruta: {best_route}, costo = {best_cost}")
            continue

        for v in sorted(node.unvisited):
            new_route = node.route + [v]
            new_g = node.g + W[node.current][v]
            new_unvisited = node.unvisited - {v}
            new_lb = lower_bound(W, s, v, new_unvisited, new_g)

            if new_lb < best_cost:
                heapq.heappush(queue, Node(new_lb, new_route, v, new_unvisited, new_g))
                trace.append(f"  Inserta {new_route}, g = {new_g}, LB = {new_lb}")
            else:
                trace.append(f"  Descarta {new_route}: LB {new_lb} >= {best_cost}")

    return best_route, int(best_cost), trace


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

    route, cost, trace = branch_bound_tsp(W, s=0)

    print("=== TSP por Branch & Bound ===")
    print("Mejor costo:", cost)
    print("Mejor ruta:", route_names(route, names))
    print("\nTraza resumida:")
    for line in trace:
        print(line)
