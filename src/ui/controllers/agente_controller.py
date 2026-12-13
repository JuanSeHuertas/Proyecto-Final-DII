# Integrante 1: Juan Sebastián Huertas Montoya – 2459505
# Integrante 2: Juan Esteban Herrera Jaramillo – 2569084
# Integrante 3: Juan José Cardona Rodríguez – 2569066
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5
#
# Archivo: src/ui/controllers/agente_controller.py
# Propósito: controlador MVC de la Vista 2 (Agente IA Local). Ejecuta todas las
# llamadas a Ollama y unittest en hilos secundarios para mantener la interfaz
# fluida, sincroniza cambios de pesos con AppStateModel y alimenta la tarjeta de
# validación Python vs. IA.

from src.ui.theme import mostrar_alerta
from src.ui.views.agente_view import (
    MODO_CODIGO,
    MODO_RUTA,
    MODO_TEORIA,
    AgenteView,
)


class AgenteController:
    """Controlador MVC para la interacción con el Agente IA Local en Flet."""

    # Propósito: inicializar el controlador del agente, crear AgenteView y
    # suscribirse a los eventos globales de AppStateModel.
    # Parámetros:
    #   page: instancia de ft.Page de Flet.
    #   app_state: instancia compartida de AppStateModel.
    #   agente_model: instancia de AgenteModel.
    # Resultado esperado: instancia de AgenteController lista para inicializar().
    def __init__(self, page, app_state, agente_model):
        self._page = page
        self._app_state = app_state
        self._agente_model = agente_model
        self._origen_actual = "P"
        self._destino_actual = "V"
        self._ocupado = False

        self._vista = AgenteView(
            on_cambiar_modo=self.manejar_cambio_modo,
            on_enviar_mensaje=self.manejar_envio_mensaje,
            on_analizar_codigo=self.manejar_analizar_codigo,
            on_limpiar_chat=self.manejar_limpiar_chat,
            on_restaurar_grafo=self.manejar_restaurar_grafo,
            on_cambiar_modelo=self.manejar_cambio_modelo,
            on_probar_conexion=self.manejar_probar_conexion,
        )
        self._app_state.registrar_listener(self._al_cambiar_estado_global)

    # Propósito: devolver el control raíz de AgenteView para montarlo en MainLayout.
    # Parámetros: ninguno.
    # Resultado esperado: instancia de ft.Row correspondiente a la Vista 2.
    def obtener_vista(self):
        return self._vista.obtener_vista()

    # Propósito: devolver la instancia de AgenteView para inspección o pruebas.
    # Parámetros: ninguno.
    # Resultado esperado: instancia de AgenteView.
    def obtener_objeto_vista(self):
        return self._vista

    # Propósito: inicializar el estado visual del chat, la pastilla del grafo y
    # el selector de modelos de Ollama al arrancar la aplicación.
    # Parámetros: ninguno.
    # Resultado esperado: None.
    def inicializar(self):
        self._sincronizar_estado_grafo()
        self._sincronizar_config_ollama()
        self._vista.mostrar_validacion_neutra()
        self._vista.agregar_mensaje_agente(
            texto=(
                "Hola. Soy el asistente local de Matemáticas Discretas II. "
                "Python calcula siempre la ruta exacta con Dijkstra y yo explico el "
                "resultado, respondo preguntas teóricas o analizo el código contrastándolo "
                "con las pruebas unitarias."
            ),
            encabezado="Agente IA · Explicación basada en Python",
        )

    # Propósito: construir la etiqueta de la pastilla de estado del grafo en la
    # barra superior de la tarjeta del chat ("Grafo: Original" o "Modificado: D-F=500...").
    # Parámetros: ninguno.
    # Resultado esperado: tupla (modificado_bool, etiqueta_texto).
    def _formatear_estado_grafo(self):
        if not self._app_state.esta_grafo_modificado():
            return (False, "Grafo: Original")

        modificadas = self._app_state.obtener_aristas_modificadas()
        if len(modificadas) == 0:
            return (True, "Modificado: CSV externo")

        partes = []
        for clave in modificadas:
            info = modificadas[clave]
            partes.append(
                info["u"] + "-" + info["v"] + "=" + str(info["peso_actual"])
            )

        if len(partes) <= 2:
            resumen = ", ".join(partes)
        else:
            extra = len(partes) - 2
            resumen = partes[0] + ", " + partes[1] + " (+" + str(extra) + ")"
        return (True, "Modificado: " + resumen)

    # Propósito: sincronizar la pastilla del grafo en AgenteView con AppStateModel.
    # Parámetros: ninguno.
    # Resultado esperado: None.
    def _sincronizar_estado_grafo(self):
        modificado, etiqueta = self._formatear_estado_grafo()
        self._vista.actualizar_estado_grafo(modificado, etiqueta)

    # Propósito: sincronizar el dropdown de modelos y estado de conexión de Ollama
    # con AppStateModel (manteniendo el mismo tag exacto que el AppBar).
    # Parámetros: ninguno.
    # Resultado esperado: None.
    def _sincronizar_config_ollama(self):
        modelos = self._app_state.obtener_modelos_disponibles()
        modelo_activo = self._app_state.obtener_modelo_ollama()
        conectado = self._app_state.esta_ollama_conectado()
        mensaje = self._app_state.obtener_mensaje_ollama()
        self._vista.actualizar_configuracion_ollama(
            modelos,
            modelo_activo,
            conectado,
            mensaje,
        )

    # Propósito: reaccionar a los cambios emitidos por AppStateModel.
    # Parámetros:
    #   evento: tipo de evento ("grafo", "modelo" u "ollama").
    # Resultado esperado: None.
    def _al_cambiar_estado_global(self, evento):
        if evento == "grafo":
            vertices = self._app_state.obtener_vertices()
            if vertices and self._origen_actual not in vertices:
                self._origen_actual = vertices[0]
            if vertices and self._destino_actual not in vertices:
                self._destino_actual = vertices[-1]
            self._sincronizar_estado_grafo()
        elif evento == "modelo" or evento == "ollama":
            self._sincronizar_config_ollama()
        self._page.update()

    # Propósito: cambiar el modo exclusivo activo en la barra superior del chat.
    # Parámetros:
    #   modo: MODO_RUTA, MODO_TEORIA o MODO_CODIGO.
    # Resultado esperado: None.
    def manejar_cambio_modo(self, modo):
        self._vista.establecer_modo(modo)
        self._page.update()

    # Propósito: limpiar el historial de mensajes del chat y restablecer la validación.
    # Parámetros: ninguno.
    # Resultado esperado: None.
    def manejar_limpiar_chat(self):
        self._vista.limpiar_mensajes()
        self._vista.mostrar_validacion_neutra()
        self._page.update()

    # Propósito: restaurar los pesos originales desde el botón rápido de la tarjeta.
    # Parámetros: ninguno.
    # Resultado esperado: None.
    def manejar_restaurar_grafo(self):
        self._app_state.restaurar_grafo_original()
        self._mostrar_alerta("Se restauraron los pesos originales del grafo.", es_error=False)

    # Propósito: actualizar el modelo de Ollama seleccionado en AppStateModel
    # para sincronizar el AppBar y el backend agente.py.
    # Parámetros:
    #   nombre_modelo: tag exacto elegido en el dropdown.
    # Resultado esperado: None.
    def manejar_cambio_modelo(self, nombre_modelo):
        if nombre_modelo is None or nombre_modelo.strip() == "":
            return
        self._app_state.establecer_modelo_ollama(nombre_modelo)

    # Propósito: iniciar la prueba de conexión a Ollama en un hilo secundario.
    # Parámetros: ninguno.
    # Resultado esperado: None.
    def manejar_probar_conexion(self):
        if self._ocupado:
            return
        self._ocupado = True
        self._vista.establecer_estado_carga(True, "Probando conexión con Ollama...")
        self._page.update()
        self._page.run_thread(self._ejecutar_prueba_conexion_hilo)

    # Propósito: ejecutar agente.revisar_ollama() y recargar modelos en hilo secundario.
    # Parámetros: ninguno.
    # Resultado esperado: None.
    def _ejecutar_prueba_conexion_hilo(self):
        try:
            resultado = self._agente_model.probar_conexion_ollama()
            self._sincronizar_config_ollama()
            self._mostrar_alerta(
                resultado["mensaje"],
                es_error=not resultado["conectado"],
            )
        finally:
            self._ocupado = False
            self._vista.establecer_estado_carga(False)
            self._page.update()

    # Propósito: formatear la cadena comparativa de memoria RAM (Python vs. Ollama).
    # Parámetros:
    #   memoria: diccionario retornado por AgenteModel.obtener_memoria_sistema().
    # Resultado esperado: texto legible para la tarjeta de validación.
    def _formatear_memoria(self, memoria):
        texto_python = "Python: " + str(memoria["python_ram_mb"]) + " MB"
        if memoria["ollama_ram_mb"] is not None:
            texto_ollama = "Ollama: " + str(memoria["ollama_ram_mb"]) + " MB"
        else:
            texto_ollama = "Ollama: N/D"
        return texto_python + " | " + texto_ollama

    # Propósito: iniciar el envío de una consulta de texto (ruta o teoría) en hilo secundario.
    # Parámetros: ninguno.
    # Resultado esperado: None.
    def manejar_envio_mensaje(self):
        if self._ocupado:
            return
        consulta = self._vista.obtener_texto_consulta()
        if consulta == "":
            return

        modo = self._vista.obtener_modo_actual()
        if modo == MODO_CODIGO:
            archivo = self._vista.obtener_archivo_codigo_seleccionado()
            self._iniciar_analisis_codigo(archivo, consulta)
            return

        self._vista.agregar_mensaje_usuario(consulta)
        self._vista.limpiar_campo_consulta()
        self._ocupado = True

        if modo == MODO_TEORIA:
            mensaje_espera = "Consultando fundamentos teóricos en Ollama..."
        else:
            mensaje_espera = "Calculando Dijkstra en Python y generando explicación en Ollama..."

        self._vista.establecer_estado_carga(True, mensaje_espera)
        self._page.update()

        self._page.run_thread(self._procesar_consulta_hilo, consulta, modo)

    # Propósito: procesar una consulta de ruta o teoría en un hilo secundario sin
    # bloquear la interfaz de Flet.
    # Parámetros:
    #   consulta: pregunta escrita por el usuario.
    #   modo: MODO_RUTA o MODO_TEORIA.
    # Resultado esperado: None.
    def _procesar_consulta_hilo(self, consulta, modo):
        try:
            if modo == MODO_TEORIA:
                respuesta = self._agente_model.consultar_teoria(consulta)
                self._vista.agregar_mensaje_agente(
                    texto=respuesta,
                    encabezado="Agente IA · Explicación basada en Python",
                )
                return

            # Modo ruta: detectar todos los cambios de peso explícitos.
            cambios = self._agente_model.detectar_cambios_peso(consulta)
            consulta_para_modelo = consulta
            nota_cambio = ""

            if cambios:
                vertices_consulta = self._agente_model.identificar_vertices(consulta)
                vertices_aristas = []
                for cambio in cambios:
                    vertices_aristas.append(cambio["u"])
                    vertices_aristas.append(cambio["v"])

                extremos_ruta = []
                for vertice in vertices_consulta:
                    if vertice not in vertices_aristas and vertice not in extremos_ruta:
                        extremos_ruta.append(vertice)
                if len(extremos_ruta) >= 2:
                    self._origen_actual = extremos_ruta[0]
                    self._destino_actual = extremos_ruta[1]

                for cambio in cambios:
                    if cambio["nuevo_peso"] is None:
                        u = cambio["u"]
                        v = cambio["v"]
                        self._vista.agregar_mensaje_agente(
                            texto=(
                                "Indica el nuevo peso numérico para la arista " + u + "-" + v
                                + ". Por ejemplo: '¿Qué sucede si el peso de " + u + "-" + v
                                + " cambia a 500?'"
                            ),
                            encabezado="Agente IA · Explicación basada en Python",
                        )
                        return
                    if cambio["nuevo_peso"] < 0:
                        self._vista.agregar_mensaje_agente(
                            texto=(
                                "Dijkstra no admite pesos negativos. Ingresa un peso "
                                "mayor o igual a 0."
                            ),
                            encabezado="Agente IA · Explicación basada en Python",
                        )
                        return

                cambios_aplicados = []
                for cambio in cambios:
                    u = cambio["u"]
                    v = cambio["v"]
                    nuevo_peso = cambio["nuevo_peso"]
                    cambiado = self._app_state.modificar_peso(u, v, nuevo_peso)
                    if not cambiado:
                        self._vista.agregar_mensaje_agente(
                            texto="La arista " + u + "-" + v + " no existe en el grafo activo.",
                            encabezado="Agente IA · Explicación basada en Python",
                        )
                        return
                    cambios_aplicados.append(
                        u + "-" + v + " = " + str(nuevo_peso) + " m"
                    )

                nota_cambio = (
                    "[Cambios aplicados en el grafo: "
                    + "; ".join(cambios_aplicados) + "]\n\n"
                )
                consulta_para_modelo = (
                    consulta + " (explica la nueva ruta de "
                    + self._origen_actual + " a " + self._destino_actual + ")"
                )
            else:
                vertices = self._agente_model.identificar_vertices(consulta)
                if len(vertices) >= 2:
                    self._origen_actual = vertices[0]
                    self._destino_actual = vertices[1]

            salida = self._agente_model.consultar_ruta(
                self._origen_actual,
                self._destino_actual,
                consulta_para_modelo,
            )
            resultado = salida["resultado"]
            diagnostico = self._agente_model.diagnosticar_validacion(
                salida["respuesta"],
                resultado,
                consulta=consulta,
            )
            memoria = self._agente_model.obtener_memoria_sistema()

            if resultado["costo"] is None:
                ruta_texto = "Sin ruta"
                costo_texto = "∞"
            else:
                ruta_texto = " → ".join(resultado["ruta"])
                costo_texto = str(resultado["costo"]) + " m"

            nodos_texto = (
                str(resultado["nodos_extraidos"])
                + " (" + ", ".join(resultado["orden_seleccion"]) + ")"
            )
            datos_validacion = {
                "valida": diagnostico["valida"],
                "coincide_ruta": diagnostico["coincide_ruta"],
                "motivo": diagnostico["motivo"],
                "ruta_python": ruta_texto,
                "costo_python": costo_texto,
                "nodos_extraidos": nodos_texto,
                "relajaciones": str(resultado["relajaciones_exitosas"]),
                "tiempo_dijkstra": str(round(salida["tiempo_dijkstra_ms"], 4)) + " ms",
                "tiempo_agente": str(round(salida["tiempo_total_ms"] / 1000.0, 2)) + " s",
                "memoria": self._formatear_memoria(memoria),
            }

            self._vista.agregar_mensaje_agente(
                texto=nota_cambio + salida["respuesta"],
                encabezado="Agente IA · Explicación basada en Python",
            )
            self._vista.mostrar_validacion_ruta(datos_validacion)
        except Exception as error:
            self._vista.agregar_mensaje_agente(
                texto="Ocurrió un error al procesar la consulta: " + str(error),
                encabezado="Agente IA · Explicación basada en Python",
            )
        finally:
            self._ocupado = False
            self._vista.establecer_estado_carga(False)
            self._page.update()

    # Propósito: iniciar el análisis de código y contraste con pruebas unitarias
    # en un hilo secundario.
    # Parámetros: ninguno.
    # Resultado esperado: None.
    def manejar_analizar_codigo(self):
        archivo = self._vista.obtener_archivo_codigo_seleccionado()
        instruccion = self._vista.obtener_texto_consulta()
        self._iniciar_analisis_codigo(archivo, instruccion)

    # Propósito: iniciar el análisis del archivo seleccionado y contrastarlo con unittest.
    # Parámetros:
    #   archivo: ruta lógica del archivo que se analizará.
    #   instruccion: pregunta o enfoque opcional escrito por el usuario.
    # Resultado esperado: None; inicia el análisis en un hilo secundario.
    def _iniciar_analisis_codigo(self, archivo, instruccion):
        if self._ocupado:
            return

        if instruccion.strip() == "":
            mensaje_usuario = (
                "Analizar código (" + archivo + ") y contrastar con pruebas unitarias"
            )
        else:
            mensaje_usuario = instruccion
        self._vista.agregar_mensaje_usuario(
            mensaje_usuario
        )
        self._vista.limpiar_campo_consulta()
        self._ocupado = True
        self._vista.establecer_estado_carga(
            True,
            "Ejecutando unittest y analizando " + archivo + " con Ollama...",
        )
        self._page.update()

        self._page.run_thread(
            self._procesar_analisis_codigo_hilo,
            archivo,
            instruccion,
        )

    # Propósito: ejecutar analizar_codigo() + ejecutar_pruebas_unitarias() en un
    # hilo secundario y actualizar chat y panel de contraste.
    # Parámetros:
    #   archivo: archivo seleccionado ("src/models/dijkstra.py", "src/models/grafo.py", "src/services/agente.py").
    #   instruccion: solicitud concreta opcional del usuario para el análisis.
    # Resultado esperado: None.
    def _procesar_analisis_codigo_hilo(self, archivo, instruccion=""):
        try:
            resultado = self._agente_model.analizar_codigo(
                archivo_objetivo=archivo,
                instruccion=instruccion,
            )
            pruebas = resultado["pruebas"]
            encabezado_pruebas = (
                "Resultado real unittest: "
                + str(pruebas["aprobadas"]) + "/" + str(pruebas["ejecutadas"])
                + " pruebas aprobadas (" + str(pruebas["duracion_ms"]) + " ms).\n\n"
            )
            self._vista.agregar_mensaje_agente(
                texto=encabezado_pruebas + resultado["analisis"],
                encabezado="Agente IA · Explicación basada en Python",
            )
            self._vista.mostrar_contraste_pruebas(archivo, pruebas)
        except Exception as error:
            self._vista.agregar_mensaje_agente(
                texto="No se pudo completar el análisis de código: " + str(error),
                encabezado="Agente IA · Explicación basada en Python",
            )
        finally:
            self._ocupado = False
            self._vista.establecer_estado_carga(False)
            self._page.update()

    # Propósito: mostrar una alerta SnackBar al usuario.
    # Parámetros:
    #   mensaje: texto de la alerta.
    #   es_error: True para estilo rojo de error, False para estilo verde de éxito.
    # Resultado esperado: None.
    def _mostrar_alerta(self, mensaje, es_error=False):
        mostrar_alerta(self._page, mensaje, es_error)
