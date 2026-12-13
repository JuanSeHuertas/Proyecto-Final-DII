# Integrante 1: Juan Sebastián Huertas Montoya – 2459505
# Integrante 2: Juan Esteban Herrera Jaramillo – 2569084
# Integrante 3: Juan José Cardona Rodríguez – 2569066
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5
#
# Archivo: src/ui/views/dijkstra_view.py
# Propósito: implementar la Vista 1 (Dijkstra) con diseño de dos columnas:
# panel izquierdo fijo (330px) para configurar ruta y modificar pesos, y panel
# derecho flexible con 4 tarjetas KPI, visualización del grafo en Matplotlib y
# tabla de resultados detallados de Dijkstra.

import flet as ft

from src.ui.theme import (
    COLOR_BORDE,
    COLOR_BORDE_ERROR,
    COLOR_ERROR,
    COLOR_FONDO_ERROR,
    COLOR_PRIMARIO,
    COLOR_RUTA_OPTIMA,
    COLOR_SUPERFICIE_SUAVE,
    COLOR_TARJETA,
    COLOR_TEXTO_PRINCIPAL,
    COLOR_TEXTO_SECUNDARIO,
    COLOR_VALIDO,
    RADIO_TARJETA,
    TemaAcademico,
)


ANCHO_COLUMNA_IZQUIERDA = 330


class DijkstraView:
    """Vista MVC de la pestaña Dijkstra encargada únicamente de la interfaz."""

    # Propósito: inicializar los controles de la vista Dijkstra y enlazar los
    # callbacks explícitos entregados por DijkstraController.
    # Parámetros:
    #   on_calcular: método del controlador para calcular la ruta óptima.
    #   on_cargar_csv: método del controlador para abrir el selector de CSV.
    #   on_aplicar_cambio: método del controlador para aplicar un nuevo peso.
    #   on_restaurar_grafo: método del controlador para restaurar el grafo original.
    #   on_exportar_png: método del controlador para abrir el guardado de PNG.
    #   on_seleccionar_arista: método opcional al cambiar la arista seleccionada.
    # Resultado esperado: instancia de DijkstraView lista para incrustarse en MainLayout.
    def __init__(
        self,
        on_calcular,
        on_cargar_csv,
        on_aplicar_cambio,
        on_restaurar_grafo,
        on_exportar_png,
        on_seleccionar_arista=None,
    ):
        self._on_calcular = on_calcular
        self._on_cargar_csv = on_cargar_csv
        self._on_aplicar_cambio = on_aplicar_cambio
        self._on_restaurar_grafo = on_restaurar_grafo
        self._on_exportar_png = on_exportar_png
        self._on_seleccionar_arista = on_seleccionar_arista

        # Controles de la Tarjeta 1: Configuración de ruta.
        self._dropdown_origen = ft.Dropdown(
            label="Origen",
            dense=True,
            border_color=COLOR_BORDE,
            focused_border_color=COLOR_PRIMARIO,
            text_size=13,
            expand=True,
        )
        self._dropdown_destino = ft.Dropdown(
            label="Destino",
            dense=True,
            border_color=COLOR_BORDE,
            focused_border_color=COLOR_PRIMARIO,
            text_size=13,
            expand=True,
        )
        self._selector_version = ft.RadioGroup(
            value="heap",
            content=ft.Column(
                controls=[
                    ft.Radio(value="lineal", label="Lineal O(n²)"),
                    ft.Radio(value="heap", label="Heap (heapq)"),
                ],
                spacing=2,
            ),
        )
        self._boton_calcular = ft.FilledButton(
            content=ft.Text("Calcular ruta óptima"),
            icon=ft.Icons.PLAY_ARROW_ROUNDED,
            bgcolor=COLOR_PRIMARIO,
            color=COLOR_TARJETA,
            style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=8),
                padding=ft.Padding.symmetric(horizontal=14, vertical=12),
            ),
            on_click=self._al_clic_calcular,
            width=ANCHO_COLUMNA_IZQUIERDA,
        )
        self._boton_cargar_csv = ft.OutlinedButton(
            content=ft.Text("Cargar grafo CSV"),
            icon=ft.Icons.UPLOAD_FILE_OUTLINED,
            style=ft.ButtonStyle(
                color=COLOR_PRIMARIO,
                side=ft.BorderSide(1, COLOR_BORDE),
                shape=ft.RoundedRectangleBorder(radius=8),
                padding=ft.Padding.symmetric(horizontal=14, vertical=11),
            ),
            on_click=self._al_clic_cargar_csv,
            width=ANCHO_COLUMNA_IZQUIERDA,
        )

        # Controles de la Tarjeta 2: Modificar pesos (pruebas controladas).
        self._dropdown_arista = ft.Dropdown(
            label="Arista",
            dense=True,
            border_color=COLOR_BORDE,
            focused_border_color=COLOR_PRIMARIO,
            text_size=13,
            on_select=self._al_cambiar_arista,
        )
        self._campo_nuevo_peso = ft.TextField(
            label="Nuevo peso (m)",
            hint_text="Ej: 500",
            dense=True,
            border_color=COLOR_BORDE,
            focused_border_color=COLOR_PRIMARIO,
            keyboard_type=ft.KeyboardType.NUMBER,
            text_size=13,
            on_submit=self._al_clic_aplicar_cambio,
        )
        self._boton_aplicar_cambio = ft.FilledButton(
            content=ft.Text("Aplicar cambio"),
            icon=ft.Icons.EDIT_ROAD_OUTLINED,
            bgcolor=COLOR_PRIMARIO,
            color=COLOR_TARJETA,
            style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=8),
                padding=ft.Padding.symmetric(horizontal=14, vertical=12),
            ),
            on_click=self._al_clic_aplicar_cambio,
            width=ANCHO_COLUMNA_IZQUIERDA,
        )
        self._boton_restaurar = ft.OutlinedButton(
            content=ft.Text("Restaurar grafo original"),
            icon=ft.Icons.RESTORE_ROUNDED,
            style=ft.ButtonStyle(
                color=COLOR_ERROR,
                side=ft.BorderSide(1, COLOR_BORDE_ERROR),
                shape=ft.RoundedRectangleBorder(radius=8),
                padding=ft.Padding.symmetric(horizontal=14, vertical=11),
            ),
            on_click=self._al_clic_restaurar,
            width=ANCHO_COLUMNA_IZQUIERDA,
        )

        # Controles de los 4 KPIs superiores.
        self._kpi_ruta_valor = ft.Text(
            value="—",
            size=15,
            weight=ft.FontWeight.W_700,
            color=COLOR_RUTA_OPTIMA,
        )
        self._kpi_ruta_sub = ft.Text(
            value="Camino de menor costo",
            size=11,
            color=COLOR_TEXTO_SECUNDARIO,
        )
        self._kpi_costo_valor = ft.Text(
            value="—",
            size=20,
            weight=ft.FontWeight.W_700,
            color=COLOR_PRIMARIO,
        )
        self._kpi_costo_sub = ft.Text(
            value="Tiempo: — ms",
            size=11,
            color=COLOR_TEXTO_SECUNDARIO,
        )
        self._kpi_nodos_valor = ft.Text(
            value="—",
            size=20,
            weight=ft.FontWeight.W_700,
            color=COLOR_PRIMARIO,
        )
        self._kpi_nodos_sub = ft.Text(
            value="Vértices fijados en S",
            size=11,
            color=COLOR_TEXTO_SECUNDARIO,
        )
        self._kpi_relajaciones_valor = ft.Text(
            value="—",
            size=20,
            weight=ft.FontWeight.W_700,
            color=COLOR_PRIMARIO,
        )
        self._kpi_relajaciones_sub = ft.Text(
            value="Actualizaciones de distancia",
            size=11,
            color=COLOR_TEXTO_SECUNDARIO,
        )

        # Banner de advertencia para destino inalcanzable.
        self._texto_banner_inalcanzable = ft.Text(
            value="El destino seleccionado no es alcanzable desde el origen.",
            size=13,
            weight=ft.FontWeight.W_600,
            color=COLOR_ERROR,
        )
        self._banner_inalcanzable = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.WARNING_AMBER_ROUNDED, size=20, color=COLOR_ERROR),
                    self._texto_banner_inalcanzable,
                ],
                spacing=10,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            bgcolor=COLOR_FONDO_ERROR,
            border=ft.Border.all(1, COLOR_BORDE_ERROR),
            border_radius=RADIO_TARJETA,
            padding=ft.Padding.symmetric(horizontal=16, vertical=12),
            visible=False,
        )

        # Controles de la tarjeta central: Visualización del grafo.
        self._texto_subtitulo_grafica = ft.Text(
            value="Ruta óptima resaltada en rojo (#DC2626)",
            size=12,
            color=COLOR_TEXTO_SECUNDARIO,
        )
        self._boton_exportar_png = ft.OutlinedButton(
            content=ft.Text("Exportar PNG"),
            icon=ft.Icons.DOWNLOAD_OUTLINED,
            style=ft.ButtonStyle(
                color=COLOR_PRIMARIO,
                side=ft.BorderSide(1, COLOR_BORDE),
                shape=ft.RoundedRectangleBorder(radius=8),
                padding=ft.Padding.symmetric(horizontal=12, vertical=8),
            ),
            on_click=self._al_clic_exportar_png,
        )
        self._imagen_grafo = ft.Image(
            src="",
            fit=ft.BoxFit.CONTAIN,
            height=340,
            gapless_playback=True,
        )

        # Controles de la tarjeta inferior: DataTable de resultados detallados.
        self._tabla_resultados = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("Nodo", weight=ft.FontWeight.W_700, size=12)),
                ft.DataColumn(
                    ft.Text("Distancia conocida (m)", weight=ft.FontWeight.W_700, size=12),
                    numeric=True,
                ),
                ft.DataColumn(ft.Text("Predecesor", weight=ft.FontWeight.W_700, size=12)),
                ft.DataColumn(
                    ft.Text("Orden de selección", weight=ft.FontWeight.W_700, size=12)
                ),
            ],
            rows=[],
            heading_row_color=COLOR_SUPERFICIE_SUAVE,
            heading_row_height=40,
            data_row_min_height=36,
            data_row_max_height=42,
            column_spacing=28,
            divider_thickness=1,
        )

        self._raiz = self._construir_layout()

    # Propósito: manejar el clic en "Calcular ruta óptima" sin lambdas.
    # Parámetros:
    #   evento: objeto ControlEvent emitido por el botón.
    # Resultado esperado: None.
    def _al_clic_calcular(self, evento):
        if self._on_calcular is not None:
            self._on_calcular()

    # Propósito: manejar el clic en "Cargar grafo CSV" sin lambdas.
    # Parámetros:
    #   evento: objeto ControlEvent emitido por el botón.
    # Resultado esperado: None.
    def _al_clic_cargar_csv(self, evento):
        if self._on_cargar_csv is not None:
            self._on_cargar_csv()

    # Propósito: manejar el cambio de selección en el dropdown de aristas.
    # Parámetros:
    #   evento: objeto ControlEvent emitido por el dropdown.
    # Resultado esperado: None.
    def _al_cambiar_arista(self, evento):
        if self._on_seleccionar_arista is not None:
            self._on_seleccionar_arista(evento.control.value)

    # Propósito: manejar el clic o envío de teclado para "Aplicar cambio".
    # Parámetros:
    #   evento: objeto ControlEvent emitido por el botón o campo de texto.
    # Resultado esperado: None.
    def _al_clic_aplicar_cambio(self, evento):
        if self._on_aplicar_cambio is not None:
            self._on_aplicar_cambio()

    # Propósito: manejar el clic en "Restaurar grafo original".
    # Parámetros:
    #   evento: objeto ControlEvent emitido por el botón.
    # Resultado esperado: None.
    def _al_clic_restaurar(self, evento):
        if self._on_restaurar_grafo is not None:
            self._on_restaurar_grafo()

    # Propósito: manejar el clic en "Exportar PNG".
    # Parámetros:
    #   evento: objeto ControlEvent emitido por el botón.
    # Resultado esperado: None.
    def _al_clic_exportar_png(self, evento):
        if self._on_exportar_png is not None:
            self._on_exportar_png()

    # Propósito: construir una tarjeta KPI compacta con título, valor principal
    # y subtítulo explicativo.
    # Parámetros:
    #   titulo: etiqueta superior del indicador.
    #   control_valor: control ft.Text con el valor principal.
    #   control_subtitulo: control ft.Text con el dato complementario.
    # Resultado esperado: instancia de ft.Container estilizada como tarjeta KPI.
    def _crear_tarjeta_kpi(self, titulo, control_valor, control_subtitulo):
        contenido = ft.Column(
            controls=[
                ft.Text(
                    value=titulo,
                    size=11,
                    weight=ft.FontWeight.W_600,
                    color=COLOR_TEXTO_SECUNDARIO,
                ),
                control_valor,
                control_subtitulo,
            ],
            spacing=4,
            tight=True,
        )
        return TemaAcademico.crear_tarjeta(contenido=contenido, relleno=14, expandir=True)

    # Propósito: construir la Tarjeta 1 ("Configuración de ruta") del panel izquierdo.
    # Parámetros: ninguno.
    # Resultado esperado: tarjeta de Flet con selectores de ruta, versión y botones.
    def _construir_tarjeta_configuracion(self):
        contenido = ft.Column(
            controls=[
                ft.Text(
                    value="Configuración de ruta",
                    size=14,
                    weight=ft.FontWeight.W_700,
                    color=COLOR_TEXTO_PRINCIPAL,
                ),
                ft.Row(
                    controls=[
                        self._dropdown_origen,
                        self._dropdown_destino,
                    ],
                    spacing=10,
                ),
                ft.Text(
                    value="Versión del algoritmo",
                    size=12,
                    weight=ft.FontWeight.W_600,
                    color=COLOR_TEXTO_SECUNDARIO,
                ),
                self._selector_version,
                self._boton_calcular,
                self._boton_cargar_csv,
            ],
            spacing=12,
            tight=True,
        )
        return TemaAcademico.crear_tarjeta(contenido=contenido, relleno=16)

    # Propósito: construir la Tarjeta 2 ("Modificar pesos (pruebas controladas)")
    # del panel izquierdo.
    # Parámetros: ninguno.
    # Resultado esperado: tarjeta de Flet con selector de arista, campo y acciones.
    def _construir_tarjeta_modificar_pesos(self):
        contenido = ft.Column(
            controls=[
                ft.Text(
                    value="Modificar pesos (pruebas controladas)",
                    size=14,
                    weight=ft.FontWeight.W_700,
                    color=COLOR_TEXTO_PRINCIPAL,
                ),
                self._dropdown_arista,
                self._campo_nuevo_peso,
                self._boton_aplicar_cambio,
                self._boton_restaurar,
            ],
            spacing=12,
            tight=True,
        )
        return TemaAcademico.crear_tarjeta(contenido=contenido, relleno=16)

    # Propósito: construir el panel derecho flexible con KPIs, banner de alerta,
    # tarjeta de visualización del grafo y tabla de resultados detallados.
    # Parámetros: ninguno.
    # Resultado esperado: control ft.Column desplazable verticalmente.
    def _construir_columna_derecha(self):
        fila_kpis = ft.Row(
            controls=[
                self._crear_tarjeta_kpi(
                    "Ruta óptima",
                    self._kpi_ruta_valor,
                    self._kpi_ruta_sub,
                ),
                self._crear_tarjeta_kpi(
                    "Costo total",
                    self._kpi_costo_valor,
                    self._kpi_costo_sub,
                ),
                self._crear_tarjeta_kpi(
                    "Nodos extraídos",
                    self._kpi_nodos_valor,
                    self._kpi_nodos_sub,
                ),
                self._crear_tarjeta_kpi(
                    "Relajaciones exitosas",
                    self._kpi_relajaciones_valor,
                    self._kpi_relajaciones_sub,
                ),
            ],
            spacing=12,
        )

        encabezado_grafica = ft.Row(
            controls=[
                ft.Column(
                    controls=[
                        ft.Text(
                            value="Visualización del grafo",
                            size=15,
                            weight=ft.FontWeight.W_700,
                            color=COLOR_TEXTO_PRINCIPAL,
                        ),
                        self._texto_subtitulo_grafica,
                    ],
                    spacing=2,
                ),
                self._boton_exportar_png,
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

        tarjeta_grafica = TemaAcademico.crear_tarjeta(
            contenido=ft.Column(
                controls=[
                    encabezado_grafica,
                    ft.Divider(height=12, thickness=1, color=COLOR_BORDE),
                    ft.Container(
                        content=self._imagen_grafo,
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
                        value="Resultados detallados de Dijkstra",
                        size=15,
                        weight=ft.FontWeight.W_700,
                        color=COLOR_TEXTO_PRINCIPAL,
                    ),
                    ft.Row(
                        controls=[self._tabla_resultados],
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
                fila_kpis,
                self._banner_inalcanzable,
                tarjeta_grafica,
                tarjeta_tabla,
            ],
            spacing=16,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        )

    # Propósito: ensamblar el layout de dos columnas responsivo de la Vista 1.
    # Parámetros: ninguno.
    # Resultado esperado: instancia de ft.Row raíz de la vista Dijkstra.
    def _construir_layout(self):
        columna_izquierda = ft.Container(
            content=ft.Column(
                controls=[
                    self._construir_tarjeta_configuracion(),
                    self._construir_tarjeta_modificar_pesos(),
                ],
                spacing=16,
                scroll=ft.ScrollMode.AUTO,
            ),
            width=ANCHO_COLUMNA_IZQUIERDA,
        )

        columna_derecha = self._construir_columna_derecha()

        return ft.Row(
            controls=[
                columna_izquierda,
                columna_derecha,
            ],
            spacing=20,
            vertical_alignment=ft.CrossAxisAlignment.START,
            expand=True,
        )

    # Propósito: devolver el control raíz de la vista para montarlo en MainLayout.
    # Parámetros: ninguno.
    # Resultado esperado: instancia de ft.Row raíz.
    def obtener_vista(self):
        return self._raiz

    # Propósito: poblar los dropdowns de Origen y Destino con los vértices activos
    # y mostrar la descripción institucional cuando el vértice pertenezca al grafo original.
    # Parámetros:
    #   vertices: lista ordenada de etiquetas de vértices.
    #   significados: diccionario {vertice: descripcion}.
    #   origen_seleccionado: vértice a marcar en el dropdown de Origen.
    #   destino_seleccionado: vértice a marcar en el dropdown de Destino.
    # Resultado esperado: None.
    def poblar_nodos(self, vertices, significados, origen_seleccionado, destino_seleccionado):
        opciones_origen = []
        opciones_destino = []
        for vertice in vertices:
            if vertice in significados:
                etiqueta = vertice + " · " + significados[vertice]
            else:
                etiqueta = vertice
            opciones_origen.append(ft.dropdown.Option(key=vertice, text=etiqueta))
            opciones_destino.append(ft.dropdown.Option(key=vertice, text=etiqueta))

        self._dropdown_origen.options = opciones_origen
        self._dropdown_destino.options = opciones_destino
        self._dropdown_origen.value = origen_seleccionado
        self._dropdown_destino.value = destino_seleccionado

    # Propósito: poblar el dropdown de aristas con sus pesos actuales.
    # Parámetros:
    #   aristas_con_estado: lista de dicts con u, v, peso_actual y modificada.
    #   clave_seleccionada: clave "u|v" que debe permanecer seleccionada (opcional).
    # Resultado esperado: None.
    def poblar_aristas(self, aristas_con_estado, clave_seleccionada=None):
        opciones = []
        primera_clave = None
        claves_validas = set()
        for arista in aristas_con_estado:
            u = arista["u"]
            v = arista["v"]
            peso = arista["peso_actual"]
            clave = u + "|" + v
            claves_validas.add(clave)
            if primera_clave is None:
                primera_clave = clave
            sufijo = ""
            if arista["modificada"]:
                sufijo = " *"
            etiqueta = u + " — " + v + " (" + str(peso) + " m)" + sufijo
            opciones.append(ft.dropdown.Option(key=clave, text=etiqueta))

        self._dropdown_arista.options = opciones
        if clave_seleccionada is not None and clave_seleccionada in claves_validas:
            self._dropdown_arista.value = clave_seleccionada
        else:
            self._dropdown_arista.value = primera_clave

    # Propósito: actualizar el valor sugerido en el campo "Nuevo peso (m)".
    # Parámetros:
    #   peso_texto: texto numérico a mostrar en el campo.
    # Resultado esperado: None.
    def establecer_texto_peso(self, peso_texto):
        self._campo_nuevo_peso.value = str(peso_texto)

    # Propósito: leer el vértice de origen seleccionado actualmente.
    # Parámetros: ninguno.
    # Resultado esperado: cadena del vértice de origen o None.
    def obtener_origen_seleccionado(self):
        return self._dropdown_origen.value

    # Propósito: leer el vértice de destino seleccionado actualmente.
    # Parámetros: ninguno.
    # Resultado esperado: cadena del vértice de destino o None.
    def obtener_destino_seleccionado(self):
        return self._dropdown_destino.value

    # Propósito: leer la versión de Dijkstra seleccionada ("lineal" o "heap").
    # Parámetros: ninguno.
    # Resultado esperado: "lineal" o "heap".
    def obtener_version_seleccionada(self):
        if self._selector_version.value is None:
            return "heap"
        return self._selector_version.value

    # Propósito: leer la clave "u|v" de la arista seleccionada en el dropdown.
    # Parámetros: ninguno.
    # Resultado esperado: cadena "u|v" o None.
    def obtener_arista_seleccionada(self):
        return self._dropdown_arista.value

    # Propósito: leer el texto ingresado por el usuario en "Nuevo peso (m)".
    # Parámetros: ninguno.
    # Resultado esperado: cadena cruda del campo de texto.
    def obtener_texto_nuevo_peso(self):
        if self._campo_nuevo_peso.value is None:
            return ""
        return self._campo_nuevo_peso.value.strip()

    # Propósito: actualizar los 4 KPIs, el banner de destino inalcanzable, la
    # imagen base64 del grafo y la tabla detallada con un resultado de Dijkstra.
    # Parámetros:
    #   resultado: diccionario devuelto por DijkstraModel.ejecutar_dijkstra().
    #   imagen_base64: cadena PNG codificada en base64.
    #   filas_tabla: lista de dicts con nodo, distancia_texto, predecesor, orden_texto, en_ruta.
    # Resultado esperado: None.
    def mostrar_resultado(self, resultado, imagen_base64, filas_tabla):
        tiempo_ms = resultado.get("tiempo_ms", 0.0)
        version = resultado.get("version", "heap")
        if version == "heap":
            etiqueta_version = "Heap (heapq)"
        else:
            etiqueta_version = "Lineal O(n²)"

        tiempo_texto = str(round(tiempo_ms, 4)) + " ms"

        if resultado["costo"] is None:
            self._kpi_ruta_valor.value = "Sin ruta"
            self._kpi_ruta_valor.color = COLOR_ERROR
            self._kpi_ruta_sub.value = (
                "No existe camino " + resultado["origen"] + " → " + resultado["destino"]
            )
            self._kpi_costo_valor.value = "∞"
            self._kpi_costo_valor.color = COLOR_ERROR
            self._kpi_costo_sub.value = "Tiempo: " + tiempo_texto + " · " + etiqueta_version
            self._texto_banner_inalcanzable.value = (
                "Destino inalcanzable: no existe ningún camino entre "
                + resultado["origen"] + " y " + resultado["destino"] + " en el grafo activo."
            )
            self._banner_inalcanzable.visible = True
            self._texto_subtitulo_grafica.value = (
                "Sin ruta disponible · Calculado en " + tiempo_texto + " (" + etiqueta_version + ")"
            )
        else:
            ruta_texto = " → ".join(resultado["ruta"])
            self._kpi_ruta_valor.value = ruta_texto
            self._kpi_ruta_valor.color = COLOR_RUTA_OPTIMA
            self._kpi_ruta_sub.value = (
                resultado["origen"] + " → " + resultado["destino"]
                + " (" + str(len(resultado["ruta"]) - 1) + " aristas)"
            )
            self._kpi_costo_valor.value = str(resultado["costo"]) + " m"
            self._kpi_costo_valor.color = COLOR_PRIMARIO
            self._kpi_costo_sub.value = "Tiempo: " + tiempo_texto + " · " + etiqueta_version
            self._banner_inalcanzable.visible = False
            self._texto_subtitulo_grafica.value = (
                "Ruta óptima en rojo (#DC2626) · Calculado en "
                + tiempo_texto + " (" + etiqueta_version + ")"
            )

        self._kpi_nodos_valor.value = str(resultado["nodos_extraidos"])
        self._kpi_relajaciones_valor.value = str(resultado["relajaciones_exitosas"])

        self._imagen_grafo.src = imagen_base64

        nuevas_filas = []
        for fila in filas_tabla:
            if fila["en_ruta"]:
                color_nodo = COLOR_RUTA_OPTIMA
                peso_fuente = ft.FontWeight.W_700
            else:
                color_nodo = COLOR_TEXTO_PRINCIPAL
                peso_fuente = ft.FontWeight.W_500

            if fila["es_infinito"]:
                color_distancia = COLOR_ERROR
            elif fila["en_ruta"]:
                color_distancia = COLOR_VALIDO
            else:
                color_distancia = COLOR_TEXTO_PRINCIPAL

            nuevas_filas.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(
                            ft.Text(
                                value=fila["nodo"],
                                size=12,
                                weight=peso_fuente,
                                color=color_nodo,
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                value=fila["distancia_texto"],
                                size=12,
                                weight=peso_fuente,
                                color=color_distancia,
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                value=fila["predecesor_texto"],
                                size=12,
                                color=COLOR_TEXTO_SECUNDARIO,
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                value=fila["orden_texto"],
                                size=12,
                                color=COLOR_TEXTO_SECUNDARIO,
                            )
                        ),
                    ]
                )
            )
        self._tabla_resultados.rows = nuevas_filas
