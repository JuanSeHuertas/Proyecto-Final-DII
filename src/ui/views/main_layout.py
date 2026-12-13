# Integrante 1: Juan Sebastián Huertas Montoya – 2459505
# Integrante 2: Juan Esteban Herrera Jaramillo – 2569084
# Integrante 3: Juan José Cardona Rodríguez – 2569066
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5
#
# Archivo: src/ui/views/main_layout.py
# Propósito: definir la vista principal (shell) de la aplicación en Flet con
# AppBar compacto (56px), NavigationRail izquierdo fijo (100px) de 4 pestañas,
# pastillas de estado del grafo y de Ollama, y vistas placeholder limpias.

import flet as ft

from src.ui.theme import (
    ALTO_APPBAR,
    ANCHO_NAVIGATION_RAIL,
    COLOR_BORDE,
    COLOR_BORDE_ERROR,
    COLOR_BORDE_VALIDO,
    COLOR_ERROR,
    COLOR_FONDO,
    COLOR_FONDO_ERROR,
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


class MainLayout:
    """Vista principal MVC que construye y actualiza la estructura base de la app."""

    # Propósito: inicializar la vista principal con las funciones callback del
    # controlador y construir los controles de AppBar, NavigationRail y contenido.
    # Parámetros:
    #   on_cambio_pestana: método del controlador invocado al seleccionar una pestaña.
    #   on_refrescar_ollama: método del controlador invocado al pulsar la pastilla Ollama.
    # Resultado esperado: instancia de MainLayout con sus controles listos para montar.
    def __init__(self, on_cambio_pestana, on_refrescar_ollama=None):
        self._on_cambio_pestana = on_cambio_pestana
        self._on_refrescar_ollama = on_refrescar_ollama
        self._indice_actual = 0

        # Referencias mutables a las pastillas del AppBar.
        self._icono_grafo = ft.Icon(ft.Icons.HUB_OUTLINED, size=14, color=COLOR_VALIDO)
        self._texto_grafo = ft.Text(
            value="Grafo: Original",
            size=12,
            weight=ft.FontWeight.W_600,
            color=COLOR_VALIDO,
            no_wrap=True,
        )
        self._pastilla_grafo = ft.Container(
            content=ft.Row(
                controls=[self._icono_grafo, self._texto_grafo],
                spacing=6,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                tight=True,
            ),
            bgcolor=COLOR_FONDO_VALIDO,
            border=ft.Border.all(1, COLOR_BORDE_VALIDO),
            border_radius=RADIO_PASTILLA,
            padding=ft.Padding.symmetric(horizontal=12, vertical=6),
        )

        self._icono_ollama = ft.Icon(ft.Icons.CIRCLE, size=10, color=COLOR_TEXTO_SECUNDARIO)
        self._texto_ollama = ft.Text(
            value="Ollama: Verificando...",
            size=12,
            weight=ft.FontWeight.W_600,
            color=COLOR_TEXTO_SECUNDARIO,
            no_wrap=True,
        )
        self._pastilla_ollama = ft.Container(
            content=ft.Row(
                controls=[self._icono_ollama, self._texto_ollama],
                spacing=6,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                tight=True,
            ),
            bgcolor=COLOR_SUPERFICIE_SUAVE,
            border=ft.Border.all(1, COLOR_BORDE),
            border_radius=RADIO_PASTILLA,
            padding=ft.Padding.symmetric(horizontal=12, vertical=6),
            tooltip="Clic para verificar el estado real de Ollama",
            on_click=self._al_clic_pastilla_ollama,
        )

        self._vistas_pestanas = self._construir_placeholders()
        self._contenedor_contenido = ft.Container(
            content=self._vistas_pestanas[0],
            bgcolor=COLOR_FONDO,
            padding=24,
            expand=True,
        )
        self._navigation_rail = self._construir_navigation_rail()
        self._appbar = self._construir_appbar()
        self._raiz = self._construir_estructura_raiz()

    # Propósito: manejar el evento de selección del NavigationRail y reenviar
    # el índice elegido al controlador sin usar lambdas.
    # Parámetros:
    #   evento: objeto ControlEvent emitido por ft.NavigationRail.
    # Resultado esperado: None.
    def _al_cambiar_rail(self, evento):
        nuevo_indice = evento.control.selected_index
        if self._on_cambio_pestana is not None:
            self._on_cambio_pestana(nuevo_indice)

    # Propósito: manejar el clic sobre la pastilla de Ollama en el AppBar para
    # solicitar al controlador una verificación actualizada.
    # Parámetros:
    #   evento: objeto ControlEvent emitido por ft.Container.
    # Resultado esperado: None.
    def _al_clic_pastilla_ollama(self, evento):
        if self._on_refrescar_ollama is not None:
            self._on_refrescar_ollama()

    # Propósito: construir el AppBar superior compacto de 56px con título,
    # subtítulo institucional y pastillas de estado del grafo y Ollama.
    # Parámetros: ninguno.
    # Resultado esperado: instancia de ft.Container configurada como AppBar.
    def _construir_appbar(self):
        bloque_titulo = ft.Column(
            controls=[
                ft.Text(
                    value="Optimizador de rutas Dijkstra",
                    size=15,
                    weight=ft.FontWeight.W_700,
                    color=COLOR_PRIMARIO,
                    no_wrap=True,
                ),
                ft.Text(
                    value="Univalle Tuluá",
                    size=11,
                    weight=ft.FontWeight.W_400,
                    color=COLOR_TEXTO_SECUNDARIO,
                    no_wrap=True,
                ),
            ],
            spacing=1,
            alignment=ft.MainAxisAlignment.CENTER,
        )

        bloque_izquierdo = ft.Row(
            controls=[
                ft.Container(
                    content=ft.Icon(ft.Icons.ALT_ROUTE, size=20, color=COLOR_TARJETA),
                    width=34,
                    height=34,
                    bgcolor=COLOR_PRIMARIO,
                    border_radius=8,
                    alignment=ft.Alignment(0, 0),
                ),
                bloque_titulo,
            ],
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

        bloque_derecho = ft.Row(
            controls=[
                self._pastilla_grafo,
                self._pastilla_ollama,
            ],
            spacing=10,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

        return ft.Container(
            content=ft.Row(
                controls=[bloque_izquierdo, bloque_derecho],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            height=ALTO_APPBAR,
            bgcolor=COLOR_TARJETA,
            border=ft.Border.only(bottom=ft.BorderSide(1, COLOR_BORDE)),
            padding=ft.Padding.symmetric(horizontal=20, vertical=0),
        )

    # Propósito: construir el NavigationRail izquierdo fijo de 100px con las 4
    # pestañas del proyecto (Dijkstra, Agente IA, Rendimiento, Consistencia).
    # Parámetros: ninguno.
    # Resultado esperado: instancia de ft.Container envolviendo el NavigationRail.
    def _construir_navigation_rail(self):
        rail = ft.NavigationRail(
            selected_index=self._indice_actual,
            label_type=ft.NavigationRailLabelType.ALL,
            min_width=ANCHO_NAVIGATION_RAIL,
            min_extended_width=ANCHO_NAVIGATION_RAIL,
            bgcolor=COLOR_TARJETA,
            indicator_color=COLOR_SUPERFICIE_SUAVE,
            group_alignment=-0.9,
            destinations=[
                ft.NavigationRailDestination(
                    icon=ft.Icons.ALT_ROUTE,
                    selected_icon=ft.Icons.ALT_ROUTE,
                    label="Dijkstra",
                ),
                ft.NavigationRailDestination(
                    icon=ft.Icons.SMART_TOY_OUTLINED,
                    selected_icon=ft.Icons.SMART_TOY,
                    label="Agente IA",
                ),
                ft.NavigationRailDestination(
                    icon=ft.Icons.SPEED_OUTLINED,
                    selected_icon=ft.Icons.SPEED,
                    label="Rendimiento",
                ),
                ft.NavigationRailDestination(
                    icon=ft.Icons.FACT_CHECK_OUTLINED,
                    selected_icon=ft.Icons.FACT_CHECK,
                    label="Consistencia",
                ),
            ],
            on_change=self._al_cambiar_rail,
        )
        return ft.Container(
            content=rail,
            width=ANCHO_NAVIGATION_RAIL,
            bgcolor=COLOR_TARJETA,
            border=ft.Border.only(right=ft.BorderSide(1, COLOR_BORDE)),
        )

    # Propósito: construir una tarjeta placeholder limpia para una pestaña
    # mientras se implementan las vistas funcionales en las siguientes fases.
    # Parámetros:
    #   icono: icono representativo de la pestaña en ft.Icons.
    #   titulo: título principal de la sección.
    #   subtitulo: descripción breve de las capacidades de la sección.
    #   etiqueta_modulo: nombre del módulo MVC asociado a la pestaña.
    # Resultado esperado: control de Flet listo para renderizar en el área central.
    def _crear_vista_placeholder(self, icono, titulo, subtitulo, etiqueta_modulo):
        encabezado = ft.Row(
            controls=[
                ft.Container(
                    content=ft.Icon(icono, size=24, color=COLOR_PRIMARIO),
                    width=48,
                    height=48,
                    bgcolor=COLOR_SUPERFICIE_SUAVE,
                    border_radius=12,
                    alignment=ft.Alignment(0, 0),
                ),
                ft.Column(
                    controls=[
                        ft.Text(
                            value=titulo,
                            size=20,
                            weight=ft.FontWeight.W_700,
                            color=COLOR_TEXTO_PRINCIPAL,
                        ),
                        ft.Text(
                            value=etiqueta_modulo,
                            size=12,
                            weight=ft.FontWeight.W_500,
                            color=COLOR_TEXTO_SECUNDARIO,
                        ),
                    ],
                    spacing=2,
                ),
            ],
            spacing=14,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

        cuerpo = ft.Column(
            controls=[
                encabezado,
                ft.Divider(height=24, thickness=1, color=COLOR_BORDE),
                ft.Text(
                    value=subtitulo,
                    size=14,
                    color=COLOR_TEXTO_SECUNDARIO,
                ),
                ft.Container(height=8),
                TemaAcademico.crear_pastilla(
                    texto="Base MVC lista · Vista en preparación",
                    color_texto=COLOR_PRIMARIO,
                    color_fondo=COLOR_SUPERFICIE_SUAVE,
                    color_borde=COLOR_BORDE,
                    icono=ft.Icons.LAYERS_OUTLINED,
                ),
            ],
            spacing=10,
            tight=True,
        )

        tarjeta = TemaAcademico.crear_tarjeta(contenido=cuerpo, relleno=28)
        return ft.Column(
            controls=[
                ft.Container(
                    content=tarjeta,
                    width=720,
                )
            ],
            alignment=ft.MainAxisAlignment.START,
            horizontal_alignment=ft.CrossAxisAlignment.START,
            expand=True,
        )

    # Propósito: crear la lista de las 4 vistas placeholder correspondientes al
    # NavigationRail (Dijkstra, Agente IA, Rendimiento y Consistencia).
    # Parámetros: ninguno.
    # Resultado esperado: lista con 4 controles de Flet.
    def _construir_placeholders(self):
        return [
            self._crear_vista_placeholder(
                icono=ft.Icons.ALT_ROUTE,
                titulo="Algoritmo de Dijkstra",
                subtitulo=(
                    "Cálculo interactivo de rutas mínimas sobre el grafo del campus "
                    "(Príncipe → Villa Campestre), edición controlada de pesos, "
                    "comparación lineal vs. heap y visualización con Matplotlib."
                ),
                etiqueta_modulo="Modelo conectado: DijkstraModel + AppStateModel",
            ),
            self._crear_vista_placeholder(
                icono=ft.Icons.SMART_TOY_OUTLINED,
                titulo="Agente de IA Local (Ollama)",
                subtitulo=(
                    "Consultas en lenguaje natural respaldadas por Dijkstra en Python, "
                    "validación automática de ruta y costo, análisis de código contrastado "
                    "con pruebas unitarias y tabla comparativa de memoria RAM."
                ),
                etiqueta_modulo="Modelo conectado: AgenteModel + AppStateModel",
            ),
            self._crear_vista_placeholder(
                icono=ft.Icons.SPEED_OUTLINED,
                titulo="Rendimiento Empírico",
                subtitulo=(
                    "Medición y comparación de tiempos de ejecución de Dijkstra lineal "
                    "frente a cola de prioridad (heapq) en grafos de 8, 50, 100 y 500 "
                    "vértices, con estadísticas de 30 repeticiones y datos del equipo."
                ),
                etiqueta_modulo="Modelo conectado: RendimientoModel",
            ),
            self._crear_vista_placeholder(
                icono=ft.Icons.FACT_CHECK_OUTLINED,
                titulo="Consistencia del Agente",
                subtitulo=(
                    "Evaluación sistemática de las consultas con cambios "
                    "controlados de pesos, descubrimiento automático de reportes CSV "
                    "y cálculo de precisión porcentual por modelo local."
                ),
                etiqueta_modulo="Modelo conectado: ConsistenciaModel",
            ),
        ]

    # Propósito: ensamblar la estructura visual completa (AppBar arriba,
    # NavigationRail fijo a la izquierda y área de contenido expandida).
    # Parámetros: ninguno.
    # Resultado esperado: instancia de ft.Column raíz que ocupa toda la ventana.
    def _construir_estructura_raiz(self):
        cuerpo = ft.Row(
            controls=[
                self._navigation_rail,
                self._contenedor_contenido,
            ],
            spacing=0,
            expand=True,
            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
        )
        return ft.Column(
            controls=[
                self._appbar,
                cuerpo,
            ],
            spacing=0,
            expand=True,
        )

    # Propósito: devolver el control raíz del layout para montarlo en la página.
    # Parámetros: ninguno.
    # Resultado esperado: instancia de ft.Column raíz.
    def obtener_vista_raiz(self):
        return self._raiz

    # Propósito: reemplazar dinámicamente la vista de una pestaña cuando se
    # implementen las vistas definitivas en fases posteriores.
    # Parámetros:
    #   indice: índice de la pestaña (0 a 3).
    #   control_vista: nuevo control de Flet para esa pestaña.
    # Resultado esperado: None.
    def registrar_vista_pestana(self, indice, control_vista):
        if 0 <= indice < len(self._vistas_pestanas):
            self._vistas_pestanas[indice] = control_vista
            if self._indice_actual == indice:
                self._contenedor_contenido.content = control_vista

    # Propósito: cambiar la vista visible en el área de contenido y sincronizar
    # la selección del NavigationRail.
    # Parámetros:
    #   indice: índice de la pestaña seleccionada (0 a 3).
    # Resultado esperado: None.
    def mostrar_pestana(self, indice):
        if indice < 0 or indice >= len(self._vistas_pestanas):
            return
        self._indice_actual = indice
        self._navigation_rail.content.selected_index = indice
        self._contenedor_contenido.content = self._vistas_pestanas[indice]

    # Propósito: actualizar los colores y el texto de la pastilla de estado del
    # grafo en el AppBar ("Grafo: Original" o "Grafo modificado").
    # Parámetros:
    #   modificado: booleano que indica si existen aristas alteradas.
    #   etiqueta: texto exacto a mostrar en la pastilla.
    # Resultado esperado: None.
    def actualizar_estado_grafo(self, modificado, etiqueta):
        self._texto_grafo.value = etiqueta
        if modificado:
            self._texto_grafo.color = COLOR_ERROR
            self._icono_grafo.color = COLOR_ERROR
            self._pastilla_grafo.bgcolor = COLOR_FONDO_ERROR
            self._pastilla_grafo.border = ft.Border.all(1, COLOR_BORDE_ERROR)
        else:
            self._texto_grafo.color = COLOR_VALIDO
            self._icono_grafo.color = COLOR_VALIDO
            self._pastilla_grafo.bgcolor = COLOR_FONDO_VALIDO
            self._pastilla_grafo.border = ft.Border.all(1, COLOR_BORDE_VALIDO)

    # Propósito: actualizar la pastilla de estado de Ollama en el AppBar con el
    # estado real de conexión y el tag exacto del modelo activo.
    # Parámetros:
    #   conectado: booleano que indica si Ollama respondió.
    #   modelo_tag: tag exacto del modelo activo (ej. "qwen2.5:0.5b-instruct").
    #   mensaje: texto descriptivo para mostrar como tooltip.
    # Resultado esperado: None.
    def actualizar_estado_ollama(self, conectado, modelo_tag, mensaje=""):
        if conectado:
            self._texto_ollama.value = "Ollama activo · " + modelo_tag
            self._texto_ollama.color = COLOR_VALIDO
            self._icono_ollama.color = COLOR_VALIDO
            self._pastilla_ollama.bgcolor = COLOR_FONDO_VALIDO
            self._pastilla_ollama.border = ft.Border.all(1, COLOR_BORDE_VALIDO)
        else:
            self._texto_ollama.value = "Ollama inactivo · " + modelo_tag
            self._texto_ollama.color = COLOR_ERROR
            self._icono_ollama.color = COLOR_ERROR
            self._pastilla_ollama.bgcolor = COLOR_FONDO_ERROR
            self._pastilla_ollama.border = ft.Border.all(1, COLOR_BORDE_ERROR)

        if mensaje != "":
            self._pastilla_ollama.tooltip = mensaje + " (clic para reintentar)"
        else:
            self._pastilla_ollama.tooltip = "Clic para verificar el estado real de Ollama"
