# Integrante 1: Juan Sebastián Huertas Montoya – 2459505
# Integrante 2: Juan Esteban Herrera Jaramillo – 2569084
# Integrante 3: Juan José Cardona Rodríguez – 2569066
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5
#
# Archivo: src/ui/controllers/consistencia_controller.py
# Propósito: controlador MVC de la Vista 4 (Consistencia IA). Descubre y carga
# los CSVs de consistencia, muestra el diálogo de inspección por fila y ejecuta
# la suite completa de pruebas en un hilo secundario validando que Ollama
# esté conectado.

from src.ui.theme import mostrar_alerta
from src.ui.views.consistencia_view import ConsistenciaView


class ConsistenciaController:
    """Controlador MVC para la pestaña de Consistencia del Agente IA."""

    # Propósito: inicializar el controlador de consistencia y construir ConsistenciaView.
    # Parámetros:
    #   page: instancia de ft.Page de Flet.
    #   app_state: instancia compartida de AppStateModel.
    #   agente_model: instancia de AgenteModel (para verificar conexión con Ollama).
    #   consistencia_model: instancia de ConsistenciaModel.
    # Resultado esperado: instancia de ConsistenciaController lista para inicializar().
    def __init__(self, page, app_state, agente_model, consistencia_model):
        self._page = page
        self._app_state = app_state
        self._agente_model = agente_model
        self._consistencia_model = consistencia_model
        self._ocupado = False

        self._vista = ConsistenciaView(
            on_cambiar_dataset=self.manejar_cambio_dataset,
            on_ejecutar_suite=self.manejar_ejecutar_suite,
            on_seleccionar_fila=self.manejar_seleccion_fila,
            on_cerrar_dialogo=self.manejar_cerrar_dialogo,
        )

    # Propósito: devolver el control raíz de ConsistenciaView para MainLayout.
    # Parámetros: ninguno.
    # Resultado esperado: instancia de ft.Column correspondiente a la Vista 4.
    def obtener_vista(self):
        return self._vista.obtener_vista()

    # Propósito: devolver la instancia de ConsistenciaView para inspección o pruebas.
    # Parámetros: ninguno.
    # Resultado esperado: instancia de ConsistenciaView.
    def obtener_objeto_vista(self):
        return self._vista

    # Propósito: descubrir los archivos prueba_consistencia_*.csv disponibles y
    # cargar el dataset inicial al abrir la aplicación.
    # Parámetros: ninguno.
    # Resultado esperado: diccionario del reporte inicial cargado o None.
    def inicializar(self):
        return self.recargar_datasets()

    # Propósito: refrescar la lista de archivos CSV de consistencia y mostrar el
    # dataset indicado (o el modelo principal si existe).
    # Parámetros:
    #   ruta_preferida: ruta CSV que se desea dejar seleccionada (opcional).
    # Resultado esperado: diccionario del reporte cargado o None si no hay CSVs.
    def recargar_datasets(self, ruta_preferida=None):
        archivos = self._consistencia_model.listar_archivos_consistencia()
        ruta_objetivo = ruta_preferida
        if ruta_objetivo is None:
            for item in archivos:
                if "qwen2.5_0.5b-instruct" in item["nombre_archivo"]:
                    ruta_objetivo = item["ruta"]
                    break
        if ruta_objetivo is None and len(archivos) > 0:
            ruta_objetivo = archivos[0]["ruta"]

        self._vista.poblar_datasets(archivos, ruta_seleccionada=ruta_objetivo)
        if ruta_objetivo is not None:
            reporte = self._consistencia_model.cargar_reporte_csv(ruta_objetivo)
            self._vista.mostrar_reporte(reporte)
            self._page.update()
            return reporte

        self._page.update()
        return None

    # Propósito: cargar y mostrar otro archivo CSV cuando el usuario cambia el
    # dropdown "Dataset activo".
    # Parámetros:
    #   ruta_csv: ruta del archivo CSV seleccionado.
    # Resultado esperado: diccionario del reporte cargado o None.
    def manejar_cambio_dataset(self, ruta_csv):
        if ruta_csv is None or ruta_csv == "":
            return None
        reporte = self._consistencia_model.cargar_reporte_csv(ruta_csv)
        self._vista.mostrar_reporte(reporte)
        self._page.update()
        return reporte

    # Propósito: abrir el AlertDialog con la respuesta completa del agente al
    # hacer clic en una fila de la tabla de consistencia.
    # Parámetros:
    #   fila_datos: diccionario con los datos de la fila pulsada.
    # Resultado esperado: instancia de ft.AlertDialog abierta.
    def manejar_seleccion_fila(self, fila_datos):
        dialogo = self._vista.construir_dialogo_detalle(fila_datos)
        self._page.show_dialog(dialogo)
        return dialogo

    # Propósito: cerrar el AlertDialog de inspección de consulta.
    # Parámetros: ninguno.
    # Resultado esperado: None.
    def manejar_cerrar_dialogo(self):
        dialogo = self._vista.obtener_dialogo_actual()
        if dialogo is None:
            return
        self._page.pop_dialog()

    # Propósito: iniciar la ejecución de la suite completa de pruebas en un
    # hilo secundario, bloqueando el botón y mostrando barra de progreso.
    # Parámetros: ninguno.
    # Resultado esperado: None.
    def manejar_ejecutar_suite(self):
        if self._ocupado:
            return
        self._ocupado = True
        self._vista.establecer_estado_progreso(
            True,
            "Verificando conexión con Ollama antes de iniciar la suite de pruebas...",
            0.0,
        )
        self._page.update()

        self._page.run_thread(self._ejecutar_suite_hilo)

    # Propósito: actualizar la barra de progreso con cada consulta.
    # Parámetros:
    #   numero_actual: índice de la consulta en curso, comenzando en 1.
    #   total: cantidad total de consultas.
    #   consulta: texto de la consulta en ejecución.
    # Resultado esperado: None.
    def _al_progreso_suite(self, numero_actual, total, consulta):
        fraccion = 0.0
        if total > 0:
            fraccion = (numero_actual - 1) / total
        self._vista.establecer_estado_progreso(
            True,
            "Consulta " + str(numero_actual) + "/" + str(total) + ": " + consulta,
            fraccion,
        )
        self._page.update()

    # Propósito: verificar Ollama y ejecutar las pruebas en segundo plano,
    # manejando limpiamente el caso en que Ollama esté desconectado.
    # Parámetros: ninguno.
    # Resultado esperado: None.
    def _ejecutar_suite_hilo(self):
        try:
            self._agente_model.consultar_modelos_ollama(timeout=3)
            if not self._app_state.esta_ollama_conectado():
                self._mostrar_alerta(
                    "Ollama está desconectado (http://localhost:11434). "
                    "Inicia Ollama antes de ejecutar la suite de pruebas.",
                    es_error=True,
                )
                return

            modelo_activo = self._app_state.obtener_modelo_ollama()
            reporte = self._consistencia_model.ejecutar_prueba_consistencia(
                modelo=modelo_activo,
                callback_progreso=self._al_progreso_suite,
            )
            self.recargar_datasets(ruta_preferida=reporte["ruta"])
            self._mostrar_alerta(
                "Suite completada (" + modelo_activo + "): "
                + str(reporte["correctas"]) + "/" + str(reporte["total"])
                + " correctas (" + str(reporte["precision_porcentaje"]) + " %).",
                es_error=False,
            )
        except Exception as error:
            self._mostrar_alerta(
                "Error al ejecutar la suite de consistencia: " + str(error),
                es_error=True,
            )
        finally:
            self._ocupado = False
            self._vista.establecer_estado_progreso(False)
            self._page.update()

    # Propósito: mostrar una notificación SnackBar al usuario.
    # Parámetros:
    #   mensaje: texto de la notificación.
    #   es_error: True para estilo rojo de error, False para estilo verde de éxito.
    # Resultado esperado: None.
    def _mostrar_alerta(self, mensaje, es_error=False):
        mostrar_alerta(self._page, mensaje, es_error, duracion=4000)
