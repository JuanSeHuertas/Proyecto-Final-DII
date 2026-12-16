# Integrante 1: Juan Sebastián Huertas Montoya – 2459505
# Integrante 2: Juan Esteban Herrera Jaramillo – 2569084
# Integrante 3: Juan José Cardona Rodríguez – 2569066
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5
#
# Archivo: tests/test_integracion.py
# Propósito: pruebas de integración sobre rutas, métricas, grafos externos y concurrencia.

import os
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier
from types import SimpleNamespace
from unittest.mock import patch

from src.services import agente, mediciones, prueba_consistencia
from src.models.dijkstra import dijkstra
from src.models.grafo import construir_grafo
from src.ui.models.agente_model import AgenteModel
from src.ui.models.app_state_model import AppStateModel
from src.ui.models.consistencia_model import ConsistenciaModel
from src.ui.models.rendimiento_model import RendimientoModel


class PruebasIntegracion(unittest.TestCase):
    def test_metricas_corresponden_a_cada_algoritmo(self):
        grafo = construir_grafo([("P", "Z", 1), ("P", "A", 1)])
        with tempfile.TemporaryDirectory() as directorio:
            carpeta = Path(directorio)
            modelo = RendimientoModel()
            modelo._ruta_equipo = carpeta / "equipo.txt"
            modelo._ruta_mediciones = carpeta / "mediciones.csv"
            modelo._ruta_detalle = carpeta / "detalle.csv"
            modelo._ruta_grafica = carpeta / "grafica.png"
            with patch.object(mediciones, "CASOS", [("empate", None, "P")]), \
                    patch.object(mediciones, "grafo_original", return_value=grafo), \
                    patch.object(mediciones, "vertice_mas_lejano", return_value="Z"), \
                    patch.object(mediciones, "graficar"):
                filas = modelo.ejecutar_mediciones()
        self.assertEqual([(fila["version"], fila["nodos_extraidos"]) for fila in filas],
                         [("lineal", 2), ("heap", 3)])

    def test_datos_y_codigo_desde_otra_carpeta(self):
        directorio_original = os.getcwd()
        with tempfile.TemporaryDirectory() as directorio:
            try:
                os.chdir(directorio)
                self.assertGreater(len(ConsistenciaModel().listar_archivos_consistencia()), 0)
                self.assertGreater(len(RendimientoModel().leer_mediciones_csv()), 0)
                modelo = AgenteModel(AppStateModel())
                # replace: en Windows las rutas usan "\\" en lugar de "/".
                self.assertTrue(modelo._resolver_ruta_archivo_fuente("src/dijkstra.py")
                                .replace("\\", "/").endswith("src/models/dijkstra.py"))
                for ruta in ("src/services/agente.py", "src/controllers/agente.py", "src/agente.py"):
                    self.assertTrue(modelo._resolver_ruta_archivo_fuente(ruta)
                                    .replace("\\", "/").endswith("src/services/agente.py"))
                with patch.object(agente, "preguntar_al_modelo", return_value="correcto"), \
                        patch.object(agente.subprocess, "run") as proceso:
                    proceso.return_value.stderr = "Ran tests\nOK"
                    self.assertEqual(agente.analizar_codigo(), "correcto")
            finally:
                os.chdir(directorio_original)

    def test_grafo_externo_con_nombres_y_pesos(self):
        estado = AppStateModel()
        estado.cargar_grafo_externo([("Campus Norte", "Y-2", 3)], "externo.csv")
        modelo = AgenteModel(estado)
        self.assertEqual(modelo.identificar_vertices("Ruta de Campus Norte a Y-2"),
                         ["Campus Norte", "Y-2"])
        grafo = estado.obtener_grafo()
        resultado = dijkstra(grafo, "Campus Norte", "Y-2")
        diagnostico = modelo.diagnosticar_validacion("Campus Norte -> Y-2, costo 3 metros", resultado)
        self.assertTrue(diagnostico["valida"])
        estado.cargar_grafo_externo([("0", "1", 3)], "externo.csv")
        resultado_numerico = dijkstra(estado.obtener_grafo(), "0", "1")
        diagnostico_numerico = modelo.diagnosticar_validacion(
            "Ruta: 0 -> 1. El costo de la ruta 0 -> 1 es 3 metros.", resultado_numerico
        )
        self.assertTrue(diagnostico_numerico["valida"])
        cambio = modelo.detectar_cambio_peso("cambia el peso de 0 a 1 a -50")
        self.assertEqual(cambio["nuevo_peso"], -50)

    def test_modelos_de_ollama_no_se_comparten_entre_consultas(self):
        barrera = Barrier(2)
        estados = [AppStateModel(), AppStateModel()]
        estados[0].establecer_modelo_ollama("modelo-a")
        estados[1].establecer_modelo_ollama("modelo-b")

        def responder(url, json, timeout):
            barrera.wait(timeout=5)
            modelo_respuesta = json["model"]

            def obtener_json():
                return {"response": modelo_respuesta}

            return SimpleNamespace(json=obtener_json)

        def consultar(estado):
            return AgenteModel(estado).consultar_teoria("pregunta", guardar_en_evidencia=False)

        with patch.object(agente.requests, "post", side_effect=responder), \
                ThreadPoolExecutor(max_workers=2) as grupo:
            respuestas = list(grupo.map(consultar, estados))
        self.assertEqual(respuestas, ["modelo-a", "modelo-b"])

    def test_consistencia_usa_protocolo_compartido(self):
        def explicar(grafo, origen, destino, consulta, modelo=None):
            return {
                "resultado": dijkstra(grafo, origen, destino), "correcta": True,
                "respuesta": "ok", "tiempo_dijkstra_ms": 0.01, "tiempo_total_ms": 1.0,
            }

        progreso = []

        def registrar_progreso(*datos):
            progreso.append(datos)

        with tempfile.TemporaryDirectory() as directorio:
            modelo = ConsistenciaModel()
            modelo._carpeta_resultados = directorio
            with patch.object(prueba_consistencia, "PRUEBAS", [([], "ruta P a V")]), \
                    patch.object(prueba_consistencia, "explicar_ruta", side_effect=explicar) as llamado:
                reporte = modelo.ejecutar_prueba_consistencia(
                    "prueba:1", registrar_progreso
                )
            self.assertEqual(reporte["correctas"], 1)
            self.assertEqual(len(progreso), 1)
            self.assertEqual(llamado.call_args.kwargs["modelo"], "prueba:1")

    def test_csv_rechaza_encabezado_invalido(self):
        from src.ui.models.dijkstra_model import DijkstraModel

        estado = AppStateModel()
        modelo = DijkstraModel(estado)
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8") as tmp:
            tmp.write("foo,bar,baz\nP,A,350\n")
            ruta_invalida = tmp.name
        try:
            with self.assertRaises(ValueError):
                modelo.cargar_grafo_desde_csv(ruta_invalida)
        finally:
            os.remove(ruta_invalida)

    def test_tabla_marca_distancias_provisionales(self):
        from src.ui.controllers.dijkstra_controller import DijkstraController
        from src.ui.models.dijkstra_model import DijkstraModel

        estado = AppStateModel()
        estado.cargar_grafo_externo([("S", "T", 1), ("S", "A", 10), ("T", "A", 3)], "prueba.csv")
        modelo = DijkstraModel(estado)
        resultado = modelo.ejecutar_dijkstra("S", "T", version="lineal")

        def ignorar_tarea(*args):
            return None

        pagina = SimpleNamespace(services=[], overlay=[], run_task=ignorar_tarea)
        with patch("src.ui.controllers.dijkstra_controller.DijkstraView"):
            controlador = DijkstraController(pagina, estado, modelo)
        filas = controlador._construir_filas_tabla(resultado)
        por_nodo = {}
        for fila in filas:
            por_nodo[fila["nodo"]] = fila
        self.assertEqual(por_nodo["T"]["distancia_texto"], "1 m")
        self.assertIn("provisional", por_nodo["A"]["distancia_texto"])
        self.assertIn("provisional", por_nodo["A"]["orden_texto"])

    def test_validacion_destino_inalcanzable(self):
        estado = AppStateModel()
        estado.cargar_grafo_externo([("P", "A", 10), ("X", "Y", 5)], "desconexo.csv")
        modelo = AgenteModel(estado)
        resultado = dijkstra(estado.obtener_grafo(), "P", "X")

        bien = modelo.diagnosticar_validacion(
            "No existe ruta entre P y X en el grafo actual.",
            resultado,
        )
        self.assertTrue(bien["valida"])

        inventada = modelo.diagnosticar_validacion(
            "La ruta es P -> X con costo 15 metros.",
            resultado,
        )
        self.assertFalse(inventada["valida"])

    def test_diagnostico_rechaza_costo_y_seleccion_ambiguos(self):
        """Comprueba la validación de la UI; sin parámetros, no retorna valor."""
        estado = AppStateModel()
        modelo = AgenteModel(estado)
        resultado = dijkstra(estado.obtener_grafo(), "P", "V")
        ruta = "Ruta: P -> B -> D -> F -> V. "
        costo_malo = modelo.diagnosticar_validacion(
            ruta + "1310 es referencia; el costo es 9999.", resultado
        )
        self.assertFalse(costo_malo["valida"])
        self.assertIn("Costo", costo_malo["motivo"])
        seleccion_negada = modelo.diagnosticar_validacion(
            ruta + "Costo: 1310 m. El orden no fue P, A, B, D, C, F, E, V.",
            resultado,
            consulta="¿Qué nodos fueron seleccionados?",
        )
        self.assertFalse(seleccion_negada["valida"])


if __name__ == "__main__":
    unittest.main()
