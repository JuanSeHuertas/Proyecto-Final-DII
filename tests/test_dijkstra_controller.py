# Integrante 1: Juan Sebastián Huertas Montoya – 2459505
# Integrante 2: Juan Esteban Herrera Jaramillo – 2569084
# Integrante 3: Juan José Cardona Rodríguez – 2569066
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5
#
# Archivo: tests/test_dijkstra_controller.py
# Propósito: pruebas unitarias de selectores y diálogos de Flet en controladores MVC.

import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import flet as ft

from src.ui.controllers.agente_controller import AgenteController
from src.ui.controllers.consistencia_controller import ConsistenciaController
from src.ui.controllers.dijkstra_controller import DijkstraController
from src.ui.controllers.rendimiento_controller import RendimientoController


class PruebasSelectoresDijkstra(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.page = SimpleNamespace(services=[], overlay=[], run_task=MagicMock())
        self.modelo = MagicMock()
        with patch("src.ui.controllers.dijkstra_controller.DijkstraView"):
            self.controlador = DijkstraController(self.page, MagicMock(), self.modelo)
        self.controlador._sincronizar_selectores = MagicMock()
        self.controlador.calcular_ruta = MagicMock()
        self.controlador._mostrar_alerta = MagicMock()

    def test_registra_servicios_y_programa_dialogos(self):
        self.assertEqual(self.page.services, [
            self.controlador._picker_cargar_csv,
            self.controlador._picker_exportar_png,
        ])
        self.assertEqual(self.page.overlay, [])
        self.controlador.abrir_selector_csv()
        self.page.run_task.assert_called_with(self.controlador._seleccionar_csv)
        self.controlador.abrir_exportar_png()
        self.page.run_task.assert_called_with(self.controlador._seleccionar_destino_png)

    async def test_carga_csv_seleccionado(self):
        self.modelo.cargar_grafo_desde_csv.return_value = {"vertices": 2, "aristas": 1}
        self.controlador._picker_cargar_csv.pick_files = AsyncMock(
            return_value=[SimpleNamespace(path="grafo.csv")]
        )
        await self.controlador._seleccionar_csv()
        self.modelo.cargar_grafo_desde_csv.assert_called_once_with("grafo.csv")
        self.controlador.calcular_ruta.assert_called_once()
        self.assertEqual(
            self.controlador._picker_cargar_csv.pick_files.call_args.kwargs["file_type"],
            ft.FilePickerFileType.CUSTOM,
        )

    async def test_exporta_png_seleccionado(self):
        self.controlador._picker_exportar_png.save_file = AsyncMock(return_value="ruta")
        await self.controlador._seleccionar_destino_png()
        self.modelo.exportar_png.assert_called_once_with(
            "ruta.png", ruta=[], titulo="Grafo ponderado del proyecto"
        )
        self.assertEqual(
            self.controlador._picker_exportar_png.save_file.call_args.kwargs["file_type"],
            ft.FilePickerFileType.CUSTOM,
        )

    async def test_cancelar_no_modifica_el_grafo_ni_exporta(self):
        self.controlador._picker_cargar_csv.pick_files = AsyncMock(return_value=[])
        self.controlador._picker_exportar_png.save_file = AsyncMock(return_value=None)
        await self.controlador._seleccionar_csv()
        await self.controlador._seleccionar_destino_png()
        self.modelo.cargar_grafo_desde_csv.assert_not_called()
        self.modelo.exportar_png.assert_not_called()


class PruebasDialogosFlet(unittest.TestCase):
    def test_alertas_de_todas_las_pestanas(self):
        for clase in (DijkstraController, AgenteController, ConsistenciaController, RendimientoController):
            with self.subTest(controlador=clase.__name__):
                controlador = clase.__new__(clase)
                controlador._page = SimpleNamespace(show_dialog=MagicMock())
                controlador._mostrar_alerta("Error de prueba", es_error=True)
                barra = controlador._page.show_dialog.call_args.args[0]
                self.assertIsInstance(barra, ft.SnackBar)
                self.assertEqual(barra.content.value, "Error de prueba")

    def test_abrir_y_cerrar_detalle_consistencia(self):
        controlador = ConsistenciaController.__new__(ConsistenciaController)
        controlador._page = SimpleNamespace(show_dialog=MagicMock(), pop_dialog=MagicMock())
        controlador._vista = MagicMock()
        dialogo = controlador._vista.construir_dialogo_detalle.return_value
        controlador._vista.obtener_dialogo_actual.return_value = dialogo
        self.assertIs(controlador.manejar_seleccion_fila({}), dialogo)
        controlador._page.show_dialog.assert_called_once_with(dialogo)
        controlador.manejar_cerrar_dialogo()
        controlador._page.pop_dialog.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
