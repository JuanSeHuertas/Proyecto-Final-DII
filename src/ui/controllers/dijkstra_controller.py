# Integrante 1: Juan Sebastián Huertas Montoya – 2459505
# Integrante 2: Juan Esteban Herrera Jaramillo – 2569084
# Integrante 3: Juan José Cardona Rodríguez – 2569066
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5
#
# Archivo: src/ui/controllers/dijkstra_controller.py
# Propósito: controlador MVC de la Vista 1 (Dijkstra). Coordina DijkstraModel,
# AppStateModel y DijkstraView para calcular rutas, cargar CSVs, modificar y
# restaurar pesos, validar entradas y exportar gráficas PNG.

import flet as ft

from src.models.dijkstra import INFINITO
from src.ui.theme import mostrar_alerta
from src.ui.views.dijkstra_view import DijkstraView


class DijkstraController:
    """Controlador MVC para la interacción completa de la pestaña Dijkstra."""

    # Propósito: inicializar el controlador de Dijkstra, registrar los FilePickers
    # como servicios de la página y enlazar la vista con el estado compartido.
    # Parámetros:
    #   page: instancia de ft.Page de Flet.
    #   app_state: instancia compartida de AppStateModel.
    #   dijkstra_model: instancia de DijkstraModel.
    # Resultado esperado: instancia de DijkstraController lista para inicializar().
    def __init__(self, page, app_state, dijkstra_model):
        self._page = page
        self._app_state = app_state
        self._dijkstra_model = dijkstra_model
        self._ultimo_resultado = None
        self._ultimo_titulo_grafica = "Grafo ponderado del proyecto"
        self._actualizando_desde_controlador = False

        self._picker_cargar_csv = ft.FilePicker()
        self._picker_exportar_png = ft.FilePicker()
        self._page.services.extend([self._picker_cargar_csv, self._picker_exportar_png])

        self._vista = DijkstraView(
            on_calcular=self.calcular_ruta,
            on_cargar_csv=self.abrir_selector_csv,
            on_aplicar_cambio=self.aplicar_cambio_peso,
            on_restaurar_grafo=self.restaurar_grafo_original,
            on_exportar_png=self.abrir_exportar_png,
            on_seleccionar_arista=self.manejar_seleccion_arista,
        )
        self._app_state.registrar_listener(self._al_cambiar_estado_global)

    # Propósito: devolver el control raíz de DijkstraView para montarlo en MainLayout.
    # Parámetros: ninguno.
    # Resultado esperado: instancia de ft.Row correspondiente a la Vista 1.
    def obtener_vista(self):
        return self._vista.obtener_vista()

    # Propósito: devolver la instancia de DijkstraView (útil para pruebas e inspección).
    # Parámetros: ninguno.
    # Resultado esperado: instancia de DijkstraView.
    def obtener_objeto_vista(self):
        return self._vista

    # Propósito: poblar inicialmente los selectores de nodos y aristas y ejecutar
    # automáticamente el cálculo inicial P -> V al abrir la aplicación.
    # Parámetros: ninguno.
    # Resultado esperado: diccionario con el resultado inicial de Dijkstra.
    def inicializar(self):
        self._sincronizar_selectores(preferir_por_defecto=True)
        return self.calcular_ruta()

    # Propósito: sincronizar los dropdowns de nodos y aristas de la vista con el
    # estado actual del grafo mantenido por AppStateModel.
    # Parámetros:
    #   preferir_por_defecto: si es True selecciona P y V cuando existan en el grafo.
    #   clave_arista_preferida: clave "u|v" a conservar seleccionada (opcional).
    # Resultado esperado: None.
    def _sincronizar_selectores(self, preferir_por_defecto=False, clave_arista_preferida=None):
        vertices = self._dijkstra_model.obtener_vertices()
        significados = self._dijkstra_model.obtener_significados()

        origen_actual = self._vista.obtener_origen_seleccionado()
        destino_actual = self._vista.obtener_destino_seleccionado()

        if preferir_por_defecto or origen_actual not in vertices:
            if "P" in vertices:
                origen_actual = "P"
            elif len(vertices) > 0:
                origen_actual = vertices[0]
            else:
                origen_actual = None

        if preferir_por_defecto or destino_actual not in vertices:
            if "V" in vertices:
                destino_actual = "V"
            elif len(vertices) > 1:
                destino_actual = vertices[-1]
            elif len(vertices) == 1:
                destino_actual = vertices[0]
            else:
                destino_actual = None

        self._vista.poblar_nodos(vertices, significados, origen_actual, destino_actual)

        aristas_con_estado = self._dijkstra_model.obtener_aristas_con_estado()
        clave_objetivo = clave_arista_preferida
        if clave_objetivo is None:
            clave_objetivo = self._vista.obtener_arista_seleccionada()
        if preferir_por_defecto and clave_objetivo is None:
            clave_objetivo = "D|F"

        self._vista.poblar_aristas(aristas_con_estado, clave_seleccionada=clave_objetivo)
        self._actualizar_campo_peso_para_arista(self._vista.obtener_arista_seleccionada())

    # Propósito: colocar en el campo numérico el peso vigente de la arista elegida.
    # Parámetros:
    #   clave_arista: cadena con formato "u|v".
    # Resultado esperado: None.
    def _actualizar_campo_peso_para_arista(self, clave_arista):
        if clave_arista is None or "|" not in clave_arista:
            self._vista.establecer_texto_peso("")
            return
        partes = clave_arista.split("|", 1)
        u_obj = partes[0]
        v_obj = partes[1]
        aristas = self._dijkstra_model.obtener_aristas_con_estado()
        for arista in aristas:
            coincide_directo = arista["u"] == u_obj and arista["v"] == v_obj
            coincide_inverso = arista["u"] == v_obj and arista["v"] == u_obj
            if coincide_directo or coincide_inverso:
                self._vista.establecer_texto_peso(str(arista["peso_actual"]))
                return

    # Propósito: responder al cambio de selección en el dropdown de aristas.
    # Parámetros:
    #   clave_arista: cadena con formato "u|v".
    # Resultado esperado: None.
    def manejar_seleccion_arista(self, clave_arista):
        self._actualizar_campo_peso_para_arista(clave_arista)
        self._page.update()

    # Propósito: reaccionar cuando otro módulo (por ejemplo el Agente IA) modifique
    # o restaure el grafo compartido en AppStateModel.
    # Parámetros:
    #   evento: tipo de evento emitido por AppStateModel.
    # Resultado esperado: None.
    def _al_cambiar_estado_global(self, evento):
        if evento != "grafo":
            return
        if self._actualizando_desde_controlador:
            return
        self._sincronizar_selectores(preferir_por_defecto=False)
        self.calcular_ruta()

    # Propósito: construir las filas formateadas para el DataTable de resultados
    # detallados a partir del diccionario devuelto por Dijkstra.
    # Parámetros:
    #   resultado: diccionario retornado por DijkstraModel.ejecutar_dijkstra().
    # Resultado esperado: lista de diccionarios listos para renderizar en DijkstraView.
    def _construir_filas_tabla(self, resultado):
        vertices = self._dijkstra_model.obtener_vertices()
        ruta_set = set(resultado["ruta"])
        orden_seleccion = resultado["orden_seleccion"]

        posicion_seleccion = {}
        for indice in range(len(orden_seleccion)):
            posicion_seleccion[orden_seleccion[indice]] = indice + 1

        filas = []
        for vertice in vertices:
            distancia = resultado["distancias"].get(vertice, INFINITO)
            es_infinito = distancia == INFINITO
            esta_fijado = vertice in posicion_seleccion

            if es_infinito:
                distancia_texto = self._dijkstra_model.formatear_distancia(INFINITO)
            elif esta_fijado:
                distancia_texto = str(distancia) + " m"
            else:
                distancia_texto = str(distancia) + " m (provisional)"

            predecesor = resultado["predecesores"].get(vertice)
            if predecesor is None:
                predecesor_texto = "—"
            else:
                predecesor_texto = str(predecesor)

            if esta_fijado:
                orden_texto = "#" + str(posicion_seleccion[vertice])
            elif es_infinito:
                orden_texto = "No fijado"
            else:
                orden_texto = "No fijado (provisional)"

            filas.append({
                "nodo": vertice,
                "distancia_texto": distancia_texto,
                "predecesor_texto": predecesor_texto,
                "orden_texto": orden_texto,
                "en_ruta": vertice in ruta_set,
                "es_infinito": es_infinito,
            })
        return filas

    # Propósito: ejecutar Dijkstra con los parámetros seleccionados en la vista,
    # renderizar la gráfica base64 y actualizar KPIs y tabla detallada.
    # Parámetros: ninguno.
    # Resultado esperado: diccionario con el resultado calculado o None si hubo error.
    def calcular_ruta(self):
        origen = self._vista.obtener_origen_seleccionado()
        destino = self._vista.obtener_destino_seleccionado()
        version = self._vista.obtener_version_seleccionada()

        if origen is None or destino is None:
            self._mostrar_alerta("Selecciona un vértice de origen y uno de destino.", es_error=True)
            return None

        try:
            resultado = self._dijkstra_model.ejecutar_dijkstra(
                origen,
                destino,
                version=version,
            )
        except ValueError as error:
            self._mostrar_alerta(str(error), es_error=True)
            return None

        if resultado["costo"] is None:
            titulo = "Sin ruta disponible entre " + origen + " y " + destino
        else:
            titulo = (
                "Ruta óptima: " + " → ".join(resultado["ruta"])
                + " (costo " + str(resultado["costo"]) + " m)"
            )

        imagen_base64 = self._dijkstra_model.renderizar_grafo_base64(
            ruta=resultado["ruta"],
            titulo=titulo,
        )
        filas_tabla = self._construir_filas_tabla(resultado)

        self._ultimo_resultado = resultado
        self._ultimo_titulo_grafica = titulo
        self._vista.mostrar_resultado(resultado, imagen_base64, filas_tabla)
        self._page.update()
        return resultado

    # Propósito: validar el nuevo peso ingresado, aplicarlo en AppStateModel
    # y recalcular automáticamente la ruta óptima y la gráfica.
    # Parámetros: ninguno.
    # Resultado esperado: True si el cambio se aplicó correctamente, False si falló.
    def aplicar_cambio_peso(self):
        clave_arista = self._vista.obtener_arista_seleccionada()
        if clave_arista is None or "|" not in clave_arista:
            self._mostrar_alerta("Selecciona una arista válida para modificar.", es_error=True)
            return False

        texto_peso = self._vista.obtener_texto_nuevo_peso()
        if texto_peso == "":
            self._mostrar_alerta("Ingresa un nuevo peso numérico no negativo.", es_error=True)
            return False

        try:
            nuevo_peso = int(texto_peso)
        except ValueError:
            self._mostrar_alerta(
                "Valor inválido: ingresa un número entero para el peso (ej. 500).",
                es_error=True,
            )
            return False

        if nuevo_peso < 0:
            self._mostrar_alerta(
                "Dijkstra no admite pesos negativos. Ingresa un valor mayor o igual a 0.",
                es_error=True,
            )
            return False

        partes = clave_arista.split("|", 1)
        u = partes[0]
        v = partes[1]

        self._actualizando_desde_controlador = True
        try:
            cambiado = self._dijkstra_model.cambiar_peso_arista(u, v, nuevo_peso)
        except ValueError as error:
            self._actualizando_desde_controlador = False
            self._mostrar_alerta(str(error), es_error=True)
            return False
        self._actualizando_desde_controlador = False

        if not cambiado:
            self._mostrar_alerta(
                "La arista " + u + "–" + v + " no existe en el grafo activo.",
                es_error=True,
            )
            return False

        self._sincronizar_selectores(
            preferir_por_defecto=False,
            clave_arista_preferida=clave_arista,
        )
        self.calcular_ruta()
        self._mostrar_alerta(
            "Peso de " + u + "–" + v + " actualizado a " + str(nuevo_peso) + " m. Ruta recalculada.",
            es_error=False,
        )
        return True

    # Propósito: restaurar los 13 pesos originales del grafo del proyecto,
    # sincronizar toda la aplicación y recalcular la ruta inicial P -> V.
    # Parámetros: ninguno.
    # Resultado esperado: None.
    def restaurar_grafo_original(self):
        self._actualizando_desde_controlador = True
        self._dijkstra_model.restaurar_grafo()
        self._actualizando_desde_controlador = False

        self._sincronizar_selectores(preferir_por_defecto=True)
        self.calcular_ruta()
        self._mostrar_alerta(
            "Se restauraron los 13 pesos originales del grafo.",
            es_error=False,
        )

    # Propósito: abrir el diálogo nativo del sistema para elegir un archivo CSV.
    # Parámetros: ninguno.
    # Resultado esperado: None.
    def abrir_selector_csv(self):
        self._page.run_task(self._seleccionar_csv)

    # Propósito: esperar de forma asíncrona la selección del archivo CSV en FilePicker.
    # Parámetros: ninguno.
    # Resultado esperado: None (entrega la lista de archivos a _al_resultado_cargar_csv).
    async def _seleccionar_csv(self):
        archivos = await self._picker_cargar_csv.pick_files(
            dialog_title="Cargar grafo desde archivo CSV",
            file_type=ft.FilePickerFileType.CUSTOM,
            allowed_extensions=["csv"],
            allow_multiple=False,
        )
        self._al_resultado_cargar_csv(archivos)

    # Propósito: procesar el archivo CSV seleccionado por el usuario con manejo
    # seguro de errores si el formato o los pesos son inválidos.
    # Parámetros:
    #   archivos: archivos seleccionados en el diálogo.
    # Resultado esperado: None.
    def _al_resultado_cargar_csv(self, archivos):
        if not archivos:
            return
        ruta_archivo = archivos[0].path
        if ruta_archivo is None or ruta_archivo == "":
            self._mostrar_alerta("No se pudo obtener la ruta del archivo CSV.", es_error=True)
            return

        self._actualizando_desde_controlador = True
        try:
            resumen = self._dijkstra_model.cargar_grafo_desde_csv(ruta_archivo)
        except (ValueError, OSError) as error:
            self._actualizando_desde_controlador = False
            self._mostrar_alerta("Error al cargar CSV: " + str(error), es_error=True)
            return
        self._actualizando_desde_controlador = False

        self._sincronizar_selectores(preferir_por_defecto=True)
        self.calcular_ruta()
        self._mostrar_alerta(
            "Grafo cargado (" + str(resumen["vertices"]) + " vértices, "
            + str(resumen["aristas"]) + " aristas).",
            es_error=False,
        )

    # Propósito: abrir el diálogo nativo para elegir dónde guardar la gráfica PNG.
    # Parámetros: ninguno.
    # Resultado esperado: None.
    def abrir_exportar_png(self):
        self._page.run_task(self._seleccionar_destino_png)

    # Propósito: esperar de forma asíncrona la ruta de guardado PNG en FilePicker.
    # Parámetros: ninguno.
    # Resultado esperado: None (entrega la ruta elegida a _al_resultado_exportar_png).
    async def _seleccionar_destino_png(self):
        ruta = await self._picker_exportar_png.save_file(
            dialog_title="Exportar visualización del grafo como PNG",
            file_name="ruta_dijkstra.png",
            file_type=ft.FilePickerFileType.CUSTOM,
            allowed_extensions=["png"],
        )
        self._al_resultado_exportar_png(ruta)

    # Propósito: guardar la imagen PNG actual en la ruta elegida por el usuario.
    # Parámetros:
    #   ruta: ruta seleccionada en el diálogo.
    # Resultado esperado: None.
    def _al_resultado_exportar_png(self, ruta):
        if ruta is None or ruta.strip() == "":
            return
        ruta_destino = ruta.strip()
        if not ruta_destino.lower().endswith(".png"):
            ruta_destino = ruta_destino + ".png"

        ruta_optima = []
        if self._ultimo_resultado is not None:
            ruta_optima = self._ultimo_resultado["ruta"]

        try:
            self._dijkstra_model.exportar_png(
                ruta_destino,
                ruta=ruta_optima,
                titulo=self._ultimo_titulo_grafica,
            )
        except OSError as error:
            self._mostrar_alerta("No se pudo guardar el PNG: " + str(error), es_error=True)
            return

        self._mostrar_alerta("Gráfica exportada en " + ruta_destino, es_error=False)

    # Propósito: mostrar una notificación SnackBar clara al usuario (verde para
    # éxito o rojo crimson para errores de validación).
    # Parámetros:
    #   mensaje: texto de la notificación.
    #   es_error: True para estilo de error, False para estilo de confirmación.
    # Resultado esperado: None.
    def _mostrar_alerta(self, mensaje, es_error=False):
        mostrar_alerta(self._page, mensaje, es_error)
