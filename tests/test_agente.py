# Integrante1: PrimerNombre SegundoApellido – código1
# Integrante2: PrimerNombre SegundoApellido – código2
# Integrante3: PrimerNombre SegundoApellido – código3
# Docente: Luis Germán Toro Pareja
# Número de grupo:
# Laboratorio 5
#
# Archivo: test_agente.py
# Propósito: probar las partes del agente que NO necesitan a Ollama:
# identificar los vértices de la consulta y validar la respuesta.
# Ejecutar desde la raíz:  python -m unittest discover -s tests -v

import sys
import unittest

sys.path.append("src")

from agente import (buscar_numero, buscar_vertices, numeros_en_metros,
                    respuesta_correcta, rutas_con_flechas)
from dijkstra import dijkstra
from grafo import cambiar_peso, grafo_original


class PruebasAgente(unittest.TestCase):

    def test_buscar_vertices(self):
        self.assertEqual(buscar_vertices("¿Cuál es la ruta de menor costo entre P y V?"), ["P", "V"])
        self.assertEqual(buscar_vertices("Camino más corto de A a E"), ["A", "E"])
        self.assertEqual(buscar_vertices("De Príncipe a Villa Campestre"), ["P", "V"])
        self.assertEqual(buscar_vertices("¿Qué pasa con la arista D–F?"), ["D", "F"])

    def test_buscar_numero(self):
        self.assertEqual(buscar_numero("cambia el peso de D-F a 500"), 500)
        self.assertIsNone(buscar_numero("¿ruta de P a V?"))

    def test_respuesta_correcta(self):
        grafo = grafo_original()
        resultado = dijkstra(grafo, "P", "V")
        bien = "La ruta de menor costo de P a V es P -> B -> D -> F -> V, con un costo de 1310 metros."
        bien_con_punto = "Ruta: P → B → D → F → V. Costo: 1.310 m."
        costo_malo = "La ruta es P -> B -> D -> F -> V con un costo de 1300 metros."
        ruta_mala = "La ruta es P -> A -> D -> F -> V con un costo de 1310 metros."
        self.assertTrue(respuesta_correcta(bien, grafo, resultado))
        self.assertTrue(respuesta_correcta(bien_con_punto, grafo, resultado))
        self.assertFalse(respuesta_correcta(costo_malo, grafo, resultado))
        self.assertFalse(respuesta_correcta(ruta_mala, grafo, resultado))

    def test_respuesta_de_un_solo_paso(self):
        # Caso real: "de D a A es D -> A" deja las letras D, A, D, A.
        grafo = grafo_original()
        resultado = dijkstra(grafo, "D", "A")
        texto = "La ruta más barata de D a A es: D -> A, con un costo total de 600 metros."
        self.assertTrue(respuesta_correcta(texto, grafo, resultado))

    def test_respuesta_que_se_contradice(self):
        # Caso real del modelo de 0.5B: dice la ruta correcta y después inventa otra.
        grafo = grafo_original()
        cambiar_peso(grafo, "D", "F", 500)
        resultado = dijkstra(grafo, "P", "V")
        texto = ("La ruta actual es: P -> B -> E -> V. El costo total es de 1370 metros. "
                 "La nueva ruta de P a V sería: P -> B -> E -> F -> V. "
                 "El costo total se incrementaría a 1370 + 1370 = 2740 metros.")
        self.assertFalse(respuesta_correcta(texto, grafo, resultado))

    def test_rutas_y_numeros(self):
        self.assertEqual(rutas_con_flechas("Va de P -> B -> D y luego C → F"),
                         [["P", "B", "D"], ["C", "F"]])
        self.assertEqual(numeros_en_metros("Cuesta 1.310 metros, no 1300 m ni 0.07 ms"), [1310, 1300])

    def test_ruta_inventada_aunque_mencione_origen_y_destino(self):
        # Caso real: "desde D al A" + una ruta inventada que no llega a A.
        grafo = grafo_original()
        resultado = dijkstra(grafo, "D", "A")
        texto = "La ruta más corta desde D al A es: D -> F -> B -> C -> V. El costo total es 600 metros."
        self.assertFalse(respuesta_correcta(texto, grafo, resultado))

    def test_distancia_inventada(self):
        # Caso real: la ruta es correcta pero le pone otra distancia.
        grafo = grafo_original()
        resultado = dijkstra(grafo, "E", "C")
        texto = "Costo total: 550 metros. La ruta de menor costo es E -> D -> C = 493 metros."
        self.assertFalse(respuesta_correcta(texto, grafo, resultado))


if __name__ == "__main__":
    unittest.main()
