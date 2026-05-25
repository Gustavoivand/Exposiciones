"""
Ejemplo aplicativo de arboles van Emde Boas (vEB).
Universo: U = {0, ..., u-1}, con u potencia de 2.
Conjunto inicial: S = {2, 3, 4, 5, 7, 14, 15}.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from math import log2
from typing import Optional, List

NIL = None


def is_power_of_two(u: int) -> bool:
    return u >= 2 and (u & (u - 1)) == 0


def upper_sqrt(u: int) -> int:
    bits = int(log2(u))
    return 1 << ((bits + 1) // 2)


def lower_sqrt(u: int) -> int:
    bits = int(log2(u))
    return 1 << (bits // 2)


@dataclass
class VEBTree:
    u: int
    min: Optional[int] = NIL
    max: Optional[int] = NIL
    summary: Optional["VEBTree"] = field(init=False, default=NIL)
    cluster: List["VEBTree"] = field(init=False, default_factory=list)

    def __post_init__(self) -> None:
        if not is_power_of_two(self.u):
            raise ValueError("El universo u debe ser potencia de 2 y al menos 2.")
        if self.u > 2:
            self.summary = VEBTree(upper_sqrt(self.u))
            self.cluster = [VEBTree(lower_sqrt(self.u)) for _ in range(upper_sqrt(self.u))]

    def high(self, x: int) -> int:
        return x // lower_sqrt(self.u)

    def low(self, x: int) -> int:
        return x % lower_sqrt(self.u)

    def index(self, high: int, low: int) -> int:
        return high * lower_sqrt(self.u) + low

    def empty_insert(self, x: int) -> None:
        self.min = x
        self.max = x

    def member(self, x: int) -> bool:
        self._validate_x(x)
        if x == self.min or x == self.max:
            return True
        if self.u == 2:
            return False
        return self.cluster[self.high(x)].member(self.low(x))

    def minimum(self) -> Optional[int]:
        return self.min

    def maximum(self) -> Optional[int]:
        return self.max

    def successor(self, x: int) -> Optional[int]:
        self._validate_x(x)
        if self.u == 2:
            return 1 if x == 0 and self.max == 1 else NIL
        if self.min is not NIL and x < self.min:
            return self.min

        h, l = self.high(x), self.low(x)
        max_low = self.cluster[h].maximum()
        if max_low is not NIL and l < max_low:
            offset = self.cluster[h].successor(l)
            return self.index(h, offset) if offset is not NIL else NIL

        succ_cluster = self.summary.successor(h) if self.summary is not NIL else NIL
        if succ_cluster is NIL:
            return NIL
        offset = self.cluster[succ_cluster].minimum()
        return self.index(succ_cluster, offset)

    def predecessor(self, x: int) -> Optional[int]:
        self._validate_x(x)
        if self.u == 2:
            return 0 if x == 1 and self.min == 0 else NIL
        if self.max is not NIL and x > self.max:
            return self.max

        h, l = self.high(x), self.low(x)
        min_low = self.cluster[h].minimum()
        if min_low is not NIL and l > min_low:
            offset = self.cluster[h].predecessor(l)
            return self.index(h, offset) if offset is not NIL else NIL

        pred_cluster = self.summary.predecessor(h) if self.summary is not NIL else NIL
        if pred_cluster is NIL:
            return self.min if self.min is not NIL and x > self.min else NIL
        offset = self.cluster[pred_cluster].maximum()
        return self.index(pred_cluster, offset)

    def insert(self, x: int) -> None:
        self._validate_x(x)
        if self.member(x):
            return  # Sin duplicados: si ya existe, no cambia la estructura.
        self._insert_assuming_absent(x)

    def _insert_assuming_absent(self, x: int) -> None:
        if self.min is NIL:
            self.empty_insert(x)
            return

        if x < self.min:
            x, self.min = self.min, x

        if self.u > 2:
            h, l = self.high(x), self.low(x)
            if self.cluster[h].minimum() is NIL:
                self.summary._insert_assuming_absent(h)
                self.cluster[h].empty_insert(l)
            else:
                self.cluster[h]._insert_assuming_absent(l)

        if x > self.max:
            self.max = x

    def delete(self, x: int) -> None:
        self._validate_x(x)
        if not self.member(x):
            return
        self._delete_assuming_present(x)

    def _delete_assuming_present(self, x: int) -> None:
        if self.min == self.max:
            self.min = NIL
            self.max = NIL
            return

        if self.u == 2:
            self.min = 1 if x == 0 else 0
            self.max = self.min
            return

        if x == self.min:
            first_cluster = self.summary.minimum()
            x = self.index(first_cluster, self.cluster[first_cluster].minimum())
            self.min = x

        h, l = self.high(x), self.low(x)
        self.cluster[h]._delete_assuming_present(l)

        if self.cluster[h].minimum() is NIL:
            self.summary._delete_assuming_present(h)
            if x == self.max:
                summary_max = self.summary.maximum()
                if summary_max is NIL:
                    self.max = self.min
                else:
                    self.max = self.index(summary_max, self.cluster[summary_max].maximum())
        elif x == self.max:
            self.max = self.index(h, self.cluster[h].maximum())

    def to_sorted_list(self) -> List[int]:
        result: List[int] = []
        x = self.minimum()
        while x is not NIL:
            result.append(x)
            x = self.successor(x)
        return result

    def _validate_x(self, x: int) -> None:
        if not 0 <= x < self.u:
            raise ValueError(f"x={x} esta fuera del universo [0, {self.u - 1}].")


def demo() -> None:
    V = VEBTree(16)
    initial_values = [2, 3, 4, 5, 7, 14, 15]
    for value in initial_values:
        V.insert(value)

    print("Universo: U = {0, ..., 15}")
    print("S inicial:", V.to_sorted_list())
    print("min(S) =", V.minimum())
    print("max(S) =", V.maximum())
    print("member(6) =", V.member(6))
    print("member(7) =", V.member(7))
    print("successor(5) =", V.successor(5))
    print("successor(7) =", V.successor(7))
    print("predecessor(14) =", V.predecessor(14))

    V.insert(6)
    print("\nTras insertar 6:", V.to_sorted_list())
    print("successor(5) =", V.successor(5))
    print("predecessor(7) =", V.predecessor(7))

    V.delete(2)
    print("\nTras eliminar 2:", V.to_sorted_list())
    print("min(S) =", V.minimum())

    V.delete(15)
    print("\nTras eliminar 15:", V.to_sorted_list())
    print("max(S) =", V.maximum())


if __name__ == "__main__":
    demo()
