"""
Ejemplo aplicativo: árbol B para indexar expedientes por clave numérica.
Grado mínimo: t = 2, equivalente a un árbol 2-3-4.

El programa:
1. Inserta una secuencia de claves.
2. Imprime la estructura por niveles después de cada inserción.
3. Reporta recorrido ordenado, altura, número de nodos y búsquedas.
4. Estima páginas visitadas en búsqueda suponiendo la raíz en memoria.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from collections import deque
from typing import List, Optional, Tuple


@dataclass
class BTreeNode:
    leaf: bool
    keys: List[int] = field(default_factory=list)
    children: List["BTreeNode"] = field(default_factory=list)


class BTree:
    def __init__(self, t: int) -> None:
        if t < 2:
            raise ValueError("El grado mínimo t debe ser al menos 2.")
        self.t = t
        self.root = BTreeNode(leaf=True)

    def search(self, key: int, node: Optional[BTreeNode] = None, depth: int = 0) -> Tuple[bool, int, int]:
        """
        Retorna una tupla:
        (encontrado, profundidad_donde_termina, paginas_visitadas_sin_contar_raiz).
        """
        if node is None:
            node = self.root

        i = 0
        while i < len(node.keys) and key > node.keys[i]:
            i += 1

        if i < len(node.keys) and key == node.keys[i]:
            return True, depth, max(depth, 0)

        if node.leaf:
            return False, depth, max(depth, 0)

        return self.search(key, node.children[i], depth + 1)

    def insert(self, key: int) -> None:
        root = self.root
        if len(root.keys) == 2 * self.t - 1:
            new_root = BTreeNode(leaf=False, children=[root])
            self.root = new_root
            self._split_child(new_root, 0)
            self._insert_nonfull(new_root, key)
        else:
            self._insert_nonfull(root, key)

    def _insert_nonfull(self, node: BTreeNode, key: int) -> None:
        i = len(node.keys) - 1

        if node.leaf:
            node.keys.append(0)
            while i >= 0 and key < node.keys[i]:
                node.keys[i + 1] = node.keys[i]
                i -= 1
            node.keys[i + 1] = key
            return

        while i >= 0 and key < node.keys[i]:
            i -= 1
        i += 1

        if len(node.children[i].keys) == 2 * self.t - 1:
            self._split_child(node, i)
            if key > node.keys[i]:
                i += 1

        self._insert_nonfull(node.children[i], key)

    def _split_child(self, parent: BTreeNode, index: int) -> None:
        t = self.t
        full_child = parent.children[index]
        new_node = BTreeNode(leaf=full_child.leaf)

        median_key = full_child.keys[t - 1]
        new_node.keys = full_child.keys[t:]
        full_child.keys = full_child.keys[: t - 1]

        if not full_child.leaf:
            new_node.children = full_child.children[t:]
            full_child.children = full_child.children[:t]

        parent.children.insert(index + 1, new_node)
        parent.keys.insert(index, median_key)

    def traverse(self, node: Optional[BTreeNode] = None) -> List[int]:
        if node is None:
            node = self.root

        ordered: List[int] = []
        for i, key in enumerate(node.keys):
            if not node.leaf:
                ordered.extend(self.traverse(node.children[i]))
            ordered.append(key)
        if not node.leaf:
            ordered.extend(self.traverse(node.children[-1]))
        return ordered

    def height(self) -> int:
        h = 0
        node = self.root
        while not node.leaf:
            h += 1
            node = node.children[0]
        return h

    def count_nodes(self) -> int:
        total = 0
        queue = deque([self.root])
        while queue:
            node = queue.popleft()
            total += 1
            queue.extend(node.children)
        return total

    def levels(self) -> List[List[List[int]]]:
        result: List[List[List[int]]] = []
        queue = deque([(self.root, 0)])
        while queue:
            node, level = queue.popleft()
            if level == len(result):
                result.append([])
            result[level].append(list(node.keys))
            for child in node.children:
                queue.append((child, level + 1))
        return result

    def print_levels(self) -> None:
        for level, nodes in enumerate(self.levels()):
            printable = " | ".join(str(keys) for keys in nodes)
            print(f"Nivel {level}: {printable}")


def run_example() -> None:
    keys_to_insert = [10, 20, 5, 6, 12, 30, 7, 17, 3, 4, 2, 1, 15, 16, 18]
    keys_to_search = [6, 15, 99]

    tree = BTree(t=2)

    print("=== Inserciones ===")
    for key in keys_to_insert:
        print(f"\nInsertando {key}")
        tree.insert(key)
        tree.print_levels()

    print("\n=== Resumen final ===")
    print("Recorrido ordenado:", tree.traverse())
    print("Altura final:", tree.height())
    print("Número de nodos:", tree.count_nodes())

    print("\n=== Búsquedas ===")
    for key in keys_to_search:
        found, depth, disk_pages = tree.search(key)
        status = "encontrada" if found else "no encontrada"
        print(
            f"Clave {key}: {status}; profundidad alcanzada = {depth}; "
            f"páginas leídas estimadas sin contar raíz = {disk_pages}"
        )


if __name__ == "__main__":
    run_example()
