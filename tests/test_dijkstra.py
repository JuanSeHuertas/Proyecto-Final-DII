# Integrante1: PrimerNombre SegundoApellido – código1
# Integrante2: PrimerNombre SegundoApellido – código2
# Integrante3: PrimerNombre SegundoApellido – código3
# Docente: Luis Germán Toro Pareja
# Número de grupo:
# Laboratorio 5
#
# Archivo: test_dijkstra.py
# Propósito: pruebas mínimas que pide el enunciado:
#   1. Encuentra una ruta cuando existe conexión entre origen y destino.
#   2. Informa que no existe ruta cuando el destino es inalcanzable.
#   3. Rechaza los pesos negativos.
#   4. Si hay varias rutas de igual costo, acepta cualquiera de las óptimas.
#   5. Se prueba con más de un origen y destino, no solo P y V.
# Ejecutar desde la raíz del repositorio:
#   python -m unittest discover -s tests -v

import sys
import unittest

sys.path.append("src")   # para poder importar los archivos de la carpeta src

from dijkstra import dijkstra, dijkstra_heap
from grafo import cambiar_peso, construir_grafo, grafo_original


# Descripción de la función: suma los pesos de las aristas de una ruta.
# Parámetros:
#   grafo: lista de adyacencia.
#   ruta: lista de vértices, por ejemplo ["P", "B", "D"].
# Retorna: costo total de la ruta.
# Ejemplo: costo_de_ruta(grafo_original(), ["P", "B", "D"]) -> 740
def costo_de_ruta(grafo, ruta):
    total = 0
    for i in range(len(ruta) - 1):
        for vecino, peso in grafo[ruta[i]]:
            if vecino == ruta[i + 1]:
                total = total + peso
    return total


class PruebasDijkstra(unittest.TestCase):

    # Prueba 1: ruta de P a V en el grafo original (las dos versiones).
    def test_ruta_p_v(self):
        for algoritmo in (dijkstra, dijkstra_heap):
            resultado = algoritmo(grafo_original(), "P", "V")
            self.assertEqual(resultado["ruta"], ["P", "B", "D", "F", "V"])
            self.assertEqual(resultado["costo"], 1310)
            self.assertEqual(resultado["nodos_extraidos"], 8)
            self.assertEqual(resultado["relajaciones_exitosas"], 8)

    # Prueba 2: destino inalcanzable (X no está conectado con P).
    def test_destino_inalcanzable(self):
        grafo = construir_grafo([("P", "A", 350), ("X", "Y", 10)])
        for algoritmo in (dijkstra, dijkstra_heap):
            resultado = algoritmo(grafo, "P", "X")
            self.assertEqual(resultado["ruta"], [])
            self.assertIsNone(resultado["costo"])

    # Prueba 3: pesos negativos.
    def test_rechaza_pesos_negativos(self):
        grafo = construir_grafo([("P", "A", 350), ("A", "V", -10)])
        for algoritmo in (dijkstra, dijkstra_heap):
            with self.assertRaises(ValueError):
                algoritmo(grafo, "P", "V")

    # Prueba 4: empate. S-A-T y S-B-T cuestan 10; cualquiera es válida.
    def test_empate(self):
        grafo = construir_grafo([("S", "A", 5), ("A", "T", 5),
                                 ("S", "B", 4), ("B", "T", 6)])
        for algoritmo in (dijkstra, dijkstra_heap):
            resultado = algoritmo(grafo, "S", "T")
            self.assertEqual(resultado["costo"], 10)
            self.assertIn(resultado["ruta"], [["S", "A", "T"], ["S", "B", "T"]])

    # Prueba 5: varios pares de origen y destino con su costo conocido.
    def test_varios_pares(self):
        esperados = [("A", "E", 900), ("C", "V", 820), ("B", "F", 400),
                     ("D", "A", 600), ("E", "C", 550), ("V", "P", 1310)]
        for origen, destino, costo in esperados:
            for algoritmo in (dijkstra, dijkstra_heap):
                resultado = algoritmo(grafo_original(), origen, destino)
                self.assertEqual(resultado["costo"], costo)
                # el costo reportado debe ser la suma de los pesos de la ruta
                self.assertEqual(costo_de_ruta(grafo_original(), resultado["ruta"]), costo)

    # Prueba extra: las dos versiones dan el mismo costo para TODOS los pares.
    def test_lineal_y_heap_coinciden(self):
        grafo = grafo_original()
        for origen in grafo:
            for destino in grafo:
                self.assertEqual(dijkstra(grafo, origen, destino)["costo"],
                                 dijkstra_heap(grafo, origen, destino)["costo"])

    # Prueba extra: vértice que no existe.
    def test_vertice_inexistente(self):
        with self.assertRaises(ValueError):
            dijkstra(grafo_original(), "P", "Z")

    # Prueba extra: cambio controlado de peso (D–F pasa de 180 a 500).
    def test_cambio_de_peso(self):
        grafo = grafo_original()
        self.assertTrue(cambiar_peso(grafo, "D", "F", 500))
        resultado = dijkstra(grafo, "P", "V")
        self.assertEqual(resultado["ruta"], ["P", "B", "E", "V"])
        self.assertEqual(resultado["costo"], 1370)


if __name__ == "__main__":
    unittest.main()
