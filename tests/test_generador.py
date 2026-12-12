# Integrante1: PrimerNombre SegundoApellido – código1
# Integrante2: PrimerNombre SegundoApellido – código2
# Integrante3: PrimerNombre SegundoApellido – código3
# Docente: Luis Germán Toro Pareja
# Número de grupo:
# Laboratorio 5
#
# Archivo: test_generador.py
# Propósito: comprobar que los grafos de prueba son conexos, con pesos
# positivos y con la cantidad de aristas pedida.
# Ejecutar desde la raíz:  python -m unittest discover -s tests -v

import random
import sys
import unittest

sys.path.append("src")

from dijkstra import dijkstra
from generador_grafos import densidad, generar_aristas
from grafo import construir_grafo


class PruebasGenerador(unittest.TestCase):

    def test_grafo_generado(self):
        random.seed(1)
        aristas = generar_aristas(30, 90)
        grafo = construir_grafo(aristas)
        self.assertEqual(len(aristas), 90)           # cantidad de aristas
        self.assertEqual(len(grafo), 30)             # cantidad de vértices
        for u, v, peso in aristas:
            self.assertTrue(peso > 0)                # pesos positivos
            self.assertNotEqual(u, v)                # sin lazos
        # Conexo: desde el vértice 0 se llega a todos los demás.
        for vertice in grafo:
            self.assertIsNotNone(dijkstra(grafo, "0", vertice)["costo"])

    def test_densidad(self):
        self.assertEqual(densidad(8, 13), 0.4643)


if __name__ == "__main__":
    unittest.main()
