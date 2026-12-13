# Integrante 1: Juan Sebastián Huertas Montoya – 2459505
# Integrante 2: Juan Esteban Herrera Jaramillo – 2569084
# Integrante 3: Juan José Cardona Rodríguez – 2569066
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5
#
# Archivo: src/ui/views/rendimiento_view.py
# Propósito: implementar la Vista 3 (Rendimiento) con barra superior de
# metadatos de hardware y botones de ejecución, tarjeta central con gráfica
# comparativa Lineal vs. Heap y badge de aceleración en 500 vértices, y tabla
# inferior con estadísticas de las mediciones.

import flet as ft

from src.ui.theme import (
    COLOR_BORDE,
    COLOR_BORDE_VALIDO,
    COLOR_FONDO_VALIDO,
    COLOR_PRIMARIO,
    COLOR_SUPERFICIE_SUAVE,
    COLOR_TARJETA,
    COLOR_TEXTO_PRINCIPAL,
    COLOR_TEXTO_SECUNDARIO,
    COLOR_VALIDO,
    RADIO_PASTILLA,
    TemaAcademico,
)


class RendimientoView:
    """Vista MVC de la pestaña Rendimiento encargada únicamente de la UI."""

    # Propósito: inicializar los controles de la Vista 3 y enlazar los callbacks
    # explícitos suministrados por RendimientoController.
    # Parámetros:
    #   on_generar_grafos: método del controlador para generar grafos de 50, 100 y 500 nodos.
    #   on_ejecutar_mediciones: método del controlador para correr el protocolo de 30 repeticiones.
    # Resultado esperado: instancia de RendimientoView lista para montarse en MainLayout.
    def __init__(self, on_generar_grafos, on_ejecutar_mediciones):
        self._on_generar_grafos = on_generar_grafos
        self._on_ejecutar_mediciones = on_ejecutar_mediciones

        # Metadatos del equipo (leídos desde resultados/equipo.txt).
        self._texto_equipo_principal = ft.Text(
            value="Entorno de mediciones: cargando resultados/equipo.txt...",
            size=13,
            weight=ft.FontWeight.W_600,
            color=COLOR_TEXTO_PRINCIPAL,
        )
        self._texto_equipo_detalle = ft.Text(
            value="Estructura de datos: lista de adyacencia",
            size=11,
            color=COLOR_TEXTO_SECUNDARIO,
        )

        self._boton_generar = ft.OutlinedButton(
            content=ft.Text("Generar grafos experimentales"),
            icon=ft.Icons.ACCOUNT_TREE_OUTLINED,
            style=ft.ButtonStyle(
                color=COLOR_PRIMARIO,
                side=ft.BorderSide(1, COLOR_BORDE),
                shape=ft.RoundedRectangleBorder(radius=8),
                padding=ft.Padding.symmetric(horizontal=14, vertical=11),
            ),
            on_click=self._al_clic_generar,
        )
        self._boton_medir = ft.FilledButton(
            content=ft.Text("Ejecutar mediciones"),
            icon=ft.Icons.SPEED_ROUNDED,
            bgcolor=COLOR_PRIMARIO,
            color=COLOR_TARJETA,
            style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=8),
                padding=ft.Padding.symmetric(horizontal=16, vertical=12),
            ),
            on_click=self._al_clic_medir,
        )

        # Barra de progreso visible durante generación o mediciones en hilo secundario.
        self._texto_progreso = ft.Text(
            value="",
            size=12,
            color=COLOR_TEXTO_SECUNDARIO,
        )
        self._barra_progreso = ft.ProgressBar(
            value=None,
            color=COLOR_PRIMARIO,
            bgcolor=COLOR_SUPERFICIE_SUAVE,
        )
        self._contenedor_progreso = ft.Column(
            controls=[
                self._texto_progreso,
                self._barra_progreso,
            ],
            spacing=6,
            visible=False,
        )

        # Tarjeta central: gráfica comparativa + badge dinámico de aceleración en 500 vértices.
        self._texto_badge_aceleracion = ft.Text(
            value="Sin datos de 500 vértices",
            size=12,
            weight=ft.FontWeight.W_700,
            color=COLOR_VALIDO,
            no_wrap=True,
        )
        self._badge_aceleracion = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.BOLT_ROUNDED, size=15, color=COLOR_VALIDO),
                    self._texto_badge_aceleracion,
                ],
                spacing=5,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                tight=True,
            ),
            bgcolor=COLOR_FONDO_VALIDO,
            border=ft.Border.all(1, COLOR_BORDE_VALIDO),
            border_radius=RADIO_PASTILLA,
            padding=ft.Padding.symmetric(horizontal=12, vertical=6),
        )
        self._imagen_grafica = ft.Image(
            src="",
            fit=ft.BoxFit.CONTAIN,
            height=330,
            gapless_playback=True,
            visible=False,
        )
        self._texto_sin_grafica = ft.Text(
            value="No se encontró resultados/graficas/tiempos_dijkstra.png. Ejecuta las mediciones para generarla.",
            size=13,
            color=COLOR_TEXTO_SECUNDARIO,
            visible=True,
        )

        # Tarjeta inferior: DataTable comparativa Lineal vs. Heap.
        self._tabla_mediciones = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("Vértices", weight=ft.FontWeight.W_700, size=12), numeric=True),
                ft.DataColumn(ft.Text("Aristas", weight=ft.FontWeight.W_700, size=12), numeric=True),
                ft.DataColumn(
                    ft.Text("Lineal Mediana (ms)", weight=ft.FontWeight.W_700, size=12),
                    numeric=True,
                ),
                ft.DataColumn(
                    ft.Text("Heap Mediana (ms)", weight=ft.FontWeight.W_700, size=12),
                    numeric=True,
                ),
                ft.DataColumn(ft.Text("Promedio / Desv.", weight=ft.FontWeight.W_700, size=12)),
                ft.DataColumn(ft.Text("Mejora", weight=ft.FontWeight.W_700, size=12)),
            ],
            rows=[],
            heading_row_color=COLOR_SUPERFICIE_SUAVE,
            heading_row_height=42,
            data_row_min_height=40,
            data_row_max_height=48,
            column_spacing=24,
            divider_thickness=1,
        )

        self._raiz = self._construir_layout()

    # Propósito: manejar el clic en "Generar grafos experimentales" sin lambdas.
    # Parámetros:
    #   evento: objeto ControlEvent.
    # Resultado esperado: None.
    def _al_clic_generar(self, evento):
        if self._on_generar_grafos is not None:
            self._on_generar_grafos()

    # Propósito: manejar el clic en "Ejecutar mediciones" sin lambdas.
    # Parámetros:
    #   evento: objeto ControlEvent.
    # Resultado esperado: None.
    def _al_clic_medir(self, evento):
        if self._on_ejecutar_mediciones is not None:
            self._on_ejecutar_mediciones()

    # Propósito: ensamblar el layout vertical desplazable de la Vista 3.
    # Parámetros: ninguno.
    # Resultado esperado: instancia de ft.Column raíz.
    def _construir_layout(self):
        barra_superior = TemaAcademico.crear_tarjeta(
            contenido=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Column(
                                controls=[
                                    ft.Text(
                                        value="Entorno de ejecución y control experimental",
                                        size=15,
                                        weight=ft.FontWeight.W_700,
                                        color=COLOR_TEXTO_PRINCIPAL,
                                    ),
                                    self._texto_equipo_principal,
                                    self._texto_equipo_detalle,
                                ],
                                spacing=3,
                                expand=True,
                            ),
                            ft.Row(
                                controls=[
                                    self._boton_generar,
                                    self._boton_medir,
                                ],
                                spacing=10,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    self._contenedor_progreso,
                ],
                spacing=12,
                tight=True,
            ),
            relleno=18,
        )

        tarjeta_grafica = TemaAcademico.crear_tarjeta(
            contenido=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Column(
                                controls=[
                                    ft.Text(
                                        value="Comparación empírica: Dijkstra Lineal O(n²) vs. Heap (heapq)",
                                        size=15,
                                        weight=ft.FontWeight.W_700,
                                        color=COLOR_TEXTO_PRINCIPAL,
                                    ),
                                    ft.Text(
                                        value="Mediana de 30 repeticiones cronometradas con time.perf_counter_ns()",
                                        size=12,
                                        color=COLOR_TEXTO_SECUNDARIO,
                                    ),
                                ],
                                spacing=2,
                            ),
                            self._badge_aceleracion,
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.Divider(height=12, thickness=1, color=COLOR_BORDE),
                    ft.Container(
                        content=ft.Column(
                            controls=[
                                self._imagen_grafica,
                                self._texto_sin_grafica,
                            ],
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        alignment=ft.Alignment(0, 0),
                        padding=ft.Padding.symmetric(vertical=4),
                    ),
                ],
                spacing=8,
                tight=True,
            ),
            relleno=18,
        )

        tarjeta_tabla = TemaAcademico.crear_tarjeta(
            contenido=ft.Column(
                controls=[
                    ft.Text(
                        value="Resumen estadístico por tamaño de grafo",
                        size=15,
                        weight=ft.FontWeight.W_700,
                        color=COLOR_TEXTO_PRINCIPAL,
                    ),
                    ft.Row(
                        controls=[self._tabla_mediciones],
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
                barra_superior,
                tarjeta_grafica,
                tarjeta_tabla,
            ],
            spacing=16,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        )

    # Propósito: devolver el control raíz de la Vista 3 para montarlo en MainLayout.
    # Parámetros: ninguno.
    # Resultado esperado: instancia de ft.Column raíz.
    def obtener_vista(self):
        return self._raiz

    # Propósito: actualizar los metadatos de hardware y entorno mostrados en la barra superior.
    # Parámetros:
    #   info_equipo: diccionario retornado por RendimientoModel.leer_datos_equipo().
    # Resultado esperado: None.
    def mostrar_datos_equipo(self, info_equipo):
        if not info_equipo["existe"]:
            self._texto_equipo_principal.value = "Sin archivo resultados/equipo.txt"
            self._texto_equipo_detalle.value = "Ejecuta las mediciones para registrar los datos del equipo."
            return

        datos = info_equipo["datos"]
        procesador = datos.get("Procesador", "N/D")
        so = datos.get("Sistema operativo", "N/D")
        python_ver = datos.get("Versión de Python", "N/D")
        reps = datos.get("Repeticiones por medición", "30")
        fecha = datos.get("Fecha", "")

        self._texto_equipo_principal.value = (
            "CPU: " + procesador + " · SO: " + so + " · Python " + python_ver
        )
        detalle = "Lista de adyacencia · " + reps + " repeticiones por medición"
        if fecha != "":
            detalle = detalle + " · Fecha: " + fecha
        self._texto_equipo_detalle.value = detalle

    # Propósito: actualizar la imagen base64 de la gráfica comparativa de tiempos.
    # Parámetros:
    #   info_grafica: diccionario retornado por RendimientoModel.obtener_grafica_tiempos().
    # Resultado esperado: None.
    def mostrar_grafica(self, info_grafica):
        if info_grafica["existe"] and info_grafica["base64"] is not None:
            self._imagen_grafica.src = info_grafica["base64"]
            self._imagen_grafica.visible = True
            self._texto_sin_grafica.visible = False
        else:
            self._imagen_grafica.visible = False
            self._texto_sin_grafica.visible = True

    # Propósito: actualizar la tabla comparativa y el badge dinámico de aceleración
    # en 500 vértices.
    # Parámetros:
    #   resumen_comparativo: lista retornada por RendimientoModel.calcular_resumen_comparativo().
    # Resultado esperado: None.
    def mostrar_tabla_y_aceleracion(self, resumen_comparativo):
        nuevas_filas = []
        aceleracion_500 = None

        for fila in resumen_comparativo:
            if fila["vertices"] == 500:
                aceleracion_500 = fila["aceleracion_x"]

            promedio_desv = (
                "L: " + str(round(fila["promedio_lineal_ms"], 3))
                + " ± " + str(round(fila["desviacion_lineal_ms"], 3))
                + " | H: " + str(round(fila["promedio_heap_ms"], 3))
                + " ± " + str(round(fila["desviacion_heap_ms"], 3))
            )
            mejora_texto = str(round(fila["aceleracion_x"], 2)) + "x"

            nuevas_filas.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(
                            ft.Text(
                                value=str(fila["vertices"]),
                                size=12,
                                weight=ft.FontWeight.W_600,
                                color=COLOR_TEXTO_PRINCIPAL,
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                value=str(fila["aristas"]),
                                size=12,
                                color=COLOR_TEXTO_SECUNDARIO,
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                value=str(round(fila["mediana_lineal_ms"], 4)),
                                size=12,
                                color=COLOR_TEXTO_PRINCIPAL,
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                value=str(round(fila["mediana_heap_ms"], 4)),
                                size=12,
                                weight=ft.FontWeight.W_600,
                                color=COLOR_VALIDO,
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                value=promedio_desv,
                                size=11,
                                color=COLOR_TEXTO_SECUNDARIO,
                            )
                        ),
                        ft.DataCell(
                            TemaAcademico.crear_pastilla(
                                texto=mejora_texto,
                                color_texto=COLOR_VALIDO,
                                color_fondo=COLOR_FONDO_VALIDO,
                                color_borde=COLOR_BORDE_VALIDO,
                            )
                        ),
                    ]
                )
            )

        self._tabla_mediciones.rows = nuevas_filas

        if aceleracion_500 is not None and aceleracion_500 > 0:
            valor_redondeado = round(aceleracion_500)
            self._texto_badge_aceleracion.value = (
                "~" + str(valor_redondeado) + "x más rápido con Heap (500 vértices)"
            )
        else:
            self._texto_badge_aceleracion.value = "Sin medición de 500 vértices"

    # Propósito: activar o desactivar la barra de progreso y bloquear ambos botones
    # mientras corre una tarea en segundo plano para evitar doble clic.
    # Parámetros:
    #   ocupado: True mientras se generan grafos o se miden tiempos.
    #   mensaje: texto de progreso actual.
    #   progreso: valor flotante entre 0.0 y 1.0, o None para barra indeterminada.
    # Resultado esperado: None.
    def establecer_estado_progreso(self, ocupado, mensaje="", progreso=None):
        self._contenedor_progreso.visible = bool(ocupado)
        self._texto_progreso.value = mensaje
        self._barra_progreso.value = progreso
        self._boton_generar.disabled = bool(ocupado)
        self._boton_medir.disabled = bool(ocupado)
