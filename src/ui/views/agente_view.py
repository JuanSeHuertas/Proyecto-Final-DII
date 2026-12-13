# Integrante 1: Juan Sebastián Huertas Montoya – 2459505
# Integrante 2: Juan Esteban Herrera Jaramillo – 2569084
# Integrante 3: Juan José Cardona Rodríguez – 2569066
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5
#
# Archivo: src/ui/views/agente_view.py
# Propósito: implementar la Vista 2 (Agente IA Local) con layout 65%/35%,
# chat con scroll interno, barra inferior contextual por modo, panel de
# validación Python vs. IA, contraste con pruebas unittest y configuración Ollama.

import flet as ft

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
    RADIO_PASTILLA,
    RADIO_TARJETA,
    TemaAcademico,
)


MODO_RUTA = "ruta"
MODO_TEORIA = "teoria"
MODO_CODIGO = "codigo"

COLOR_BURBUJA_AGENTE = "#F8FAFC"

PREGUNTAS_RAPIDAS = {
    MODO_RUTA: [
        ("Ruta más corta P → V", "¿Cuál es la ruta de menor costo entre P y V?", None, ""),
        (
            "Subir D-F a 500 m",
            "¿Qué sucede si aumento el peso de la arista D-F a 500?",
            None,
            "",
        ),
        (
            "Subir D-F=500 y bajar B-E=200",
            "¿Cuál es la ruta mínima entre P y V si cambio D-F a 500 y B-E a 200?",
            None,
            "",
        ),
        ("Ruta de A hasta E", "¿Cuál es la ruta de menor costo entre A y E?", None, ""),
        ("Ruta de B hasta F", "¿Cuál es la ruta de menor costo entre B y F?", None, ""),
        (
            "Nodos seleccionados P → V",
            "¿Qué nodos fueron seleccionados durante la ejecución de Dijkstra entre P y V?",
            None,
            "",
        ),
    ],
    MODO_TEORIA: [
        (
            "¿Por qué BFS no sirve aquí?",
            "¿Por qué BFS no garantiza el menor costo en un grafo ponderado?",
            None,
            "",
        ),
        (
            "DFS vs camino mínimo",
            "¿Por qué DFS no garantiza encontrar la ruta de menor costo ni el menor número de aristas?",
            None,
            "",
        ),
        (
            "¿Kruskal reemplaza a Dijkstra?",
            "¿Por qué Kruskal no reemplaza a Dijkstra para hallar un camino mínimo entre dos nodos?",
            None,
            "",
        ),
        (
            "Prim y costo total",
            "¿En qué se diferencia el árbol de expansión mínima de Prim frente a la ruta mínima de Dijkstra?",
            None,
            "",
        ),
        (
            "Recorrido de Fleury",
            "¿Qué busca el algoritmo de Fleury y por qué no resuelve caminos mínimos entre P y V?",
            None,
            "",
        ),
        (
            "Flujo máximo vs distancia",
            "¿Qué resuelve un algoritmo de flujo máximo y por qué no debe confundirse con distancia mínima?",
            None,
            "",
        ),
    ],
    MODO_CODIGO: [
        (
            "Revisar dijkstra.py",
            "Analiza src/dijkstra.py y contrasta con pruebas unitarias.",
            "src/dijkstra.py",
            "Analiza src/dijkstra.py y contrasta con pruebas unitarias.",
        ),
        (
            "Revisar grafo.py",
            "Analiza src/grafo.py y contrasta con pruebas unitarias.",
            "src/grafo.py",
            "Analiza src/grafo.py y contrasta con pruebas unitarias.",
        ),
        (
            "Revisar agente.py",
            "Analiza src/agente.py y contrasta con pruebas unitarias.",
            "src/agente.py",
            "Analiza src/agente.py y contrasta con pruebas unitarias.",
        ),
        (
            "Comparar lineal vs heap",
            "Compara las implementaciones de Dijkstra lineal y con heapq en src/dijkstra.py.",
            "src/dijkstra.py",
            "Compara las implementaciones de Dijkstra lineal y con heapq.",
        ),
    ],
}


class AgenteView:
    """Vista MVC de la pestaña Agente IA Local encargada únicamente de la UI."""

    # Propósito: inicializar todos los controles visuales de la Vista 2 y enlazar
    # los callbacks explícitos suministrados por AgenteController.
    # Parámetros:
    #   on_cambiar_modo: callback(modo) al pulsar uno de los 3 modos exclusivos.
    #   on_enviar_mensaje: callback() al enviar texto en modo ruta o teoría.
    #   on_analizar_codigo: callback() al pulsar "Analizar código y contrastar con pruebas".
    #   on_limpiar_chat: callback() al pulsar el botón "Limpiar chat".
    #   on_restaurar_grafo: callback() al pulsar el botón rápido "Restaurar".
    #   on_cambiar_modelo: callback(nombre_modelo) al cambiar el dropdown de Ollama.
    #   on_probar_conexion: callback() al pulsar "Probar conexión".
    # Resultado esperado: instancia de AgenteView lista para montarse en MainLayout.
    def __init__(
        self,
        on_cambiar_modo,
        on_enviar_mensaje,
        on_analizar_codigo,
        on_limpiar_chat,
        on_restaurar_grafo,
        on_cambiar_modelo,
        on_probar_conexion,
    ):
        self._on_cambiar_modo = on_cambiar_modo
        self._on_enviar_mensaje = on_enviar_mensaje
        self._on_analizar_codigo = on_analizar_codigo
        self._on_limpiar_chat = on_limpiar_chat
        self._on_restaurar_grafo = on_restaurar_grafo
        self._on_cambiar_modelo = on_cambiar_modelo
        self._on_probar_conexion = on_probar_conexion
        self._modo_actual = MODO_RUTA

        # Chips/botones exclusivos de modo en la barra superior de la tarjeta izquierda.
        self._boton_modo_ruta = self._crear_boton_modo(
            "Consultar ruta",
            ft.Icons.ALT_ROUTE,
            self._al_clic_modo_ruta,
        )
        self._boton_modo_teoria = self._crear_boton_modo(
            "Pregunta teórica",
            ft.Icons.MENU_BOOK_OUTLINED,
            self._al_clic_modo_teoria,
        )
        self._boton_modo_codigo = self._crear_boton_modo(
            "Analizar código",
            ft.Icons.CODE_ROUNDED,
            self._al_clic_modo_codigo,
        )

        # Pastilla sincronizada del estado del grafo + botón rápido "Restaurar" + "Limpiar chat".
        self._icono_estado_grafo = ft.Icon(
            ft.Icons.HUB_OUTLINED,
            size=13,
            color=COLOR_PRIMARIO,
        )
        self._texto_estado_grafo = ft.Text(
            value="Grafo: Original",
            size=11,
            weight=ft.FontWeight.W_600,
            color=COLOR_PRIMARIO,
            no_wrap=True,
        )
        self._pastilla_estado_grafo = ft.Container(
            content=ft.Row(
                controls=[self._icono_estado_grafo, self._texto_estado_grafo],
                spacing=5,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                tight=True,
            ),
            bgcolor=COLOR_SUPERFICIE_SUAVE,
            border=ft.Border.all(1, COLOR_BORDE),
            border_radius=RADIO_PASTILLA,
            padding=ft.Padding.symmetric(horizontal=10, vertical=5),
        )
        self._boton_restaurar_rapido = ft.TextButton(
            content=ft.Text("Restaurar"),
            icon=ft.Icons.RESTORE_ROUNDED,
            style=ft.ButtonStyle(
                color=COLOR_ERROR,
                padding=ft.Padding.symmetric(horizontal=8, vertical=4),
            ),
            visible=False,
            on_click=self._al_clic_restaurar_grafo,
        )
        self._boton_limpiar_chat = ft.IconButton(
            icon=ft.Icons.DELETE_OUTLINE_ROUNDED,
            icon_size=19,
            icon_color=COLOR_TEXTO_SECUNDARIO,
            tooltip="Limpiar chat",
            on_click=self._al_clic_limpiar_chat,
        )

        # Área central del chat con scroll interno.
        self._lista_mensajes = ft.ListView(
            expand=True,
            auto_scroll=True,
            spacing=12,
            padding=ft.Padding.symmetric(horizontal=16, vertical=14),
        )

        # Indicador de progreso mientras responde Ollama o corren pruebas.
        self._texto_progreso = ft.Text(
            value="Consultando a Ollama...",
            size=12,
            color=COLOR_TEXTO_SECUNDARIO,
        )
        self._barra_progreso = ft.Container(
            content=ft.Row(
                controls=[
                    ft.ProgressRing(width=16, height=16, stroke_width=2, color=COLOR_PRIMARIO),
                    self._texto_progreso,
                ],
                spacing=10,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.Padding.symmetric(horizontal=16, vertical=6),
            visible=False,
        )

        # Barra inferior contextual: modo texto (ruta / teoría).
        self._campo_consulta = ft.TextField(
            hint_text="Ej: ¿Cuál es la ruta de menor costo entre P y V? o ¿Qué pasa si D-F cambia a 500?",
            dense=True,
            border_color=COLOR_BORDE,
            focused_border_color=COLOR_PRIMARIO,
            text_size=13,
            expand=True,
            on_submit=self._al_clic_enviar,
        )
        self._boton_enviar = ft.FilledButton(
            content=ft.Text("Enviar"),
            icon=ft.Icons.SEND_ROUNDED,
            bgcolor=COLOR_PRIMARIO,
            color=COLOR_TARJETA,
            style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=8),
                padding=ft.Padding.symmetric(horizontal=16, vertical=12),
            ),
            on_click=self._al_clic_enviar,
        )
        self._barra_inferior_texto = ft.Row(
            controls=[self._campo_consulta, self._boton_enviar],
            spacing=10,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            visible=True,
        )

        # Barra inferior contextual: modo "Analizar código".
        self._dropdown_archivo_codigo = ft.Dropdown(
            label="Archivo a analizar",
            value="src/dijkstra.py",
            dense=True,
            border_color=COLOR_BORDE,
            focused_border_color=COLOR_PRIMARIO,
            text_size=13,
            options=[
                ft.dropdown.Option(key="src/dijkstra.py", text="src/dijkstra.py"),
                ft.dropdown.Option(key="src/grafo.py", text="src/grafo.py"),
                ft.dropdown.Option(key="src/agente.py", text="src/agente.py"),
            ],
            expand=True,
        )
        self._boton_analizar_codigo = ft.FilledButton(
            content=ft.Text("Analizar código y contrastar con pruebas"),
            icon=ft.Icons.BUG_REPORT_OUTLINED,
            bgcolor=COLOR_PRIMARIO,
            color=COLOR_TARJETA,
            style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=8),
                padding=ft.Padding.symmetric(horizontal=16, vertical=12),
            ),
            on_click=self._al_clic_analizar_codigo,
        )
        self._barra_inferior_codigo = ft.Row(
            controls=[self._dropdown_archivo_codigo, self._boton_analizar_codigo],
            spacing=10,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            visible=False,
        )

        # Columna derecha — Tarjeta 1: Validación Python vs. IA.
        self._icono_banner_validacion = ft.Icon(
            ft.Icons.HOURGLASS_EMPTY_ROUNDED,
            size=18,
            color=COLOR_TEXTO_SECUNDARIO,
        )
        self._titulo_banner_validacion = ft.Text(
            value="Esperando consulta",
            size=13,
            weight=ft.FontWeight.W_700,
            color=COLOR_TEXTO_PRINCIPAL,
        )
        self._detalle_banner_validacion = ft.Text(
            value="Realiza una consulta de ruta o un análisis de código para ver la verificación.",
            size=11,
            color=COLOR_TEXTO_SECUNDARIO,
        )
        self._banner_validacion = ft.Container(
            content=ft.Row(
                controls=[
                    self._icono_banner_validacion,
                    ft.Column(
                        controls=[
                            self._titulo_banner_validacion,
                            self._detalle_banner_validacion,
                        ],
                        spacing=2,
                        expand=True,
                    ),
                ],
                spacing=10,
                vertical_alignment=ft.CrossAxisAlignment.START,
            ),
            bgcolor=COLOR_SUPERFICIE_SUAVE,
            border=ft.Border.all(1, COLOR_BORDE),
            border_radius=10,
            padding=12,
        )

        # Valores de la lista clave-valor (modo ruta).
        self._val_ruta_python = ft.Text(value="—", size=12, weight=ft.FontWeight.W_600, color=COLOR_TEXTO_PRINCIPAL)
        self._val_costo_python = ft.Text(value="—", size=12, weight=ft.FontWeight.W_600, color=COLOR_TEXTO_PRINCIPAL)
        self._val_nodos_extraidos = ft.Text(value="—", size=12, color=COLOR_TEXTO_PRINCIPAL)
        self._val_relajaciones = ft.Text(value="—", size=12, color=COLOR_TEXTO_PRINCIPAL)
        self._val_coincidencia = ft.Text(value="—", size=12, weight=ft.FontWeight.W_700, color=COLOR_TEXTO_PRINCIPAL)
        self._val_tiempo_dijkstra = ft.Text(value="—", size=12, color=COLOR_TEXTO_PRINCIPAL)
        self._val_tiempo_agente = ft.Text(value="—", size=12, color=COLOR_TEXTO_PRINCIPAL)
        self._val_memoria = ft.Text(value="—", size=12, color=COLOR_TEXTO_PRINCIPAL)

        self._bloque_validacion_ruta = ft.Column(
            controls=[
                self._crear_fila_clave_valor("Ruta Python", self._val_ruta_python),
                self._crear_fila_clave_valor("Costo Python (m)", self._val_costo_python),
                self._crear_fila_clave_valor("Nodos extraídos y orden", self._val_nodos_extraidos),
                self._crear_fila_clave_valor("Relajaciones exitosas", self._val_relajaciones),
                self._crear_fila_clave_valor("Coincidencia de ruta", self._val_coincidencia),
                self._crear_fila_clave_valor("Tiempo Dijkstra (ms)", self._val_tiempo_dijkstra),
                self._crear_fila_clave_valor("Tiempo total agente (s)", self._val_tiempo_agente),
                self._crear_fila_clave_valor("Memoria estimada", self._val_memoria),
            ],
            spacing=8,
            visible=True,
        )

        # Bloque de contraste con pruebas automatizadas (unittest) para modo código.
        self._val_pruebas_archivo = ft.Text(value="—", size=12, weight=ft.FontWeight.W_600, color=COLOR_TEXTO_PRINCIPAL)
        self._val_pruebas_resumen = ft.Text(value="—", size=12, weight=ft.FontWeight.W_700, color=COLOR_VALIDO)
        self._val_pruebas_ejecutadas = ft.Text(value="—", size=12, color=COLOR_TEXTO_PRINCIPAL)
        self._val_pruebas_aprobadas = ft.Text(value="—", size=12, weight=ft.FontWeight.W_600, color=COLOR_VALIDO)
        self._val_pruebas_fallidas = ft.Text(value="—", size=12, weight=ft.FontWeight.W_600, color=COLOR_TEXTO_PRINCIPAL)
        self._val_pruebas_duracion = ft.Text(value="—", size=12, color=COLOR_TEXTO_PRINCIPAL)

        self._bloque_contraste_pruebas = ft.Column(
            controls=[
                ft.Text(
                    value="Contraste con pruebas automatizadas (unittest)",
                    size=12,
                    weight=ft.FontWeight.W_700,
                    color=COLOR_PRIMARIO,
                ),
                self._crear_fila_clave_valor("Archivo analizado", self._val_pruebas_archivo),
                self._crear_fila_clave_valor("Resumen", self._val_pruebas_resumen),
                self._crear_fila_clave_valor("Total ejecutadas", self._val_pruebas_ejecutadas),
                self._crear_fila_clave_valor("Aprobadas", self._val_pruebas_aprobadas),
                self._crear_fila_clave_valor("Fallidas / Errores", self._val_pruebas_fallidas),
                self._crear_fila_clave_valor("Duración unittest", self._val_pruebas_duracion),
            ],
            spacing=8,
            visible=False,
        )

        # Columna derecha — Tarjeta 2: Configuración local de Ollama.
        self._dropdown_modelo_ollama = ft.Dropdown(
            label="Modelo Ollama",
            dense=True,
            border_color=COLOR_BORDE,
            focused_border_color=COLOR_PRIMARIO,
            text_size=13,
            on_select=self._al_cambiar_modelo_dropdown,
        )
        self._texto_estado_conexion = ft.Text(
            value="Endpoint local: http://localhost:11434",
            size=12,
            color=COLOR_TEXTO_SECUNDARIO,
        )
        self._boton_probar_conexion = ft.OutlinedButton(
            content=ft.Text("Probar conexión"),
            icon=ft.Icons.WIFI_TETHERING_ROUNDED,
            style=ft.ButtonStyle(
                color=COLOR_PRIMARIO,
                side=ft.BorderSide(1, COLOR_BORDE),
                shape=ft.RoundedRectangleBorder(radius=8),
                padding=ft.Padding.symmetric(horizontal=14, vertical=11),
            ),
            on_click=self._al_clic_probar_conexion,
        )

        self._titulo_contextual = ft.Text(
            value="Consultar ruta",
            size=12,
            weight=ft.FontWeight.W_700,
            color=COLOR_TEXTO_PRINCIPAL,
        )
        self._ayuda_contextual = ft.Text(
            value="Pregunta por rutas, costos, cambios de peso o nodos seleccionados por Dijkstra.",
            size=11,
            color=COLOR_TEXTO_SECUNDARIO,
        )
        self._contenedor_preguntas_rapidas = ft.Row(
            controls=[],
            spacing=6,
            run_spacing=6,
            wrap=True,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )
        self.establecer_modo(MODO_RUTA)
        self._raiz = self._construir_layout()

    # Propósito: crear un chip de pregunta rápida con los datos que necesita el controlador.
    # Parámetros:
    #   etiqueta: texto breve visible en el chip.
    #   consulta: pregunta completa que se enviará por el flujo normal.
    #   archivo: archivo lógico opcional para el modo de análisis.
    #   instruccion: instrucción opcional para el análisis del archivo.
    # Resultado esperado: control Flet clickeable que conserva esos datos.
    def _crear_chip_pregunta(self, etiqueta, consulta, archivo, instruccion):
        return ft.Container(
            content=ft.Text(
                value=etiqueta,
                size=11,
                color=COLOR_PRIMARIO,
                no_wrap=True,
            ),
            data={
                "consulta": consulta,
                "archivo": archivo,
                "instruccion": instruccion,
            },
            bgcolor=COLOR_SUPERFICIE_SUAVE,
            border=ft.Border.all(1, COLOR_BORDE),
            border_radius=RADIO_PASTILLA,
            padding=ft.Padding.symmetric(horizontal=10, vertical=6),
            on_click=self._al_clic_pregunta_rapida,
        )

    # Propósito: reemplazar los chips rápidos por las preguntas del modo seleccionado.
    # Parámetros:
    #   modo: MODO_RUTA, MODO_TEORIA o MODO_CODIGO.
    # Resultado esperado: None; la fila queda actualizada con los chips de ese modo.
    def _actualizar_preguntas_rapidas(self, modo):
        self._contenedor_preguntas_rapidas.controls.clear()
        for etiqueta, consulta, archivo, instruccion in PREGUNTAS_RAPIDAS[modo]:
            chip = self._crear_chip_pregunta(
                etiqueta,
                consulta,
                archivo,
                instruccion,
            )
            self._contenedor_preguntas_rapidas.controls.append(chip)

    # Propósito: insertar una pregunta rápida en el campo libre y enviarla automáticamente.
    # Parámetros:
    #   evento: evento de clic cuyo control contiene la pregunta seleccionada.
    # Resultado esperado: None; delega el envío al mismo manejador del campo de consulta.
    def _al_clic_pregunta_rapida(self, evento):
        datos_pregunta = evento.control.data
        self._campo_consulta.value = datos_pregunta["consulta"]
        archivo = datos_pregunta["archivo"]
        if archivo is not None:
            self._dropdown_archivo_codigo.value = archivo
        self._al_clic_enviar(evento)

    # Propósito: crear un botón compacto con estilo de chip para seleccionar modo.
    # Parámetros:
    #   etiqueta: texto del modo.
    #   icono: icono de ft.Icons.
    #   handler: método explícito de clic.
    # Resultado esperado: instancia de ft.Container clickeable.
    def _crear_boton_modo(self, etiqueta, icono, handler):
        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Icon(icono, size=14, color=COLOR_PRIMARIO),
                    ft.Text(
                        value=etiqueta,
                        size=12,
                        weight=ft.FontWeight.W_600,
                        color=COLOR_PRIMARIO,
                        no_wrap=True,
                    ),
                ],
                spacing=6,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                tight=True,
            ),
            bgcolor=COLOR_SUPERFICIE_SUAVE,
            border=ft.Border.all(1, COLOR_BORDE),
            border_radius=RADIO_PASTILLA,
            padding=ft.Padding.symmetric(horizontal=12, vertical=6),
            on_click=handler,
        )

    # Propósito: construir una fila clave-valor limpia para el panel de validación.
    # Parámetros:
    #   etiqueta: texto descriptivo a la izquierda.
    #   control_valor: control ft.Text con el valor a la derecha.
    # Resultado esperado: instancia de ft.Row con separación limpia.
    def _crear_fila_clave_valor(self, etiqueta, control_valor):
        return ft.Row(
            controls=[
                ft.Text(
                    value=etiqueta,
                    size=12,
                    color=COLOR_TEXTO_SECUNDARIO,
                    width=145,
                ),
                ft.Container(
                    content=control_valor,
                    expand=True,
                ),
            ],
            spacing=8,
            vertical_alignment=ft.CrossAxisAlignment.START,
        )

    # Propósito: actualizar los colores de los 3 chips de modo para resaltar solo el activo.
    # Parámetros:
    #   modo: MODO_RUTA, MODO_TEORIA o MODO_CODIGO.
    # Resultado esperado: None.
    def _aplicar_estilos_modo(self, modo):
        pares = [
            (MODO_RUTA, self._boton_modo_ruta),
            (MODO_TEORIA, self._boton_modo_teoria),
            (MODO_CODIGO, self._boton_modo_codigo),
        ]
        for clave_modo, contenedor in pares:
            fila = contenedor.content
            icono_ctrl = fila.controls[0]
            texto_ctrl = fila.controls[1]
            if clave_modo == modo:
                contenedor.bgcolor = COLOR_PRIMARIO
                contenedor.border = ft.Border.all(1, COLOR_PRIMARIO)
                icono_ctrl.color = COLOR_TARJETA
                texto_ctrl.color = COLOR_TARJETA
            else:
                contenedor.bgcolor = COLOR_SUPERFICIE_SUAVE
                contenedor.border = ft.Border.all(1, COLOR_BORDE)
                icono_ctrl.color = COLOR_PRIMARIO
                texto_ctrl.color = COLOR_PRIMARIO

    # Propósito: manejar el clic en el chip "Consultar ruta".
    # Parámetros:
    #   evento: objeto ControlEvent.
    # Resultado esperado: None.
    def _al_clic_modo_ruta(self, evento):
        if self._on_cambiar_modo is not None:
            self._on_cambiar_modo(MODO_RUTA)

    # Propósito: manejar el clic en el chip "Pregunta teórica".
    # Parámetros:
    #   evento: objeto ControlEvent.
    # Resultado esperado: None.
    def _al_clic_modo_teoria(self, evento):
        if self._on_cambiar_modo is not None:
            self._on_cambiar_modo(MODO_TEORIA)

    # Propósito: manejar el clic en el chip "Analizar código".
    # Parámetros:
    #   evento: objeto ControlEvent.
    # Resultado esperado: None.
    def _al_clic_modo_codigo(self, evento):
        if self._on_cambiar_modo is not None:
            self._on_cambiar_modo(MODO_CODIGO)

    # Propósito: manejar el envío de consulta por Enter o botón Enviar.
    # Parámetros:
    #   evento: objeto ControlEvent.
    # Resultado esperado: None.
    def _al_clic_enviar(self, evento):
        if self._on_enviar_mensaje is not None:
            self._on_enviar_mensaje()

    # Propósito: manejar el clic en "Analizar código y contrastar con pruebas".
    # Parámetros:
    #   evento: objeto ControlEvent.
    # Resultado esperado: None.
    def _al_clic_analizar_codigo(self, evento):
        if self._on_analizar_codigo is not None:
            self._on_analizar_codigo()

    # Propósito: manejar el clic en el icono "Limpiar chat".
    # Parámetros:
    #   evento: objeto ControlEvent.
    # Resultado esperado: None.
    def _al_clic_limpiar_chat(self, evento):
        if self._on_limpiar_chat is not None:
            self._on_limpiar_chat()

    # Propósito: manejar el clic en el botón rápido "Restaurar".
    # Parámetros:
    #   evento: objeto ControlEvent.
    # Resultado esperado: None.
    def _al_clic_restaurar_grafo(self, evento):
        if self._on_restaurar_grafo is not None:
            self._on_restaurar_grafo()

    # Propósito: manejar el cambio de selección en el dropdown "Modelo Ollama".
    # Parámetros:
    #   evento: objeto ControlEvent.
    # Resultado esperado: None.
    def _al_cambiar_modelo_dropdown(self, evento):
        if self._on_cambiar_modelo is not None:
            self._on_cambiar_modelo(evento.control.value)

    # Propósito: manejar el clic en el botón "Probar conexión".
    # Parámetros:
    #   evento: objeto ControlEvent.
    # Resultado esperado: None.
    def _al_clic_probar_conexion(self, evento):
        if self._on_probar_conexion is not None:
            self._on_probar_conexion()

    # Propósito: construir la tarjeta izquierda principal (65% del ancho) con
    # barra de modos, chat con scroll interno y barra inferior contextual fija.
    # Parámetros: ninguno.
    # Resultado esperado: instancia de ft.Container con expand=65.
    def _construir_columna_izquierda(self):
        barra_modos = ft.Row(
            controls=[
                self._boton_modo_ruta,
                self._boton_modo_teoria,
                self._boton_modo_codigo,
            ],
            spacing=8,
            wrap=True,
        )

        barra_estado_derecha = ft.Row(
            controls=[
                self._pastilla_estado_grafo,
                self._boton_restaurar_rapido,
                self._boton_limpiar_chat,
            ],
            spacing=4,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            tight=True,
        )

        encabezado_chat = ft.Container(
            content=ft.Row(
                controls=[barra_modos, barra_estado_derecha],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.Padding.symmetric(horizontal=16, vertical=10),
        )

        barra_inferior = ft.Container(
            content=ft.Column(
                controls=[
                    self._titulo_contextual,
                    self._ayuda_contextual,
                    self._contenedor_preguntas_rapidas,
                    self._barra_inferior_texto,
                    self._barra_inferior_codigo,
                ],
                spacing=7,
                tight=True,
            ),
            padding=ft.Padding.symmetric(horizontal=16, vertical=12),
        )

        tarjeta_chat = ft.Container(
            content=ft.Column(
                controls=[
                    encabezado_chat,
                    ft.Divider(height=1, thickness=1, color=COLOR_BORDE),
                    self._lista_mensajes,
                    self._barra_progreso,
                    ft.Divider(height=1, thickness=1, color=COLOR_BORDE),
                    barra_inferior,
                ],
                spacing=0,
                expand=True,
            ),
            bgcolor=COLOR_TARJETA,
            border=ft.Border.all(1, COLOR_BORDE),
            border_radius=RADIO_TARJETA,
            expand=65,
        )
        return tarjeta_chat

    # Propósito: construir la columna derecha (35% del ancho) con las tarjetas
    # "Validación Python vs. IA" y "Configuración local de Ollama".
    # Parámetros: ninguno.
    # Resultado esperado: instancia de ft.Container con expand=35.
    def _construir_columna_derecha(self):
        tarjeta_validacion = TemaAcademico.crear_tarjeta(
            contenido=ft.Column(
                controls=[
                    ft.Text(
                        value="Validación Python vs. IA",
                        size=15,
                        weight=ft.FontWeight.W_700,
                        color=COLOR_TEXTO_PRINCIPAL,
                    ),
                    ft.Text(
                        value=(
                            "Python ejecuta el algoritmo exacto; la IA únicamente "
                            "explica los resultados verificados."
                        ),
                        size=11,
                        color=COLOR_TEXTO_SECUNDARIO,
                    ),
                    self._banner_validacion,
                    ft.Divider(height=8, thickness=1, color=COLOR_BORDE),
                    self._bloque_validacion_ruta,
                    self._bloque_contraste_pruebas,
                ],
                spacing=10,
                tight=True,
            ),
            relleno=16,
        )

        tarjeta_ollama = TemaAcademico.crear_tarjeta(
            contenido=ft.Column(
                controls=[
                    ft.Text(
                        value="Configuración local de Ollama",
                        size=15,
                        weight=ft.FontWeight.W_700,
                        color=COLOR_TEXTO_PRINCIPAL,
                    ),
                    self._dropdown_modelo_ollama,
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.LINK_ROUNDED, size=15, color=COLOR_TEXTO_SECUNDARIO),
                            self._texto_estado_conexion,
                        ],
                        spacing=6,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    self._boton_probar_conexion,
                ],
                spacing=12,
                tight=True,
            ),
            relleno=16,
        )

        return ft.Container(
            content=ft.Column(
                controls=[
                    tarjeta_validacion,
                    tarjeta_ollama,
                ],
                spacing=14,
                scroll=ft.ScrollMode.AUTO,
                expand=True,
            ),
            expand=35,
        )

    # Propósito: ensamblar el layout de dos columnas (65% / 35%) con altura
    # adaptada a la ventana (expand=True).
    # Parámetros: ninguno.
    # Resultado esperado: instancia de ft.Row raíz de la Vista 2.
    def _construir_layout(self):
        return ft.Row(
            controls=[
                self._construir_columna_izquierda(),
                self._construir_columna_derecha(),
            ],
            spacing=18,
            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
            expand=True,
        )

    # Propósito: devolver el control raíz de la Vista 2 para incrustarlo en MainLayout.
    # Parámetros: ninguno.
    # Resultado esperado: instancia de ft.Row raíz.
    def obtener_vista(self):
        return self._raiz

    # Propósito: cambiar inmediatamente el modo activo y refrescar los controles contextuales.
    # Parámetros:
    #   modo: MODO_RUTA, MODO_TEORIA o MODO_CODIGO.
    # Resultado esperado: None.
    def establecer_modo(self, modo):
        if modo not in (MODO_RUTA, MODO_TEORIA, MODO_CODIGO):
            raise ValueError("Modo de agente no reconocido: " + str(modo))

        self._modo_actual = modo
        self._aplicar_estilos_modo(modo)
        self._actualizar_preguntas_rapidas(modo)

        if modo == MODO_CODIGO:
            self._titulo_contextual.value = "Analizar código"
            self._ayuda_contextual.value = (
                "Elige un archivo o usa una pregunta rápida; el análisis se contrasta con unittest."
            )
            self._campo_consulta.hint_text = (
                "Ej: Revisa la lógica de src/dijkstra.py y compárala con las pruebas."
            )
            self._barra_inferior_texto.visible = True
            self._barra_inferior_codigo.visible = True
        elif modo == MODO_TEORIA:
            self._titulo_contextual.value = "Pregunta teórica"
            self._ayuda_contextual.value = (
                "Consulta el alcance de los algoritmos vistos y por qué responden problemas distintos."
            )
            self._campo_consulta.hint_text = (
                "Ej: ¿Por qué Kruskal, Prim, Fleury o flujo máximo no reemplazan a Dijkstra?"
            )
            self._barra_inferior_texto.visible = True
            self._barra_inferior_codigo.visible = False
        else:
            self._titulo_contextual.value = "Consultar ruta"
            self._ayuda_contextual.value = (
                "Pregunta por rutas, costos, cambios de peso o nodos seleccionados por Dijkstra."
            )
            self._campo_consulta.hint_text = (
                "Ej: ¿Cuál es la ruta de menor costo entre P y V? o ¿Qué pasa si D-F cambia a 500?"
            )
            self._barra_inferior_texto.visible = True
            self._barra_inferior_codigo.visible = False

    # Propósito: devolver el modo activo actual ("ruta", "teoria" o "codigo").
    # Parámetros: ninguno.
    # Resultado esperado: cadena del modo activo.
    def obtener_modo_actual(self):
        return self._modo_actual

    # Propósito: leer el texto escrito por el usuario en la barra de entrada.
    # Parámetros: ninguno.
    # Resultado esperado: cadena sin espacios extremos.
    def obtener_texto_consulta(self):
        if self._campo_consulta.value is None:
            return ""
        return self._campo_consulta.value.strip()

    # Propósito: limpiar el campo de entrada de consulta tras enviarlo.
    # Parámetros: ninguno.
    # Resultado esperado: None.
    def limpiar_campo_consulta(self):
        self._campo_consulta.value = ""

    # Propósito: devolver el archivo seleccionado en el dropdown de "Analizar código".
    # Parámetros: ninguno.
    # Resultado esperado: "src/models/dijkstra.py", "src/models/grafo.py" o "src/services/agente.py".
    def obtener_archivo_codigo_seleccionado(self):
        if self._dropdown_archivo_codigo.value is None:
            return "src/models/dijkstra.py"
        return self._dropdown_archivo_codigo.value

    # Propósito: activar o desactivar el indicador de progreso y bloquear botones
    # mientras una llamada en hilo secundario está en ejecución.
    # Parámetros:
    #   ocupado: True mientras Ollama o unittest están trabajando.
    #   mensaje: texto descriptivo junto al ProgressRing.
    # Resultado esperado: None.
    def establecer_estado_carga(self, ocupado, mensaje="Consultando a Ollama..."):
        self._texto_progreso.value = mensaje
        self._barra_progreso.visible = bool(ocupado)
        self._boton_enviar.disabled = bool(ocupado)
        self._boton_analizar_codigo.disabled = bool(ocupado)
        self._campo_consulta.disabled = bool(ocupado)

    # Propósito: agregar una burbuja de mensaje del usuario (fondo #1E293B, texto blanco).
    # Parámetros:
    #   texto: mensaje enviado por el usuario.
    # Resultado esperado: None.
    def agregar_mensaje_usuario(self, texto):
        burbuja = ft.Container(
            content=ft.Text(
                value=texto,
                size=13,
                color=COLOR_TARJETA,
                selectable=True,
            ),
            bgcolor=COLOR_PRIMARIO,
            border_radius=12,
            padding=ft.Padding.symmetric(horizontal=14, vertical=10),
        )
        fila = ft.Row(
            controls=[burbuja],
            alignment=ft.MainAxisAlignment.END,
        )
        self._lista_mensajes.controls.append(fila)

    # Propósito: agregar una burbuja de respuesta del agente (fondo #F8FAFC, borde #E2E8F0).
    # Parámetros:
    #   texto: respuesta generada por el modelo local.
    #   encabezado: texto superior de la burbuja.
    # Resultado esperado: None.
    def agregar_mensaje_agente(self, texto, encabezado="Agente IA · Explicación basada en Python"):
        burbuja = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.SMART_TOY_OUTLINED, size=14, color=COLOR_PRIMARIO),
                            ft.Text(
                                value=encabezado,
                                size=11,
                                weight=ft.FontWeight.W_700,
                                color=COLOR_PRIMARIO,
                            ),
                        ],
                        spacing=6,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.Text(
                        value=texto,
                        size=13,
                        color=COLOR_TEXTO_PRINCIPAL,
                        selectable=True,
                    ),
                ],
                spacing=6,
                tight=True,
            ),
            bgcolor=COLOR_BURBUJA_AGENTE,
            border=ft.Border.all(1, COLOR_BORDE),
            border_radius=12,
            padding=ft.Padding.symmetric(horizontal=14, vertical=10),
            expand=True,
        )
        fila = ft.Row(
            controls=[burbuja],
            alignment=ft.MainAxisAlignment.START,
        )
        self._lista_mensajes.controls.append(fila)

    # Propósito: vaciar la conversación actual en el ListView.
    # Parámetros: ninguno.
    # Resultado esperado: None.
    def limpiar_mensajes(self):
        self._lista_mensajes.controls.clear()

    # Propósito: actualizar la pastilla de estado del grafo en la barra superior
    # de la tarjeta izquierda y mostrar u ocultar el botón rápido "Restaurar".
    # Parámetros:
    #   modificado: True si el grafo activo tiene aristas modificadas.
    #   etiqueta: texto a mostrar ("Grafo: Original" o "Modificado: D-F=500...").
    # Resultado esperado: None.
    def actualizar_estado_grafo(self, modificado, etiqueta):
        self._texto_estado_grafo.value = etiqueta
        if modificado:
            self._texto_estado_grafo.color = COLOR_ERROR
            self._icono_estado_grafo.color = COLOR_ERROR
            self._pastilla_estado_grafo.bgcolor = COLOR_FONDO_ERROR
            self._pastilla_estado_grafo.border = ft.Border.all(1, COLOR_BORDE_ERROR)
            self._boton_restaurar_rapido.visible = True
        else:
            self._texto_estado_grafo.color = COLOR_PRIMARIO
            self._icono_estado_grafo.color = COLOR_PRIMARIO
            self._pastilla_estado_grafo.bgcolor = COLOR_SUPERFICIE_SUAVE
            self._pastilla_estado_grafo.border = ft.Border.all(1, COLOR_BORDE)
            self._boton_restaurar_rapido.visible = False

    # Propósito: restablecer la tarjeta de validación a su estado neutro inicial.
    # Parámetros: ninguno.
    # Resultado esperado: None.
    def mostrar_validacion_neutra(self):
        self._icono_banner_validacion.name = ft.Icons.HOURGLASS_EMPTY_ROUNDED
        self._icono_banner_validacion.color = COLOR_TEXTO_SECUNDARIO
        self._titulo_banner_validacion.value = "Esperando consulta"
        self._titulo_banner_validacion.color = COLOR_TEXTO_PRINCIPAL
        self._detalle_banner_validacion.value = (
            "Realiza una consulta de ruta o un análisis de código para ver la verificación."
        )
        self._detalle_banner_validacion.color = COLOR_TEXTO_SECUNDARIO
        self._banner_validacion.bgcolor = COLOR_SUPERFICIE_SUAVE
        self._banner_validacion.border = ft.Border.all(1, COLOR_BORDE)

        self._val_ruta_python.value = "—"
        self._val_costo_python.value = "—"
        self._val_nodos_extraidos.value = "—"
        self._val_relajaciones.value = "—"
        self._val_coincidencia.value = "—"
        self._val_coincidencia.color = COLOR_TEXTO_PRINCIPAL
        self._val_tiempo_dijkstra.value = "—"
        self._val_tiempo_agente.value = "—"
        self._val_memoria.value = "—"

        self._bloque_validacion_ruta.visible = True
        self._bloque_contraste_pruebas.visible = False

    # Propósito: mostrar los resultados de validación Python vs. IA para una
    # consulta de ruta (banner verde o rojo con motivo exacto y tabla clave-valor).
    # Parámetros:
    #   datos_validacion: diccionario estructurado preparado por AgenteController.
    # Resultado esperado: None.
    def mostrar_validacion_ruta(self, datos_validacion):
        if datos_validacion["valida"]:
            self._icono_banner_validacion.name = ft.Icons.CHECK_CIRCLE_OUTLINE_ROUNDED
            self._icono_banner_validacion.color = COLOR_VALIDO
            self._titulo_banner_validacion.value = "Respuesta verificada · Correcta"
            self._titulo_banner_validacion.color = COLOR_VALIDO
            self._detalle_banner_validacion.value = datos_validacion["motivo"]
            self._detalle_banner_validacion.color = COLOR_VALIDO
            self._banner_validacion.bgcolor = COLOR_FONDO_VALIDO
            self._banner_validacion.border = ft.Border.all(1, COLOR_BORDE_VALIDO)
        else:
            self._icono_banner_validacion.name = ft.Icons.ERROR_OUTLINE_ROUNDED
            self._icono_banner_validacion.color = COLOR_ERROR
            self._titulo_banner_validacion.value = "Inconsistencia detectada"
            self._titulo_banner_validacion.color = COLOR_ERROR
            self._detalle_banner_validacion.value = datos_validacion["motivo"]
            self._detalle_banner_validacion.color = COLOR_ERROR
            self._banner_validacion.bgcolor = COLOR_FONDO_ERROR
            self._banner_validacion.border = ft.Border.all(1, COLOR_BORDE_ERROR)

        self._val_ruta_python.value = datos_validacion["ruta_python"]
        self._val_costo_python.value = datos_validacion["costo_python"]
        self._val_nodos_extraidos.value = datos_validacion["nodos_extraidos"]
        self._val_relajaciones.value = datos_validacion["relajaciones"]

        if datos_validacion["coincide_ruta"]:
            self._val_coincidencia.value = "Sí"
            self._val_coincidencia.color = COLOR_VALIDO
        else:
            self._val_coincidencia.value = "No"
            self._val_coincidencia.color = COLOR_ERROR

        self._val_tiempo_dijkstra.value = datos_validacion["tiempo_dijkstra"]
        self._val_tiempo_agente.value = datos_validacion["tiempo_agente"]
        self._val_memoria.value = datos_validacion["memoria"]

        self._bloque_validacion_ruta.visible = True
        self._bloque_contraste_pruebas.visible = False

    # Propósito: mostrar el bloque de contraste con pruebas unitarias (unittest)
    # cuando el usuario ejecuta el modo "Analizar código".
    # Parámetros:
    #   archivo: nombre del archivo analizado (ej. "src/models/dijkstra.py").
    #   pruebas: diccionario retornado por AgenteModel.ejecutar_pruebas_unitarias().
    # Resultado esperado: None.
    def mostrar_contraste_pruebas(self, archivo, pruebas):
        resumen_corto = (
            str(pruebas["aprobadas"]) + "/" + str(pruebas["ejecutadas"])
            + " pruebas unitarias aprobadas"
        )
        total_fallos = pruebas["fallidas"] + pruebas["errores"]

        if pruebas["exitoso"]:
            self._icono_banner_validacion.name = ft.Icons.VERIFIED_OUTLINED
            self._icono_banner_validacion.color = COLOR_VALIDO
            self._titulo_banner_validacion.value = "Pruebas automatizadas aprobadas"
            self._titulo_banner_validacion.color = COLOR_VALIDO
            self._detalle_banner_validacion.value = resumen_corto
            self._detalle_banner_validacion.color = COLOR_VALIDO
            self._banner_validacion.bgcolor = COLOR_FONDO_VALIDO
            self._banner_validacion.border = ft.Border.all(1, COLOR_BORDE_VALIDO)
            self._val_pruebas_resumen.color = COLOR_VALIDO
            self._val_pruebas_fallidas.color = COLOR_TEXTO_PRINCIPAL
        else:
            self._icono_banner_validacion.name = ft.Icons.ERROR_OUTLINE_ROUNDED
            self._icono_banner_validacion.color = COLOR_ERROR
            self._titulo_banner_validacion.value = "Fallos detectados en unittest"
            self._titulo_banner_validacion.color = COLOR_ERROR
            self._detalle_banner_validacion.value = resumen_corto
            self._detalle_banner_validacion.color = COLOR_ERROR
            self._banner_validacion.bgcolor = COLOR_FONDO_ERROR
            self._banner_validacion.border = ft.Border.all(1, COLOR_BORDE_ERROR)
            self._val_pruebas_resumen.color = COLOR_ERROR
            self._val_pruebas_fallidas.color = COLOR_ERROR

        self._val_pruebas_archivo.value = archivo
        self._val_pruebas_resumen.value = resumen_corto
        self._val_pruebas_ejecutadas.value = str(pruebas["ejecutadas"])
        self._val_pruebas_aprobadas.value = str(pruebas["aprobadas"])
        self._val_pruebas_fallidas.value = str(total_fallos)
        self._val_pruebas_duracion.value = str(pruebas["duracion_ms"]) + " ms"

        self._bloque_validacion_ruta.visible = False
        self._bloque_contraste_pruebas.visible = True

    # Propósito: poblar el dropdown "Modelo Ollama" con los modelos detectados y
    # reflejar el modelo activo sincronizado con el AppBar.
    # Parámetros:
    #   modelos: lista de tags instalados en Ollama.
    #   modelo_activo: tag actualmente seleccionado.
    #   conectado: booleano de estado de conexión.
    #   mensaje: texto de estado de conexión (opcional).
    # Resultado esperado: None.
    def actualizar_configuracion_ollama(self, modelos, modelo_activo, conectado, mensaje=""):
        opciones = []
        lista_final = list(modelos)
        if modelo_activo not in lista_final and modelo_activo != "":
            lista_final.insert(0, modelo_activo)
        for tag in lista_final:
            opciones.append(ft.dropdown.Option(key=tag, text=tag))
        self._dropdown_modelo_ollama.options = opciones
        self._dropdown_modelo_ollama.value = modelo_activo

        if conectado:
            self._texto_estado_conexion.value = "http://localhost:11434 · Conectado"
            self._texto_estado_conexion.color = COLOR_VALIDO
        else:
            self._texto_estado_conexion.value = "http://localhost:11434 · Desconectado"
            self._texto_estado_conexion.color = COLOR_ERROR
