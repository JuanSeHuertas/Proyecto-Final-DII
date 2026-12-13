# Integrante 1: Juan Sebastián Huertas Montoya – 2459505
# Integrante 2: Juan Esteban Herrera Jaramillo – 2569084
# Integrante 3: Juan José Cardona Rodríguez – 2569066
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5
#
# Archivo: src/ui/controllers/rendimiento_controller.py
# Propósito: controlador MVC de la Vista 3 (Rendimiento). Carga inmediatamente
# los resultados existentes al iniciar y ejecuta la generación de grafos y las
# mediciones de 30 repeticiones en hilos secundarios sin bloquear Flet.

from src.ui.theme import mostrar_alerta
from src.ui.views.rendimiento_view import RendimientoView


class RendimientoController:
    """Controlador MVC para la pestaña de Rendimiento empírico de Dijkstra."""

    # Propósito: inicializar el controlador de rendimiento y construir RendimientoView.
    # Parámetros:
    #   page: instancia de ft.Page de Flet.
    #   rendimiento_model: instancia de RendimientoModel.
    # Resultado esperado: instancia de RendimientoController lista para inicializar().
    def __init__(self, page, rendimiento_model):
        self._page = page
        self._rendimiento_model = rendimiento_model
        self._ocupado = False

        self._vista = RendimientoView(
            on_generar_grafos=self.manejar_generar_grafos,
            on_ejecutar_mediciones=self.manejar_ejecutar_mediciones,
        )

    # Propósito: devolver el control raíz de RendimientoView para MainLayout.
    # Parámetros: ninguno.
    # Resultado esperado: instancia de ft.Column correspondiente a la Vista 3.
    def obtener_vista(self):
        return self._vista.obtener_vista()

    # Propósito: devolver la instancia de RendimientoView para inspección o pruebas.
    # Parámetros: ninguno.
    # Resultado esperado: instancia de RendimientoView.
    def obtener_objeto_vista(self):
        return self._vista

    # Propósito: cargar inmediatamente mediciones.csv, equipo.txt y tiempos_dijkstra.png
    # para que la vista tenga resultados visibles desde el primer segundo.
    # Parámetros: ninguno.
    # Resultado esperado: lista de filas comparativas cargadas.
    def inicializar(self):
        return self.cargar_resultados_existentes()

    # Propósito: leer desde disco los archivos de resultados y actualizar la vista.
    # Parámetros: ninguno.
    # Resultado esperado: lista de filas comparativas cargadas.
    def cargar_resultados_existentes(self):
        info_equipo = self._rendimiento_model.leer_datos_equipo()
        filas = self._rendimiento_model.leer_mediciones_csv()
        resumen = self._rendimiento_model.calcular_resumen_comparativo(filas)
        info_grafica = self._rendimiento_model.obtener_grafica_tiempos(incluir_base64=True)

        self._vista.mostrar_datos_equipo(info_equipo)
        self._vista.mostrar_grafica(info_grafica)
        self._vista.mostrar_tabla_y_aceleracion(resumen)
        self._page.update()
        return resumen

    # Propósito: iniciar la regeneración de los grafos de 50, 100 y 500 vértices
    # en un hilo secundario bloqueando botones mientras corre.
    # Parámetros: ninguno.
    # Resultado esperado: None.
    def manejar_generar_grafos(self):
        if self._ocupado:
            return
        self._ocupado = True
        self._vista.establecer_estado_progreso(
            True,
            "Generando grafos experimentales de 50, 100 y 500 vértices...",
            None,
        )
        self._page.update()

        self._page.run_thread(self._ejecutar_generacion_hilo)

    # Propósito: ejecutar la generación de grafos experimentales en segundo plano.
    # Parámetros: ninguno.
    # Resultado esperado: None.
    def _ejecutar_generacion_hilo(self):
        try:
            generados = self._rendimiento_model.generar_grafos_experimentales()
            self._mostrar_alerta(
                "Se generaron " + str(len(generados))
                + " grafos experimentales en datos/grafos_experimentales/.",
                es_error=False,
            )
        except Exception as error:
            self._mostrar_alerta(
                "Error al generar grafos experimentales: " + str(error),
                es_error=True,
            )
        finally:
            self._ocupado = False
            self._vista.establecer_estado_progreso(False)
            self._page.update()

    # Propósito: iniciar la ejecución completa de mediciones en un hilo secundario.
    # Parámetros: ninguno.
    # Resultado esperado: None.
    def manejar_ejecutar_mediciones(self):
        if self._ocupado:
            return
        self._ocupado = True
        self._vista.establecer_estado_progreso(
            True,
            "Iniciando mediciones de Dijkstra (30 repeticiones por grafo)...",
            0.0,
        )
        self._page.update()

        self._page.run_thread(self._ejecutar_mediciones_hilo)

    # Propósito: actualizar la barra de progreso durante la ejecución de mediciones.
    # Parámetros:
    #   paso_actual: número del caso en curso.
    #   total_pasos: total de casos a medir.
    #   mensaje: descripción del caso actual.
    # Resultado esperado: None.
    def _al_progreso_mediciones(self, paso_actual, total_pasos, mensaje):
        fraccion = 0.0
        if total_pasos > 0:
            fraccion = paso_actual / total_pasos
        self._vista.establecer_estado_progreso(
            True,
            mensaje + " (" + str(paso_actual) + "/" + str(total_pasos) + ")...",
            fraccion,
        )
        self._page.update()

    # Propósito: ejecutar el protocolo completo de mediciones en segundo plano y
    # refrescar gráfica, hardware y tabla al finalizar.
    # Parámetros: ninguno.
    # Resultado esperado: None.
    def _ejecutar_mediciones_hilo(self):
        try:
            self._rendimiento_model.ejecutar_mediciones(
                callback_progreso=self._al_progreso_mediciones,
            )
            self.cargar_resultados_existentes()
            self._mostrar_alerta(
                "Mediciones completadas y gráfica actualizada en resultados/.",
                es_error=False,
            )
        except Exception as error:
            self._mostrar_alerta(
                "Error al ejecutar mediciones: " + str(error),
                es_error=True,
            )
        finally:
            self._ocupado = False
            self._vista.establecer_estado_progreso(False)
            self._page.update()

    # Propósito: mostrar una notificación SnackBar al usuario.
    # Parámetros:
    #   mensaje: texto de la notificación.
    #   es_error: True para estilo de error, False para estilo de confirmación.
    # Resultado esperado: None.
    def _mostrar_alerta(self, mensaje, es_error=False):
        mostrar_alerta(self._page, mensaje, es_error)
