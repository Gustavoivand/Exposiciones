"""
Tema 2: Búsqueda de palabras en tablero por Backtracking.
Ejemplo aplicativo: encontrar la palabra CASA.
"""

from typing import List, Tuple


def existe_palabra(tablero: List[List[str]], palabra: str) -> Tuple[bool, List[Tuple[int, int]], List[str]]:
    """Retorna si la palabra existe, la ruta encontrada y una traza de exploración."""
    if not tablero or not tablero[0] or not palabra:
        return False, [], ["Entrada vacía o palabra vacía."]

    n = len(tablero)
    m = len(tablero[0])
    visited = [[False for _ in range(m)] for _ in range(n)]
    path: List[Tuple[int, int]] = []
    trace: List[str] = []
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    def buscar(r: int, c: int, k: int) -> bool:
        if k == len(palabra):
            return True

        if r < 0 or r >= n or c < 0 or c >= m:
            return False
        if visited[r][c]:
            return False
        if tablero[r][c] != palabra[k]:
            trace.append(
                f"Falla en ({r}, {c}): tablero={tablero[r][c]}, esperado={palabra[k]}"
            )
            return False

        visited[r][c] = True
        path.append((r, c))
        trace.append(f"Marca ({r}, {c}) = {tablero[r][c]} para W[{k}] = {palabra[k]}")

        for dr, dc in directions:
            if buscar(r + dr, c + dc, k + 1):
                return True

        popped = path.pop()
        visited[r][c] = False
        trace.append(f"Retrocede desde {popped}")
        return False

    for r in range(n):
        for c in range(m):
            if tablero[r][c] == palabra[0]:
                trace.append(f"Intento iniciar en ({r}, {c})")
                if buscar(r, c, 0):
                    return True, path[:], trace

    return False, [], trace


if __name__ == "__main__":
    tablero = [
        ["C", "A", "S", "A"],
        ["P", "E", "R", "O"],
        ["L", "A", "T", "A"],
    ]
    palabra = "CASA"

    found, route, trace = existe_palabra(tablero, palabra)

    print("=== Búsqueda de palabra por Backtracking ===")
    print("Palabra:", palabra)
    print("¿Existe?:", found)
    print("Ruta:", route)
    print("\nTraza resumida:")
    for line in trace:
        print(line)
