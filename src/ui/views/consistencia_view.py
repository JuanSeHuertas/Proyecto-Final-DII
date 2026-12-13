# Integrante 1: Juan Sebastián Huertas Montoya – 2459505
# Integrante 2: Juan Esteban Herrera Jaramillo – 2569084
# Integrante 3: Juan José Cardona Rodríguez – 2569066
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5
#
# Archivo: src/ui/views/consistencia_view.py
# Propósito: implementar la Vista 4 (Consistencia IA) con 3 KPIs superiores
# (precisión global, consultas válidas y selector dinámico de dataset CSV),
# botón para ejecutar la suite de pruebas con ProgressBar, DataTable de
# resultados con badges de validación y AlertDialog de inspección por fila.

import flet as ft

from src.services import prueba_consistencia
from src.ui.theme import (
    COLOR_BORDE,
    COLOR_BORDE_ERROR,
    COLOR_BORDE_VALIDO,
    COLOR_ERROR,
    COLOR_FONDO_ERROR,
    COLOR_FONDO_VALIDO,
    COLOR_PRIMARIO,
    COLOR_SUPERFICIE_SUAVE,
    COLOR_TARJETA,
    COLOR_TEXTO_PRINCIPAL,
    COLOR_TEXTO_SECUNDARIO,
    COLOR_VALIDO,
    RADIO_TARJETA,
    TemaAcademico,
)


class _ManejadorFilaConsistencia:
    """Enlaza el evento de clic de una fila de DataTable con sus datos sin usar lambdas."""

    # Propósito: guardar el callback del controlador y el diccionario de la fila.
    # Parámetros:
    #   callback: método invocado al pulsar la fila.
    #   fila_datos: diccionario con los datos completos de la consulta.
    # Resultado esperado: instancia lista para asignarse a on_select_change.
    def __init__(self, callback, fila_datos):
        self._callback = callback
        self._fila_datos = fila_datos

    # Propósito: responder al clic en la fila y reenviar sus datos al controlador.
    # Parámetros:
    #   evento: ControlEvent emitido por ft.DataRow.
    # Resultado esperado: None.
    def manejar_clic(self, evento):
        if self._callback is not None:
            self._callback(self._fila_datos)


class ConsistenciaView:
    """Vista MVC de la pestaña Consistencia IA encargada únicamente de la UI."""

    # Propósito: inicializar los controles de la Vista 4 y enlazar los callbacks
    # explícitos entregados por ConsistenciaController.
    # Parámetros:
    #   on_cambiar_dataset: método(ruta_csv) al cambiar el dropdown "Dataset activo".
    #   on_ejecutar_suite: método() al pulsar el botón de ejecución.
    #   on_seleccionar_fila: método(fila_datos) al hacer clic en una fila de la tabla.
    #   on_cerrar_dialogo: método() al pulsar "Cerrar" en el AlertDialog.
    # Resultado esperado: instancia de ConsistenciaView lista para montarse en MainLayout.
    def __init__(
        self,
        on_cambiar_dataset,
        on_ejecutar_suite,
        on_seleccionar_fila,
        on_cerrar_dialogo,
    ):
        self._on_cambiar_dataset = on_cambiar_dataset
        self._on_ejecutar_suite = on_ejecutar_suite
        self._on_seleccionar_fila = on_seleccionar_fila
        self._on_cerrar_dialogo = on_cerrar_dialogo

        # KPI 1: Precisión global %.
        self._kpi_precision_valor = ft.Text(
            value="— %",
            size=22,
            weight=ft.FontWeight.W_700,
            color=COLOR_PRIMARIO,
        )
        self._kpi_precision_sub = ft.Text(
            value="Fórmula: correctas / total × 100",
            size=11,
            color=COLOR_TEXTO_SECUNDARIO,
        )

        # KPI 2: Consultas válidas X/Y.
        self._kpi_validas_valor = ft.Text(
            value="— / —",
            size=22,
            weight=ft.FontWeight.W_700,
            color=COLOR_PRIMARIO,
        )
        self._kpi_validas_sub = ft.Text(
            value="Tiempo promedio IA: — s",
            size=11,
            color=COLOR_TEXTO_SECUNDARIO,
        )

        # KPI 3: Dropdown "Dataset activo" poblado desde resultados/prueba_consistencia_*.csv.
        self._dropdown_dataset = ft.Dropdown(
            label="Dataset activo",
            dense=True,
            border_color=COLOR_BORDE,
            focused_border_color=COLOR_PRIMARIO,
            text_size=12,
            on_select=self._al_cambiar_dataset,
        )

        # Botón primario dinámico según el número de consultas en prueba_consistencia.PRUEBAS.
        etiqueta_suite = (
            "Ejecutar suite (" + str(len(prueba_consistencia.PRUEBAS)) + " pruebas)"
        )
        self._boton_ejecutar_suite = ft.FilledButton(
            content=ft.Text(etiqueta_suite),
            icon=ft.Icons.PLAY_ARROW_ROUNDED,
            bgcolor=COLOR_PRIMARIO,
            color=COLOR_TARJETA,
            style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=8),
                padding=ft.Padding.symmetric(horizontal=16, vertical=13),
            ),
            on_click=self._al_clic_ejecutar_suite,
        )

        # Barra de progreso para la ejecución de la suite en hilo secundario.
        self._texto_progreso = ft.Text(
            value="",
            size=12,
            color=COLOR_TEXTO_SECUNDARIO,
        )
        self._barra_progreso = ft.ProgressBar(
            value=0.0,
            color=COLOR_PRIMARIO,
            bgcolor=COLOR_SUPERFICIE_SUAVE,
        )
        self._contenedor_progreso = ft.Container(
            content=ft.Column(
                controls=[
                    self._texto_progreso,
                    self._barra_progreso,
                ],
                spacing=6,
                tight=True,
            ),
            bgcolor=COLOR_TARJETA,
            border=ft.Border.all(1, COLOR_BORDE),
            border_radius=RADIO_TARJETA,
            padding=14,
            visible=False,
        )

        # Tarjeta principal: DataTable de resultados.
        self._texto_subtitulo_tabla = ft.Text(
            value="Haz clic en cualquier fila para inspeccionar la respuesta completa del agente.",
            size=12,
            color=COLOR_TEXTO_SECUNDARIO,
        )
        self._tabla_consistencia = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("#", weight=ft.FontWeight.W_700, size=12), numeric=True),
                ft.DataColumn(ft.Text("Origen → Destino", weight=ft.FontWeight.W_700, size=12)),
                ft.DataColumn(ft.Text("Cambio de peso", weight=ft.FontWeight.W_700, size=12)),
                ft.DataColumn(ft.Text("Ruta Python", weight=ft.FontWeight.W_700, size=12)),
                ft.DataColumn(ft.Text("Costo", weight=ft.FontWeight.W_700, size=12), numeric=True),
                ft.DataColumn(ft.Text("Tiempo IA", weight=ft.FontWeight.W_700, size=12), numeric=True),
                ft.DataColumn(ft.Text("Validación", weight=ft.FontWeight.W_700, size=12)),
            ],
            rows=[],
            heading_row_color=COLOR_SUPERFICIE_SUAVE,
            heading_row_height=42,
            data_row_min_height=40,
            data_row_max_height=46,
            column_spacing=20,
            divider_thickness=1,
        )

        # Referencia al diálogo de detalle para poder cerrarlo limpiamente.
        self._dialogo_actual = None
        self._raiz = self._construir_layout()

    # Propósito: manejar el cambio en el dropdown "Dataset activo" sin lambdas.
    # Parámetros:
    #   evento: ControlEvent del dropdown.
    # Resultado esperado: None.
    def _al_cambiar_dataset(self, evento):
        if self._on_cambiar_dataset is not None:
            self._on_cambiar_dataset(evento.control.value)

    # Propósito: manejar el clic en el botón de ejecución.
    # Parámetros:
    #   evento: ControlEvent del botón.
    # Resultado esperado: None.
    def _al_clic_ejecutar_suite(self, evento):
        if self._on_ejecutar_suite is not None:
            self._on_ejecutar_suite()

    # Propósito: manejar el clic en "Cerrar" dentro del AlertDialog sin lambdas.
    # Parámetros:
    #   evento: ControlEvent del botón del diálogo.
    # Resultado esperado: None.
    def _al_clic_cerrar_dialogo(self, evento):
        if self._on_cerrar_dialogo is not None:
            self._on_cerrar_dialogo()

    # Propósito: ensamblar el layout vertical desplazable de la Vista 4.
    # Parámetros: ninguno.
    # Resultado esperado: instancia de ft.Column raíz.
    def _construir_layout(self):
        tarjeta_precision = TemaAcademico.crear_tarjeta(
            contenido=ft.Column(
                controls=[
                    ft.Text(
                        value="Precisión global %",
                        size=11,
                        weight=ft.FontWeight.W_600,
                        color=COLOR_TEXTO_SECUNDARIO,
                    ),
                    self._kpi_precision_valor,
                    self._kpi_precision_sub,
                ],
                spacing=4,
                tight=True,
            ),
            relleno=16,
            expandir=True,
        )

        tarjeta_validas = TemaAcademico.crear_tarjeta(
            contenido=ft.Column(
                controls=[
                    ft.Text(
                        value="Consultas válidas X/Y",
                        size=11,
                        weight=ft.FontWeight.W_600,
                        color=COLOR_TEXTO_SECUNDARIO,
                    ),
                    self._kpi_validas_valor,
                    self._kpi_validas_sub,
                ],
                spacing=4,
                tight=True,
            ),
            relleno=16,
            expandir=True,
        )

        tarjeta_dataset = TemaAcademico.crear_tarjeta(
            contenido=ft.Column(
                controls=[
                    ft.Text(
                        value="Dataset activo (resultados/prueba_consistencia_*.csv)",
                        size=11,
                        weight=ft.FontWeight.W_600,
                        color=COLOR_TEXTO_SECUNDARIO,
                    ),
                    self._dropdown_dataset,
                ],
                spacing=6,
                tight=True,
            ),
            relleno=14,
            expandir=True,
        )

        fila_superior = ft.Row(
            controls=[
                tarjeta_precision,
                tarjeta_validas,
                tarjeta_dataset,
                self._boton_ejecutar_suite,
            ],
            spacing=14,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

        tarjeta_tabla = TemaAcademico.crear_tarjeta(
            contenido=ft.Column(
                controls=[
                    ft.Column(
                        controls=[
                            ft.Text(
                                value="Detalle de consultas de consistencia (Python vs. Agente IA)",
                                size=15,
                                weight=ft.FontWeight.W_700,
                                color=COLOR_TEXTO_PRINCIPAL,
                            ),
                            self._texto_subtitulo_tabla,
                        ],
                        spacing=2,
                    ),
                    ft.Row(
                        controls=[self._tabla_consistencia],
                        scroll=ft.ScrollMode.AUTO,
                    ),
                ],
                spacing=12,
                tight=True,
            ),
            relleno=18,
        )

        return ft.Column(
            controls=[
                fila_superior,
                self._contenedor_progreso,
                tarjeta_tabla,
            ],
            spacing=16,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        )

    # Propósito: devolver el control raíz de la Vista 4 para montarlo en MainLayout.
    # Parámetros: ninguno.
    # Resultado esperado: instancia de ft.Column raíz.
    def obtener_vista(self):
        return self._raiz

    # Propósito: poblar el dropdown "Dataset activo" con los archivos descubiertos.
    # Parámetros:
    #   archivos: lista de dicts retornada por ConsistenciaModel.listar_archivos_consistencia().
    #   ruta_seleccionada: ruta del CSV que debe quedar seleccionado.
    # Resultado esperado: None.
    def poblar_datasets(self, archivos, ruta_seleccionada=None):
        opciones = []
        rutas_validas = set()
        primera_ruta = None
        for item in archivos:
            ruta = item["ruta"]
            rutas_validas.add(ruta)
            if primera_ruta is None:
                primera_ruta = ruta
            opciones.append(ft.dropdown.Option(key=ruta, text=item["etiqueta"]))

        self._dropdown_dataset.options = opciones
        if ruta_seleccionada is not None and ruta_seleccionada in rutas_validas:
            self._dropdown_dataset.value = ruta_seleccionada
        else:
            self._dropdown_dataset.value = primera_ruta

    # Propósito: devolver la ruta CSV actualmente seleccionada en el dropdown.
    # Parámetros: ninguno.
    # Resultado esperado: cadena con la ruta del archivo CSV o None.
    def obtener_dataset_seleccionado(self):
        return self._dropdown_dataset.value

    # Propósito: mostrar las métricas KPI y poblar las filas del DataTable con un
    # reporte de consistencia cargado.
    # Parámetros:
    #   reporte: diccionario retornado por ConsistenciaModel.cargar_reporte_csv().
    # Resultado esperado: None.
    def mostrar_reporte(self, reporte):
        precision = reporte["precision_porcentaje"]
        correctas = reporte["correctas"]
        total = reporte["total"]
        promedio_ia_s = round(reporte["tiempo_total_promedio_ms"] / 1000.0, 2)

        self._kpi_precision_valor.value = str(precision) + " %"
        if total == 0:
            self._kpi_precision_valor.color = COLOR_TEXTO_SECUNDARIO
        elif precision >= 80.0:
            self._kpi_precision_valor.color = COLOR_VALIDO
        else:
            self._kpi_precision_valor.color = COLOR_ERROR

        self._kpi_validas_valor.value = str(correctas) + " / " + str(total)
        self._kpi_validas_sub.value = (
            "Tiempo promedio IA: " + str(promedio_ia_s) + " s · "
            + "Dijkstra: " + str(reporte["tiempo_dijkstra_promedio_ms"]) + " ms"
        )

        nuevas_filas = []
        for fila in reporte["filas"]:
            es_correcto = fila["validacion"] == "correcto"
            if es_correcto:
                badge_validacion = TemaAcademico.crear_pastilla(
                    texto="Correcto",
                    color_texto=COLOR_VALIDO,
                    color_fondo=COLOR_FONDO_VALIDO,
                    color_borde=COLOR_BORDE_VALIDO,
                    icono=ft.Icons.CHECK_CIRCLE_OUTLINE_ROUNDED,
                )
            else:
                badge_validacion = TemaAcademico.crear_pastilla(
                    texto="Incorrecto",
                    color_texto=COLOR_ERROR,
                    color_fondo=COLOR_FONDO_ERROR,
                    color_borde=COLOR_BORDE_ERROR,
                    icono=ft.Icons.CANCEL_OUTLINED,
                )

            origen_destino = fila["origen"] + " → " + fila["destino"]
            ruta_visual = fila["ruta_python"].replace("->", "→")
            costo_texto = str(fila["costo_python"]) + " m"
            tiempo_ia_texto = str(round(fila["tiempo_total_ms"] / 1000.0, 2)) + " s"

            manejador = _ManejadorFilaConsistencia(self._on_seleccionar_fila, fila)
            nuevas_filas.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(
                            ft.Text(
                                value=str(fila["consulta_num"]),
                                size=12,
                                weight=ft.FontWeight.W_600,
                                color=COLOR_TEXTO_PRINCIPAL,
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                value=origen_destino,
                                size=12,
                                weight=ft.FontWeight.W_600,
                                color=COLOR_PRIMARIO,
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                value=fila["cambios_de_peso"],
                                size=12,
                                color=COLOR_TEXTO_SECUNDARIO,
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                value=ruta_visual,
                                size=12,
                                color=COLOR_TEXTO_PRINCIPAL,
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                value=costo_texto,
                                size=12,
                                weight=ft.FontWeight.W_600,
                                color=COLOR_TEXTO_PRINCIPAL,
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                value=tiempo_ia_texto,
                                size=12,
                                color=COLOR_TEXTO_SECUNDARIO,
                            )
                        ),
                        ft.DataCell(badge_validacion),
                    ],
                    on_select_change=manejador.manejar_clic,
                )
            )

        self._tabla_consistencia.rows = nuevas_filas

    # Propósito: construir un AlertDialog limpio con el detalle completo de una
    # consulta para inspeccionar la respuesta del agente durante la sustentación.
    # Parámetros:
    #   fila_datos: diccionario con los campos completos de la fila seleccionada.
    # Resultado esperado: instancia de ft.AlertDialog lista para abrirse en page.
    def construir_dialogo_detalle(self, fila_datos):
        es_correcto = fila_datos["validacion"] == "correcto"
        if es_correcto:
            badge = TemaAcademico.crear_pastilla(
                texto="Validación: Correcto",
                color_texto=COLOR_VALIDO,
                color_fondo=COLOR_FONDO_VALIDO,
                color_borde=COLOR_BORDE_VALIDO,
                icono=ft.Icons.CHECK_CIRCLE_OUTLINE_ROUNDED,
            )
        else:
            badge = TemaAcademico.crear_pastilla(
                texto="Validación: Incorrecto",
                color_texto=COLOR_ERROR,
                color_fondo=COLOR_FONDO_ERROR,
                color_borde=COLOR_BORDE_ERROR,
                icono=ft.Icons.CANCEL_OUTLINED,
            )

        ruta_visual = fila_datos["ruta_python"].replace("->", "→")
        tiempo_ia_s = round(fila_datos["tiempo_total_ms"] / 1000.0, 2)

        contenido = ft.Container(
            content=ft.Column(
                controls=[
                    badge,
                    ft.Text(
                        value="Consulta: " + fila_datos["consulta"],
                        size=13,
                        weight=ft.FontWeight.W_600,
                        color=COLOR_TEXTO_PRINCIPAL,
                    ),
                    ft.Text(
                        value=(
                            "Par: " + fila_datos["origen"] + " → " + fila_datos["destino"]
                            + " · Cambio de peso: " + fila_datos["cambios_de_peso"]
                        ),
                        size=12,
                        color=COLOR_TEXTO_SECUNDARIO,
                    ),
                    ft.Text(
                        value=(
                            "Python calculó: " + ruta_visual
                            + " (" + str(fila_datos["costo_python"]) + " m) · "
                            + "Dijkstra: " + str(fila_datos["tiempo_dijkstra_ms"]) + " ms · "
                            + "Agente: " + str(tiempo_ia_s) + " s"
                        ),
                        size=12,
                        weight=ft.FontWeight.W_600,
                        color=COLOR_PRIMARIO,
                    ),
                    ft.Divider(height=8, thickness=1, color=COLOR_BORDE),
                    ft.Text(
                        value="Respuesta completa del agente IA:",
                        size=12,
                        weight=ft.FontWeight.W_700,
                        color=COLOR_TEXTO_PRINCIPAL,
                    ),
                    ft.Container(
                        content=ft.Column(
                            controls=[
                                ft.Text(
                                    value=fila_datos["respuesta_agente"],
                                    size=13,
                                    color=COLOR_TEXTO_PRINCIPAL,
                                    selectable=True,
                                ),
                            ],
                            scroll=ft.ScrollMode.AUTO,
                        ),
                        bgcolor=COLOR_SUPERFICIE_SUAVE,
                        border=ft.Border.all(1, COLOR_BORDE),
                        border_radius=8,
                        padding=12,
                        height=170,
                    ),
                ],
                spacing=8,
                tight=True,
            ),
            width=580,
        )

        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text(
                value="Inspección de consulta #" + str(fila_datos["consulta_num"]),
                size=16,
                weight=ft.FontWeight.W_700,
                color=COLOR_PRIMARIO,
            ),
            content=contenido,
            actions=[
                ft.TextButton(
                    content=ft.Text("Cerrar"),
                    on_click=self._al_clic_cerrar_dialogo,
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self._dialogo_actual = dialogo
        return dialogo

    # Propósito: devolver la instancia del último AlertDialog construido.
    # Parámetros: ninguno.
    # Resultado esperado: instancia de ft.AlertDialog o None.
    def obtener_dialogo_actual(self):
        return self._dialogo_actual

    # Propósito: mostrar u ocultar la barra de progreso y bloquear controles
    # mientras corre la suite de pruebas en segundo plano.
    # Parámetros:
    #   ocupado: True mientras la suite está ejecutándose.
    #   mensaje: texto descriptivo del progreso.
    #   progreso: valor entre 0.0 y 1.0, o None.
    # Resultado esperado: None.
    def establecer_estado_progreso(self, ocupado, mensaje="", progreso=None):
        self._contenedor_progreso.visible = bool(ocupado)
        self._texto_progreso.value = mensaje
        self._barra_progreso.value = progreso
        self._boton_ejecutar_suite.disabled = bool(ocupado)
        self._dropdown_dataset.disabled = bool(ocupado)
