"""
Tema 4: Branch & Bound para Arranging Packing in a Container.
Ejemplo aplicativo con contenedor 6x5 y objetos A, B, C, D.
"""

from dataclasses import dataclass
from typing import List, Tuple


@dataclass(frozen=True)
class Item:
    id: str
    w: int
    h: int
    value: int
    rotatable: bool = True

    @property
    def area(self) -> int:
        return self.w * self.h

    @property
    def density(self) -> float:
        return self.value / self.area


@dataclass
class Placement:
    item_id: str
    x: int
    y: int
    w: int
    h: int
    value: int
    rotated: bool = False

    @property
    def area(self) -> int:
        return self.w * self.h


class BranchAndBoundPacking:
    def __init__(self, W: int, H: int, items: List[Item]):
        self.W = W
        self.H = H
        # Python conserva el orden original cuando las densidades empatan.
        self.items = sorted(items, key=lambda item: item.density, reverse=True)
        self.best_value = 0
        self.best_placements: List[Placement] = []
        self.trace: List[str] = []

    def orientations(self, item: Item) -> List[Tuple[int, int, bool]]:
        result = [(item.w, item.h, False)]
        if item.rotatable and item.w != item.h:
            result.append((item.h, item.w, True))
        return result

    @staticmethod
    def rectangles_overlap(a: Placement, b: Placement) -> bool:
        separated = (
            a.x + a.w <= b.x
            or b.x + b.w <= a.x
            or a.y + a.h <= b.y
            or b.y + b.h <= a.y
        )
        return not separated

    def is_feasible(self, x: int, y: int, w: int, h: int, placements: List[Placement]) -> bool:
        if x + w > self.W or y + h > self.H:
            return False

        candidate = Placement("candidate", x, y, w, h, 0)
        return all(not self.rectangles_overlap(candidate, placed) for placed in placements)

    @staticmethod
    def candidate_points(placements: List[Placement]) -> List[Tuple[int, int]]:
        points = {(0, 0)}
        for p in placements:
            points.add((p.x + p.w, p.y))
            points.add((p.x, p.y + p.h))
        return sorted(points, key=lambda point: (point[1], point[0]))

    def upper_bound(self, k: int, current_value: int, used_area: int) -> float:
        free_area = self.W * self.H - used_area
        bound = float(current_value)

        for item in self.items[k:]:
            if free_area <= 0:
                break
            if item.area <= free_area:
                bound += item.value
                free_area -= item.area
            else:
                bound += (free_area / item.area) * item.value
                free_area = 0

        return bound

    def solve(self) -> Tuple[int, List[Placement], List[str]]:
        self._bnb(k=0, placements=[], current_value=0, used_area=0)
        return self.best_value, self.best_placements, self.trace

    def _bnb(self, k: int, placements: List[Placement], current_value: int, used_area: int) -> None:
        bound = self.upper_bound(k, current_value, used_area)
        self.trace.append(
            f"Nodo k={k}, valor={current_value}, area={used_area}, cota={bound:.2f}"
        )

        if bound <= self.best_value:
            self.trace.append(f"  -> Poda: cota {bound:.2f} <= mejor {self.best_value}")
            return

        if k == len(self.items):
            if current_value > self.best_value:
                self.best_value = current_value
                self.best_placements = placements.copy()
                self.trace.append(f"  -> Nueva mejor solución: valor {self.best_value}")
            return

        item = self.items[k]
        points = self.candidate_points(placements)

        for w, h, rotated in self.orientations(item):
            for x, y in points:
                if self.is_feasible(x, y, w, h, placements):
                    placement = Placement(item.id, x, y, w, h, item.value, rotated)
                    placements.append(placement)
                    self.trace.append(
                        f"  Coloca {item.id} en ({x}, {y}) tamaño {w}x{h}, rotado={rotated}"
                    )
                    self._bnb(
                        k=k + 1,
                        placements=placements,
                        current_value=current_value + item.value,
                        used_area=used_area + w * h,
                    )
                    placements.pop()

        self.trace.append(f"  No coloca {item.id}")
        self._bnb(k=k + 1, placements=placements, current_value=current_value, used_area=used_area)


if __name__ == "__main__":
    container_W, container_H = 6, 5
    items = [
        Item(id="A", w=4, h=3, value=12),
        Item(id="B", w=3, h=3, value=9),
        Item(id="C", w=2, h=4, value=8),
        Item(id="D", w=2, h=2, value=4),
    ]

    solver = BranchAndBoundPacking(container_W, container_H, items)
    best_value, best_placements, trace = solver.solve()

    print("=== Packing 2D por Branch & Bound ===")
    print("Mejor valor:", best_value)
    print("Colocaciones:")
    for p in best_placements:
        print(
            f"Objeto {p.item_id}: x={p.x}, y={p.y}, w={p.w}, h={p.h}, "
            f"valor={p.value}, rotado={p.rotated}"
        )

    print("\nTraza resumida:")
    for line in trace:
        print(line)
