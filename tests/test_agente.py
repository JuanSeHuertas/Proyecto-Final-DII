# Integrante 1: Juan Sebastián Huertas Montoya – 2459505
# Integrante 2: Juan Esteban Herrera Jaramillo – 2569084
# Integrante 3: Juan José Cardona Rodríguez – 2569066
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5
#
# Archivo: test_agente.py
# Propósito: probar las partes del agente que NO necesitan a Ollama:
# identificar los vértices de la consulta y validar la respuesta.
# Ejecutar desde la raíz:  python -m unittest discover -s tests -v

import sys
import unittest

sys.path.insert(0, ".")

from src.services.agente import (buscar_numero, buscar_vertices, numeros_en_metros,
                                    respuesta_correcta, rutas_con_flechas)
from src.models.dijkstra import dijkstra
from src.models.grafo import cambiar_peso, grafo_original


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

    def test_costo_no_acepta_falso_positivo_subcadena(self):
        # 1310 NO debe coincidir dentro de 13100.
        grafo = grafo_original()
        resultado = dijkstra(grafo, "P", "V")
        falso_positivo = "La ruta es P -> B -> D -> F -> V. Costo: 13100."
        self.assertFalse(respuesta_correcta(falso_positivo, grafo, resultado))

    def test_costo_explicito_y_contradicciones(self):
        """Comprueba costos contextuales y contradicciones; sin parámetros, no retorna valor."""
        grafo = grafo_original()
        resultado = dijkstra(grafo, "P", "V")
        ruta = "Ruta: P -> B -> D -> F -> V. "
        for texto in (
            "1310 es un dato de referencia; el costo es 9999.",
            "Costo: 13100, no 1310.",
            "Costo: 1310. Costo final: 9999.",
            "Costo: 1310. El costo de la ruta es 9999.",
            "Costo: 1310. El costo de la ruta P -> B -> D -> F -> V es 9999.",
            "Costo: 1310. La distancia es 9999.",
            "No cuesta 1310 metros.",
            "Referencia: 1310.",
        ):
            with self.subTest(texto=texto):
                self.assertFalse(respuesta_correcta(ruta + texto, grafo, resultado))
        for texto in ("Costo: 1310.", "Costo total: 1.310 m.", "Cuesta 1310 metros."):
            with self.subTest(texto=texto):
                self.assertTrue(respuesta_correcta(ruta + texto, grafo, resultado))

    def test_validacion_nodos_seleccionados(self):
        from src.services.agente import pide_nodos_seleccionados

        grafo = grafo_original()
        resultado = dijkstra(grafo, "P", "V")
        self.assertTrue(pide_nodos_seleccionados("¿Qué nodos fueron seleccionados durante Dijkstra?"))
        sin_orden = "La ruta óptima es P -> B -> D -> F -> V con costo 1310 metros."
        con_orden = (
            "La ruta es P -> B -> D -> F -> V con costo 1310 metros. "
            "Los vértices seleccionados en orden fueron: P, A, B, D, C, F, E, V."
        )
        self.assertFalse(respuesta_correcta(sin_orden, grafo, resultado, verificar_seleccion=True))
        self.assertTrue(respuesta_correcta(con_orden, grafo, resultado, verificar_seleccion=True))

    def test_seleccion_debe_ser_lista_explicita_y_afirmativa(self):
        """Comprueba contexto y continuidad de la lista; sin parámetros, no retorna valor."""
        grafo = grafo_original()
        resultado = dijkstra(grafo, "P", "V")
        ruta = "La ruta es P -> B -> D -> F -> V. Costo: 1310 m. "
        for texto in (
            "El orden no fue P, A, B, D, C, F, E, V.",
            "P y A fueron nombrados. B D C F E V son letras sin orden de selección.",
            "Orden: P, A. Luego B, D, C, F, E, V.",
            "Orden: P, A, B, C, D, F, E, V.",
        ):
            with self.subTest(texto=texto):
                self.assertFalse(respuesta_correcta(ruta + texto, grafo, resultado, True))
        explicita = "Vértices seleccionados en orden: P, A, B, D, C, F, E y V."
        self.assertTrue(respuesta_correcta(ruta + explicita, grafo, resultado, True))

    def test_consistencia_tiene_al_menos_diez_pares_distintos(self):
        from src.services.prueba_consistencia import PRUEBAS

        pares = set()
        for cambios, consulta in PRUEBAS:
            vertices = buscar_vertices(consulta)
            self.assertGreaterEqual(len(vertices), 2)
            pares.add((vertices[0], vertices[1]))
        self.assertGreaterEqual(len(PRUEBAS), 15)
        self.assertGreaterEqual(len(pares), 10)


if __name__ == "__main__":
    unittest.main()
