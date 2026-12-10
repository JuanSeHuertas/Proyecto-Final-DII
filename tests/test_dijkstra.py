# Integrante1: PrimerNombre SegundoApellido – código1
# Integrante2: PrimerNombre SegundoApellido – código2
# Integrante3: PrimerNombre SegundoApellido – código3
# Docente: Luis Germán Toro Pareja
# Número de grupo:
# Laboratorio 5
#
# Archivo: test_dijkstra.py
# Propósito: pruebas automatizadas mínimas exigidas por el enunciado:
#   1. Encuentra la ruta cuando existe conexión.
#   2. Informa que no hay ruta cuando el destino es inalcanzable.
#   3. Rechaza pesos negativos.
#   4. Acepta cualquier ruta óptima cuando hay empates.
#   5. Funciona con más de un origen y destino (no solo P y V).
# Ejecutar desde la raíz del repositorio con:
#   python -m unittest discover -s tests -v

import math
import os
import sys
import unittest

# Permite importar los módulos de la carpeta src/.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))

from dijkstra import dijkstra_heap, dijkstra_lineal
from grafo import cambiar_peso, construir_grafo, grafo_original

VERSIONES = [dijkstra_lineal, dijkstra_heap]


# Descripción de la función: calcula todas las distancias mínimas con
# Floyd–Warshall. Se usa SOLO como referencia independiente para comparar
# los resultados de Dijkstra en las pruebas.
# Parámetros:
#   grafo: lista de adyacencia.
# Retorna: diccionario {(u, v): distancia mínima}.
# Ejemplo: floyd_warshall(grafo_original())[("P", "V")] -> 1310
def floyd_warshall(grafo):
    vertices = list(grafo)
    dist = {(u, v): (0 if u == v else math.inf) for u in vertices for v in vertices}
    for u, vecinos in grafo.items():
        for v, peso in vecinos:
            dist[(u, v)] = min(dist[(u, v)], peso)
    for k in vertices:
        for i in vertices:
            for j in vertices:
                if dist[(i, k)] + dist[(k, j)] < dist[(i, j)]:
                    dist[(i, j)] = dist[(i, k)] + dist[(k, j)]
    return dist


# Descripción de la función: suma los pesos de las aristas de una ruta.
# Parámetros:
#   grafo: lista de adyacencia.
#   ruta: lista de vértices consecutivos.
# Retorna: costo total de la ruta.
# Ejemplo: costo_de_ruta(grafo_original(), ["P", "B", "D"]) -> 740
def costo_de_ruta(grafo, ruta):
    total = 0
    for u, v in zip(ruta, ruta[1:]):
        total += min(peso for vecino, peso in grafo[u] if vecino == v)
    return total


class PruebasDijkstra(unittest.TestCase):

    # Prueba 1: ruta P -> V del grafo original.
    def test_ruta_p_v(self):
        for algoritmo in VERSIONES:
            r = algoritmo(grafo_original(), "P", "V")
            self.assertTrue(r["alcanzable"])
            self.assertEqual(r["ruta"], ["P", "B", "D", "F", "V"])
            self.assertEqual(r["costo"], 1310)
            self.assertEqual(r["nodos_extraidos"], 8)
            self.assertEqual(r["relajaciones_exitosas"], 8)

    # Prueba 2: destino inalcanzable (nodo X aislado).
    def test_destino_inalcanzable(self):
        grafo = construir_grafo([("P", "A", 350)], vertices=["X"])
        for algoritmo in VERSIONES:
            r = algoritmo(grafo, "P", "X")
            self.assertFalse(r["alcanzable"])
            self.assertEqual(r["ruta"], [])
            self.assertIsNone(r["costo"])

    # Prueba 3: pesos negativos son rechazados.
    def test_rechaza_pesos_negativos(self):
        grafo = construir_grafo([("P", "A", 350), ("A", "V", -10)])
        for algoritmo in VERSIONES:
            with self.assertRaises(ValueError):
                algoritmo(grafo, "P", "V")

    # Prueba 4: empate entre dos rutas óptimas (S-A-T y S-B-T cuestan 10).
    def test_empate_acepta_cualquier_ruta_optima(self):
        grafo = construir_grafo([("S", "A", 5), ("A", "T", 5),
                                 ("S", "B", 4), ("B", "T", 6)])
        for algoritmo in VERSIONES:
            r = algoritmo(grafo, "S", "T")
            self.assertEqual(r["costo"], 10)
            self.assertIn(r["ruta"], (["S", "A", "T"], ["S", "B", "T"]))

    # Prueba 5: todos los pares origen-destino del grafo original contra
    # Floyd–Warshall; además, el costo reportado debe coincidir con la suma
    # de los pesos de la ruta devuelta.
    def test_todos_los_pares(self):
        grafo = grafo_original()
        referencia = floyd_warshall(grafo)
        for origen in grafo:
            for destino in grafo:
                for algoritmo in VERSIONES:
                    r = algoritmo(grafo, origen, destino)
                    self.assertEqual(r["costo"], referencia[(origen, destino)])
                    self.assertEqual(r["ruta"][0], origen)
                    self.assertEqual(r["ruta"][-1], destino)
                    self.assertEqual(costo_de_ruta(grafo, r["ruta"]), r["costo"])

    # Prueba extra: origen igual al destino.
    def test_origen_igual_destino(self):
        for algoritmo in VERSIONES:
            r = algoritmo(grafo_original(), "D", "D")
            self.assertEqual(r["ruta"], ["D"])
            self.assertEqual(r["costo"], 0)

    # Prueba extra: vértice inexistente.
    def test_vertice_inexistente(self):
        for algoritmo in VERSIONES:
            with self.assertRaises(ValueError):
                algoritmo(grafo_original(), "P", "Z")

    # Prueba extra: cambio controlado de peso (D–F de 180 a 500).
    def test_cambio_de_peso(self):
        grafo = grafo_original()
        cambiar_peso(grafo, "D", "F", 500)
        for algoritmo in VERSIONES:
            r = algoritmo(grafo, "P", "V")
            self.assertEqual(r["costo"], floyd_warshall(grafo)[("P", "V")])
            self.assertNotIn(("D", "F"), list(zip(r["ruta"], r["ruta"][1:])))


if __name__ == "__main__":
    unittest.main(verbosity=2)
