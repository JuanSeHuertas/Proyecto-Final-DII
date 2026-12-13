# Integrante 1: Juan Sebastián Huertas Montoya – 2459505
# Integrante 2: Juan Esteban Herrera Jaramillo – 2569084
# Integrante 3: Juan José Cardona Rodríguez – 2569066
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5
#
# Archivo: src/ui/models/app_state_model.py
# Propósito: mantener el estado global compartido de la aplicación (grafo
# activo en memoria, aristas modificadas, modelo de Ollama y conexión) y
# notificar a los listeners registrados cuando ocurra un cambio.

from src.configuracion import MODELO_OLLAMA
from src.models.grafo import ARISTAS_ORIGINALES, cambiar_peso, construir_grafo, grafo_original


class AppStateModel:
    """Modelo central de estado compartido entre todas las vistas MVC."""

    # Propósito: inicializar el estado global con el grafo original en memoria,
    # el diccionario de pesos originales, el modelo de Ollama y la lista de listeners.
    # Parámetros: ninguno.
    # Resultado esperado: instancia de AppStateModel lista para ser observada.
    def __init__(self):
        self._grafo = grafo_original()
        self._pesos_originales = {}
        self._orden_aristas = []
        for u, v, peso in ARISTAS_ORIGINALES:
            clave = (u, v)
            self._pesos_originales[clave] = peso
            self._orden_aristas.append(clave)
        self._aristas_modificadas = {}
        self._es_csv_externo = False
        self._ruta_csv_actual = None
        self._modelo_ollama = MODELO_OLLAMA
        self._ollama_conectado = False
        self._modelos_disponibles = [MODELO_OLLAMA]
        self._mensaje_ollama = "Sin verificar"
        self._listeners = []

    # Propósito: normalizar una pareja de vértices al orden exacto en que aparece
    # en las aristas originales del grafo no dirigido.
    # Parámetros:
    #   u: primer vértice de la arista.
    #   v: segundo vértice de la arista.
    # Resultado esperado: tupla (a, b) canónica para consultar o registrar cambios.
    def _normalizar_clave_arista(self, u, v):
        if (u, v) in self._pesos_originales:
            return (u, v)
        if (v, u) in self._pesos_originales:
            return (v, u)
        if u <= v:
            return (u, v)
        return (v, u)

    # Propósito: registrar una función o método que será invocado cada vez que
    # cambie el grafo, el modelo o el estado de Ollama.
    # Parámetros:
    #   listener: función o método que acepta un parámetro de texto (tipo de evento).
    # Resultado esperado: None (agrega el listener si no estaba registrado).
    def registrar_listener(self, listener):
        if listener not in self._listeners:
            self._listeners.append(listener)

    # Propósito: eliminar un listener previamente registrado.
    # Parámetros:
    #   listener: función o método a retirar de las notificaciones.
    # Resultado esperado: None.
    def eliminar_listener(self, listener):
        if listener in self._listeners:
            self._listeners.remove(listener)

    # Propósito: notificar a todos los listeners registrados sobre un cambio.
    # Parámetros:
    #   evento: texto identificador del cambio ("grafo", "modelo" u "ollama").
    # Resultado esperado: None (invoca cada listener en orden de registro).
    def _notificar_listeners(self, evento):
        copia_listeners = list(self._listeners)
        for listener in copia_listeners:
            listener(evento)

    # Propósito: devolver la lista de adyacencia del grafo activo en memoria.
    # Parámetros: ninguno.
    # Resultado esperado: diccionario {vértice: [(vecino, peso), ...]}.
    def obtener_grafo(self):
        return self._grafo

    # Propósito: devolver la lista de vértices del grafo activo en orden legible.
    # Parámetros: ninguno.
    # Resultado esperado: lista de etiquetas de vértices presentes en el grafo.
    def obtener_vertices(self):
        return list(self._grafo.keys())

    # Propósito: cargar un nuevo grafo desde una lista validada de aristas
    # obtenidas de un archivo CSV externo y notificar a los listeners.
    # Parámetros:
    #   aristas: lista de tuplas (u, v, peso) con pesos no negativos.
    #   ruta_archivo: ruta del archivo CSV cargado.
    # Resultado esperado: None (actualiza el grafo activo y notifica "grafo").
    def cargar_grafo_externo(self, aristas, ruta_archivo):
        if len(aristas) == 0:
            raise ValueError("El archivo CSV no contiene aristas válidas.")
        self._grafo = construir_grafo(aristas)
        self._pesos_originales = {}
        self._orden_aristas = []
        for u, v, peso in aristas:
            clave = (u, v)
            self._pesos_originales[clave] = peso
            self._orden_aristas.append(clave)
        self._aristas_modificadas = {}
        self._es_csv_externo = True
        self._ruta_csv_actual = ruta_archivo
        self._notificar_listeners("grafo")

    # Propósito: obtener todas las aristas del grafo activo con sus pesos actuales
    # manteniendo el orden definido al cargar el grafo.
    # Parámetros: ninguno.
    # Resultado esperado: lista de tuplas (u, v, peso_actual).
    def obtener_aristas_actuales(self):
        aristas = []
        for u, v in self._orden_aristas:
            peso_actual = self._pesos_originales[(u, v)]
            if u in self._grafo:
                for vecino, peso in self._grafo[u]:
                    if vecino == v:
                        peso_actual = peso
                        break
            aristas.append((u, v, peso_actual))
        return aristas

    # Propósito: modificar el peso de una arista en el grafo activo y registrar
    # si difiere respecto al peso original.
    # Parámetros:
    #   u: vértice extremo 1.
    #   v: vértice extremo 2.
    #   nuevo_peso: nuevo peso entero o flotante no negativo.
    # Resultado esperado: True si la arista existe y se actualizó; False si no existe.
    def modificar_peso(self, u, v, nuevo_peso):
        if nuevo_peso < 0:
            raise ValueError("El peso de una arista no puede ser negativo para Dijkstra.")
        actualizada = cambiar_peso(self._grafo, u, v, nuevo_peso)
        if not actualizada:
            return False
        clave = self._normalizar_clave_arista(u, v)
        peso_base = self._pesos_originales.get(clave)
        if peso_base is not None and nuevo_peso == peso_base:
            if clave in self._aristas_modificadas:
                del self._aristas_modificadas[clave]
        else:
            self._aristas_modificadas[clave] = {
                "u": clave[0],
                "v": clave[1],
                "peso_original": peso_base,
                "peso_actual": nuevo_peso,
            }
        self._notificar_listeners("grafo")
        return True

    # Propósito: restaurar todos los pesos del grafo activo a sus valores originales.
    # Parámetros: ninguno.
    # Resultado esperado: None (reinicia el grafo, limpia cambios y notifica vistas).
    def restaurar_grafo_original(self):
        self._grafo = grafo_original()
        self._pesos_originales = {}
        self._orden_aristas = []
        for u, v, peso in ARISTAS_ORIGINALES:
            clave = (u, v)
            self._pesos_originales[clave] = peso
            self._orden_aristas.append(clave)
        self._aristas_modificadas = {}
        self._es_csv_externo = False
        self._ruta_csv_actual = None
        self._notificar_listeners("grafo")

    # Propósito: devolver una copia del diccionario de aristas modificadas.
    # Parámetros: ninguno.
    # Resultado esperado: diccionario {(u, v): {"u", "v", "peso_original", "peso_actual"}}.
    def obtener_aristas_modificadas(self):
        copia = {}
        for clave in self._aristas_modificadas:
            copia[clave] = dict(self._aristas_modificadas[clave])
        return copia

    # Propósito: indicar si el grafo activo tiene aristas modificadas o proviene
    # de un archivo CSV externo distinto al grafo original del proyecto.
    # Parámetros: ninguno.
    # Resultado esperado: True si existen cambios respecto al original, False si no.
    def esta_grafo_modificado(self):
        return len(self._aristas_modificadas) > 0 or self._es_csv_externo

    # Propósito: obtener el texto de estado del grafo para la pastilla del AppBar.
    # Parámetros: ninguno.
    # Resultado esperado: "Grafo modificado" o "Grafo: Original".
    def obtener_etiqueta_estado_grafo(self):
        if self.esta_grafo_modificado():
            return "Grafo modificado"
        return "Grafo: Original"

    # Propósito: devolver el tag del modelo de Ollama actualmente seleccionado.
    # Parámetros: ninguno.
    # Resultado esperado: cadena con el nombre del modelo (ej. "qwen2.5:0.5b-instruct").
    def obtener_modelo_ollama(self):
        return self._modelo_ollama

    # Propósito: cambiar el modelo de Ollama seleccionado y notificar a los listeners.
    # Parámetros:
    #   nombre_modelo: tag exacto del modelo de Ollama.
    # Resultado esperado: None.
    def establecer_modelo_ollama(self, nombre_modelo):
        if nombre_modelo is None or nombre_modelo.strip() == "":
            return
        self._modelo_ollama = nombre_modelo.strip()
        self._notificar_listeners("modelo")

    # Propósito: consultar si la última verificación confirmó que Ollama responde.
    # Parámetros: ninguno.
    # Resultado esperado: True si Ollama está conectado, False en caso contrario.
    def esta_ollama_conectado(self):
        return self._ollama_conectado

    # Propósito: devolver la lista de modelos de Ollama disponibles en caché.
    # Parámetros: ninguno.
    # Resultado esperado: lista de cadenas con los tags de modelos.
    def obtener_modelos_disponibles(self):
        return list(self._modelos_disponibles)

    # Propósito: devolver el mensaje descriptivo más reciente del estado de Ollama.
    # Parámetros: ninguno.
    # Resultado esperado: cadena de estado.
    def obtener_mensaje_ollama(self):
        return self._mensaje_ollama

    # Propósito: actualizar en bloque el estado de conexión de Ollama, la lista
    # de modelos instalados y opcionalmente el modelo activo, notificando listeners.
    # Parámetros:
    #   conectado: booleano que indica si Ollama respondió correctamente.
    #   modelos_disponibles: lista de tags detectados (opcional).
    #   modelo_activo: tag a seleccionar como activo (opcional).
    #   mensaje: texto descriptivo del estado actual.
    # Resultado esperado: None.
    def actualizar_estado_ollama(
        self,
        conectado,
        modelos_disponibles=None,
        modelo_activo=None,
        mensaje="",
    ):
        self._ollama_conectado = bool(conectado)
        if modelos_disponibles is not None and len(modelos_disponibles) > 0:
            self._modelos_disponibles = list(modelos_disponibles)
        if modelo_activo is not None and modelo_activo.strip() != "":
            self._modelo_ollama = modelo_activo.strip()
        self._mensaje_ollama = mensaje
        self._notificar_listeners("ollama")
