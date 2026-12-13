# Integrante 1: Juan Sebastián Huertas Montoya – 2459505
# Integrante 2: Juan Esteban Herrera Jaramillo – 2569084
# Integrante 3: Juan José Cardona Rodríguez – 2569066
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5
#
# Archivo: src/ui/models/agente_model.py
# Propósito: envolver el agente local de IA (Ollama), consultar modelos
# instalados, medir el consumo de memoria RAM del proceso Python frente al
# modelo de Ollama y ejecutar las pruebas unitarias para contrastarlas con el
# análisis de código del agente.

import contextlib
import io
import os
import re
import subprocess
import sys
import time
import tracemalloc

import requests

from src.configuracion import MODELO_OLLAMA, URL_BASE_OLLAMA
from src.services import agente
from src.rutas import RAIZ

try:
    import resource
except ImportError:
    resource = None


MODELO_FALLBACK = MODELO_OLLAMA


class AgenteModel:
    """Modelo MVC que encapsula la comunicación con Ollama y utilidades del agente."""

    # Propósito: inicializar el modelo del agente enlazado al estado global.
    # Parámetros:
    #   app_state: instancia compartida de AppStateModel.
    # Resultado esperado: instancia de AgenteModel lista para operar.
    def __init__(self, app_state):
        self._app_state = app_state
        if not tracemalloc.is_tracing():
            tracemalloc.start()

    # Propósito: obtener el modelo seleccionado actualmente en AppStateModel.
    # Parámetros: ninguno.
    # Resultado esperado: cadena con el tag del modelo sincronizado.
    def sincronizar_modelo_activo(self):
        return self._app_state.obtener_modelo_ollama()

    # Propósito: consultar http://localhost:11434/api/tags para obtener la lista
    # real de modelos instalados en Ollama y actualizar el estado global.
    # Parámetros:
    #   timeout: tiempo máximo de espera en segundos para la petición HTTP.
    # Resultado esperado: lista de tags instalados o ["qwen2.5:0.5b-instruct"] si falla.
    def consultar_modelos_ollama(self, timeout=3):
        url_tags = URL_BASE_OLLAMA + "/api/tags"
        try:
            respuesta = requests.get(url_tags, timeout=timeout)
            respuesta.raise_for_status()
            datos = respuesta.json()
            lista_cruda = datos.get("models", [])
            modelos = []
            for entrada in lista_cruda:
                nombre = entrada.get("name", "")
                if nombre != "":
                    modelos.append(nombre)

            if len(modelos) == 0:
                modelos = [MODELO_FALLBACK]
                self._app_state.actualizar_estado_ollama(
                    conectado=True,
                    modelos_disponibles=modelos,
                    mensaje="Ollama activo sin modelos descargados",
                )
                return modelos

            modelo_actual = self._app_state.obtener_modelo_ollama()
            modelo_elegido = modelo_actual
            if modelo_actual not in modelos:
                modelo_elegido = modelos[0]

            self._app_state.actualizar_estado_ollama(
                conectado=True,
                modelos_disponibles=modelos,
                modelo_activo=modelo_elegido,
                mensaje="Conectado a Ollama",
            )
            return modelos
        except (requests.exceptions.RequestException, ValueError, KeyError):
            fallback = [MODELO_FALLBACK]
            self._app_state.actualizar_estado_ollama(
                conectado=False,
                modelos_disponibles=fallback,
                mensaje="Ollama desconectado",
            )
            return fallback

    # Propósito: leer la memoria RSS del proceso Python actual de forma
    # compatible con Linux, macOS y Windows.
    # Parámetros: ninguno.
    # Resultado esperado: tupla (memoria_mb, descripcion_fuente).
    def _obtener_rss_python_mb(self):
        # En Linux, /proc/self/status reporta VmRSS exacto en KiB.
        ruta_proc = "/proc/self/status"
        if os.path.exists(ruta_proc):
            try:
                with open(ruta_proc, "r", encoding="utf-8") as archivo:
                    for linea in archivo:
                        if linea.startswith("VmRSS:"):
                            partes = linea.split()
                            if len(partes) >= 2:
                                kib = float(partes[1])
                                return (round(kib / 1024.0, 2), "VmRSS (/proc/self/status)")
            except OSError:
                pass

        # Respaldo Unix usando el módulo estándar resource.
        if resource is not None:
            uso = resource.getrusage(resource.RUSAGE_SELF)
            rss = float(uso.ru_maxrss)
            if sys.platform == "darwin":
                return (round(rss / (1024.0 * 1024.0), 2), "ru_maxrss (macOS)")
            return (round(rss / 1024.0, 2), "ru_maxrss (resource)")

        # Respaldo multiplataforma (incluye Windows) usando tracemalloc.
        actual, pico = tracemalloc.get_traced_memory()
        return (round(pico / (1024.0 * 1024.0), 2), "tracemalloc (pico Python)")

    # Propósito: consultar la memoria usada por el modelo de Ollama desde /api/ps
    # (modelo cargado en RAM/VRAM) o, como referencia, su tamaño desde /api/tags.
    # Parámetros:
    #   modelo_objetivo: tag del modelo activo en la aplicación.
    #   timeout: tiempo máximo de espera HTTP en segundos.
    # Resultado esperado: diccionario con ollama_activo, modelo_en_memoria,
    # ollama_ram_mb, ollama_vram_mb y fuente_ollama.
    def _consultar_memoria_ollama(self, modelo_objetivo, timeout=3):
        info = {
            "ollama_activo": False,
            "modelo_en_memoria": False,
            "ollama_ram_mb": None,
            "ollama_vram_mb": None,
            "fuente_ollama": "Ollama desconectado",
        }

        # 1. Consultar /api/ps para modelos cargados actualmente en memoria.
        try:
            resp_ps = requests.get(URL_BASE_OLLAMA + "/api/ps", timeout=timeout)
            resp_ps.raise_for_status()
            info["ollama_activo"] = True
            modelos_activos = resp_ps.json().get("models", [])
            for item in modelos_activos:
                nombre = item.get("name", "")
                if nombre == modelo_objetivo or len(modelos_activos) == 1:
                    tamano_bytes = float(item.get("size", 0))
                    vram_bytes = float(item.get("size_vram", 0))
                    info["modelo_en_memoria"] = True
                    info["ollama_ram_mb"] = round(tamano_bytes / (1024.0 * 1024.0), 2)
                    info["ollama_vram_mb"] = round(vram_bytes / (1024.0 * 1024.0), 2)
                    info["fuente_ollama"] = "/api/ps (modelo cargado en memoria)"
                    return info
        except (requests.exceptions.RequestException, ValueError, KeyError):
            pass

        # 2. Si no está cargado en /api/ps, consultar el tamaño registrado en /api/tags.
        try:
            resp_tags = requests.get(URL_BASE_OLLAMA + "/api/tags", timeout=timeout)
            resp_tags.raise_for_status()
            info["ollama_activo"] = True
            modelos_tags = resp_tags.json().get("models", [])
            for item in modelos_tags:
                if item.get("name", "") == modelo_objetivo:
                    tamano_bytes = float(item.get("size", 0))
                    info["ollama_ram_mb"] = round(tamano_bytes / (1024.0 * 1024.0), 2)
                    info["fuente_ollama"] = "/api/tags (tamaño del modelo en disco)"
                    return info
            info["fuente_ollama"] = "Ollama activo (modelo sin tamaño reportado)"
        except (requests.exceptions.RequestException, ValueError, KeyError):
            info["ollama_activo"] = False
            info["fuente_ollama"] = "Ollama desconectado"

        return info

    # Propósito: recopilar la memoria RAM consumida por el proceso Python actual
    # y por el modelo de Ollama para alimentar la tabla comparativa del proyecto.
    # Parámetros: ninguno.
    # Resultado esperado: diccionario con métricas en MB de Python y de Ollama.
    def obtener_memoria_sistema(self):
        python_ram_mb, fuente_python = self._obtener_rss_python_mb()
        actual_bytes, pico_bytes = tracemalloc.get_traced_memory()
        python_heap_mb = round(actual_bytes / (1024.0 * 1024.0), 2)
        python_pico_heap_mb = round(pico_bytes / (1024.0 * 1024.0), 2)

        modelo_activo = self._app_state.obtener_modelo_ollama()
        datos_ollama = self._consultar_memoria_ollama(modelo_activo)

        return {
            "python_ram_mb": python_ram_mb,
            "python_heap_mb": python_heap_mb,
            "python_pico_heap_mb": python_pico_heap_mb,
            "fuente_python": fuente_python,
            "modelo_activo": modelo_activo,
            "ollama_activo": datos_ollama["ollama_activo"],
            "modelo_en_memoria": datos_ollama["modelo_en_memoria"],
            "ollama_ram_mb": datos_ollama["ollama_ram_mb"],
            "ollama_vram_mb": datos_ollama["ollama_vram_mb"],
            "fuente_ollama": datos_ollama["fuente_ollama"],
        }

    # Propósito: ejecutar las pruebas unitarias de la carpeta tests/ mediante
    # unittest y devolver un resumen estructurado, duración y salida completa.
    # Parámetros:
    #   carpeta_tests: ruta de la carpeta con pruebas (por defecto "tests").
    # Resultado esperado: diccionario con ejecutadas, aprobadas, fallidas,
    # errores, exitoso, duracion_ms, resumen y salida completa.
    def ejecutar_pruebas_unitarias(self, carpeta_tests=None):
        inicio = time.perf_counter_ns()
        if carpeta_tests is None:
            carpeta = RAIZ / "tests"
        else:
            carpeta = RAIZ / carpeta_tests
        resultado = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", str(carpeta), "-v"],
            cwd=RAIZ, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        )
        duracion_ms = round((time.perf_counter_ns() - inicio) / 1_000_000, 1)

        coincidencia = re.search(r"^Ran (\d+) tests? in ", resultado.stdout, re.MULTILINE)
        if coincidencia:
            ejecutadas = int(coincidencia.group(1))
        else:
            ejecutadas = 0
        desglose = dict(re.findall(r"(failures|errors|skipped)=(\d+)", resultado.stdout))
        fallidas = int(desglose.get("failures", 0))
        errores = int(desglose.get("errors", 0))
        omitidas = int(desglose.get("skipped", 0))
        if resultado.returncode != 0 and not (fallidas or errores):
            errores = 1
        aprobadas = max(0, ejecutadas - fallidas - errores - omitidas)
        exitoso = resultado.returncode == 0

        if exitoso:
            estado_texto = "OK"
        else:
            estado_texto = "FALLÓ"

        resumen = (
            "Pruebas ejecutadas: " + str(ejecutadas)
            + " | Aprobadas: " + str(aprobadas)
            + " | Fallidas: " + str(fallidas)
            + " | Errores: " + str(errores)
            + " | Estado: " + estado_texto
        )

        return {
            "ejecutadas": ejecutadas,
            "aprobadas": aprobadas,
            "fallidas": fallidas,
            "errores": errores,
            "omitidas": omitidas,
            "exitoso": exitoso,
            "duracion_ms": duracion_ms,
            "resumen": resumen,
            "salida": resultado.stdout,
        }

    # Propósito: probar la conexión con Ollama invocando agente.revisar_ollama()
    # y recargar simultáneamente la lista real de modelos desde /api/tags.
    # Parámetros: ninguno.
    # Resultado esperado: diccionario con conectado, modelo_disponible, modelos,
    # modelo_activo y mensaje descriptivo.
    def probar_conexion_ollama(self):
        modelo_actual = self.sincronizar_modelo_activo()
        buffer_salida = io.StringIO()
        with contextlib.redirect_stdout(buffer_salida):
            disponible = agente.revisar_ollama(modelo=modelo_actual)
        mensaje_consola = buffer_salida.getvalue().strip()

        modelos = self.consultar_modelos_ollama()
        conectado = self._app_state.esta_ollama_conectado()
        modelo_activo = self._app_state.obtener_modelo_ollama()

        if conectado and disponible:
            mensaje = "Conexión exitosa con Ollama (" + modelo_activo + ")."
        elif conectado:
            mensaje = (
                "Ollama activo en " + URL_BASE_OLLAMA
                + " · Modelo sincronizado: " + modelo_activo
            )
        elif mensaje_consola != "":
            mensaje = mensaje_consola
        else:
            mensaje = "No se pudo conectar con Ollama en " + URL_BASE_OLLAMA + "."

        return {
            "conectado": conectado,
            "modelo_disponible": bool(disponible),
            "modelos": modelos,
            "modelo_activo": modelo_activo,
            "mensaje": mensaje,
        }

    # Propósito: diagnosticar con exactitud si la respuesta del agente coincide
    # con Python y, en caso de inconsistencia, identificar el motivo puntual.
    # Parámetros:
    #   respuesta: texto devuelto por el modelo de Ollama.
    #   resultado: diccionario retornado por dijkstra().
    #   consulta: pregunta original del usuario (opcional, para exigir orden de selección).
    # Resultado esperado: diccionario con valida, coincide_ruta y motivo.
    def diagnosticar_validacion(self, respuesta, resultado, consulta=""):
        grafo = self._app_state.obtener_grafo()
        costo = resultado["costo"]
        if costo is None:
            rutas_inventadas = agente.rutas_con_flechas(respuesta, grafo)
            distancias_inventadas = agente.numeros_en_metros(respuesta)
            if len(rutas_inventadas) > 0 or len(distancias_inventadas) > 0:
                return {
                    "valida": False,
                    "coincide_ruta": False,
                    "motivo": (
                        "Inconsistencia: no existe ruta entre "
                        + resultado["origen"] + " y " + resultado["destino"]
                        + ", pero el agente inventó una ruta o una distancia."
                    ),
                }

            texto_bajo = respuesta.lower()
            frases_sin_ruta = [
                "no existe",
                "no hay ruta",
                "no hay camino",
                "inalcanzable",
                "sin ruta",
                "sin camino",
                "no es posible llegar",
                "no se puede llegar",
                "no están conectados",
                "no estan conectados",
            ]
            indico_sin_ruta = False
            for frase in frases_sin_ruta:
                if frase in texto_bajo:
                    indico_sin_ruta = True
                    break

            if indico_sin_ruta:
                return {
                    "valida": True,
                    "coincide_ruta": True,
                    "motivo": "El agente informó correctamente que no existe ruta entre el origen y el destino.",
                }
            return {
                "valida": False,
                "coincide_ruta": False,
                "motivo": "El destino es inalcanzable, pero el agente no indicó claramente que no existe ruta.",
            }

        verificar_seleccion = agente.pide_nodos_seleccionados(consulta)
        es_valida = agente.respuesta_correcta(
            respuesta,
            grafo,
            resultado,
            verificar_seleccion=verificar_seleccion,
        )
        rutas = agente.rutas_con_flechas(respuesta, grafo)
        coincide_ruta = False
        if len(rutas) > 0:
            todas_validas = True
            for ruta in rutas:
                if ruta[0] != resultado["origen"] or ruta[-1] != resultado["destino"]:
                    todas_validas = False
                    break
                if agente.costo_de_ruta(grafo, ruta) != costo:
                    todas_validas = False
                    break
            coincide_ruta = todas_validas

        if es_valida:
            return {
                "valida": True,
                "coincide_ruta": True,
                "motivo": "La ruta y el costo reportados coinciden exactamente con Python.",
            }

        if not agente.costo_explicito_correcto(respuesta, costo, grafo):
            return {
                "valida": False,
                "coincide_ruta": coincide_ruta,
                "motivo": (
                    "Costo ausente, ambiguo o contradictorio: se esperaba un costo explícito de "
                    + str(costo) + " m."
                ),
            }

        if len(rutas) == 0:
            return {
                "valida": False,
                "coincide_ruta": False,
                "motivo": "Ruta faltante: el agente no escribió ninguna ruta con flechas (A -> B).",
            }

        for ruta in rutas:
            if ruta[0] != resultado["origen"] or ruta[-1] != resultado["destino"]:
                return {
                    "valida": False,
                    "coincide_ruta": False,
                    "motivo": (
                        "Ruta inválida: escribió " + " -> ".join(ruta)
                        + " pero debe iniciar en " + resultado["origen"]
                        + " y terminar en " + resultado["destino"] + "."
                    ),
                }
            costo_escrito = agente.costo_de_ruta(grafo, ruta)
            if costo_escrito is None:
                return {
                    "valida": False,
                    "coincide_ruta": False,
                    "motivo": (
                        "Ruta inexistente en el grafo: " + " -> ".join(ruta)
                        + " contiene aristas que no existen."
                    ),
                }
            if costo_escrito != costo:
                return {
                    "valida": False,
                    "coincide_ruta": False,
                    "motivo": (
                        "Ruta subóptima o contradictoria: " + " -> ".join(ruta)
                        + " cuesta " + str(costo_escrito) + " m (Python calculó "
                        + str(costo) + " m)."
                    ),
                }

        if verificar_seleccion:
            if not agente.menciona_orden_seleccion(respuesta, resultado["orden_seleccion"]):
                return {
                    "valida": False,
                    "coincide_ruta": coincide_ruta,
                    "motivo": (
                        "Lista de selección ausente, ambigua o fuera de orden: Python fijó "
                        + ", ".join(resultado["orden_seleccion"]) + "."
                    ),
                }

        return {
            "valida": False,
            "coincide_ruta": coincide_ruta,
            "motivo": "La respuesta contiene una negación o no superó las reglas de validación; revísala manualmente.",
        }

    # Propósito: detectar si una consulta en lenguaje natural solicita modificar
    # el peso de una arista (siguiendo exactamente las reglas de src/agente.py).
    # Parámetros:
    #   consulta: texto ingresado por el usuario.
    # Resultado esperado: diccionario con es_cambio, u, v y nuevo_peso.
    def detectar_cambio_peso(self, consulta):
        cambios = self.detectar_cambios_peso(consulta)
        if cambios:
            return {
                "es_cambio": True,
                "u": cambios[0]["u"],
                "v": cambios[0]["v"],
                "nuevo_peso": cambios[0]["nuevo_peso"],
            }

        minuscula = consulta.lower()
        vertices = agente.buscar_vertices(consulta, self._app_state.obtener_vertices())
        palabras_cambio = [
            "cambia", "cambio", "cambiar", "aumenta", "aumento", "disminuye",
            "sucede", "pon", "subir", "bajar", "modifica", "modificar",
        ]
        es_cambio = False
        for palabra in palabras_cambio:
            if palabra in minuscula:
                es_cambio = True
                break
        if "peso" in minuscula and es_cambio and len(vertices) >= 2:
            return {
                "es_cambio": True,
                "u": vertices[0],
                "v": vertices[1],
                "nuevo_peso": agente.buscar_numero(consulta, ultimo=True),
            }
        return {
            "es_cambio": False,
            "u": None,
            "v": None,
            "nuevo_peso": None,
        }

    # Propósito: encontrar todos los cambios de peso explícitos en una consulta.
    # Parámetros:
    #   consulta: pregunta que puede mencionar una o varias aristas y sus nuevos pesos.
    # Resultado esperado: lista de diccionarios con u, v y nuevo_peso; el peso puede ser None.
    def detectar_cambios_peso(self, consulta):
        minuscula = consulta.lower()
        palabras_cambio = [
            "peso", "cambia", "cambio", "cambiar", "aumenta", "aumento",
            "disminuye", "sucede", "pon", "subir", "bajar", "modifica", "modificar",
        ]
        solicita_cambio = False
        for palabra in palabras_cambio:
            if palabra in minuscula:
                solicita_cambio = True
                break
        if not solicita_cambio:
            return []

        grafo = self._app_state.obtener_grafo()
        vertices = sorted(grafo.keys(), key=len, reverse=True)
        if not vertices:
            return []

        alternativas = "|".join(re.escape(str(vertice)) for vertice in vertices)
        patron = re.compile(
            r"(?<!\w)(" + alternativas + r")\s*[-–—]\s*(" + alternativas
            + r")(?!\w)(?:\s*(?:=|\ba\b|\bpor\b|\ben\b)\s*([+-]?\d+))?",
            re.IGNORECASE,
        )
        vertices_canonicos = {}
        for vertice in vertices:
            vertices_canonicos[str(vertice).casefold()] = vertice

        cambios = []
        aristas_vistas = set()
        for coincidencia in patron.finditer(consulta):
            u = vertices_canonicos[coincidencia.group(1).casefold()]
            v = vertices_canonicos[coincidencia.group(2).casefold()]
            if u not in grafo or v not in grafo:
                continue
            existe_arista = False
            for vecino, peso in grafo[u]:
                if vecino == v:
                    existe_arista = True
                    break
            if not existe_arista:
                continue

            clave = frozenset((u, v))
            if clave in aristas_vistas:
                continue
            aristas_vistas.add(clave)
            peso_texto = coincidencia.group(3)
            if peso_texto is None:
                nuevo_peso = None
            else:
                nuevo_peso = int(peso_texto)
            cambios.append({
                "u": u,
                "v": v,
                "nuevo_peso": nuevo_peso,
            })
        return cambios

    # Propósito: resolver la ruta física real de un archivo del backend dado su
    # nombre lógico mostrado al usuario (src/dijkstra.py, src/grafo.py, src/agente.py).
    # Parámetros:
    #   archivo_objetivo: nombre lógico seleccionado en el dropdown.
    # Resultado esperado: ruta real existente en disco.
    def _resolver_ruta_archivo_fuente(self, archivo_objetivo):
        mapa_rutas = {
            "src/dijkstra.py": ["src/dijkstra.py", "src/models/dijkstra.py"],
            "src/grafo.py": ["src/grafo.py", "src/models/grafo.py"],
            "src/agente.py": ["src/services/agente.py"],
            "src/controllers/agente.py": ["src/services/agente.py"],
        }
        candidatos = mapa_rutas.get(archivo_objetivo, [archivo_objetivo])
        for ruta in candidatos:
            ruta_real = RAIZ / ruta
            if ruta_real.exists():
                return str(ruta_real)
        raise FileNotFoundError("No se encontró el archivo fuente: " + archivo_objetivo)

    # Propósito: ejecutar el análisis de código sobre el archivo seleccionado con
    # Ollama y contrastarlo automáticamente con las pruebas unitarias reales.
    # Parámetros:
    #   archivo_objetivo: archivo a analizar ("src/dijkstra.py", "src/grafo.py" o "src/agente.py").
    #   instruccion: solicitud concreta opcional para orientar el análisis.
    # Resultado esperado: diccionario con archivo, analisis, pruebas, modelo y tiempo_total_ms.
    def analizar_codigo(self, archivo_objetivo="src/dijkstra.py", instruccion=""):
        inicio_total = time.perf_counter_ns()
        modelo_usado = self.sincronizar_modelo_activo()
        pruebas = self.ejecutar_pruebas_unitarias()

        ruta_real = self._resolver_ruta_archivo_fuente(archivo_objetivo)
        with open(ruta_real, "r", encoding="utf-8") as archivo:
            codigo = archivo.read()

        fragmento = codigo
        if archivo_objetivo in ("src/dijkstra.py", "src/models/dijkstra.py"):
            inicio = codigo.find("def dijkstra(")
            if "compara" in instruccion.lower():
                fin = codigo.find("def imprimir_resultado(")
                if inicio != -1 and fin != -1:
                    fragmento = codigo[inicio:fin]
            else:
                fin = codigo.find("def dijkstra_heap(")
                if inicio != -1 and fin != -1:
                    fragmento = codigo[inicio:fin]
        elif len(codigo) > 3600:
            fragmento = codigo[:3600] + "\n# ... (fragmento resumido para el contexto local)"

        prompt = (
            "Eres un revisor de código Python. Analiza el archivo " + archivo_objetivo
            + " de un proyecto universitario de Matemáticas Discretas II.\n\n"
            + fragmento + "\n\n"
            "Resultado real de las pruebas automáticas (unittest): " + pruebas["resumen"] + "\n\n"
            "En español y en máximo 8 oraciones, comenta: 1) la estructura del código, "
            "2) la lógica principal, 3) en qué condiciones funciona correctamente y "
            "4) posibles errores o mejoras. Contrasta tus observaciones con el resultado "
            "real de las pruebas."
        )
        if instruccion.strip() != "":
            prompt = prompt + "\n\nSolicitud específica del usuario: " + instruccion
        analisis = agente.preguntar_al_modelo(
            prompt,
            limite_tokens=500,
            evitar_repeticion=True,
            modelo=modelo_usado,
        )
        tiempo_total_ms = round((time.perf_counter_ns() - inicio_total) / 1_000_000, 1)
        agente.guardar_evidencia(
            "analiza el código (" + archivo_objetivo + ")",
            "Pruebas: " + pruebas["resumen"] + "\nAgente: " + analisis,
            modelo=modelo_usado,
        )

        return {
            "archivo": archivo_objetivo,
            "analisis": analisis,
            "pruebas": pruebas,
            "modelo": modelo_usado,
            "tiempo_total_ms": tiempo_total_ms,
        }

    # Propósito: identificar los vértices mencionados en una consulta en lenguaje natural.
    # Parámetros:
    #   consulta: pregunta del usuario.
    # Resultado esperado: lista de etiquetas de vértices encontradas en orden.
    def identificar_vertices(self, consulta):
        return agente.buscar_vertices(consulta, self._app_state.obtener_vertices())

    # Propósito: extraer el primer número entero presente en una consulta.
    # Parámetros:
    #   consulta: pregunta del usuario.
    # Resultado esperado: entero encontrado o None si no existe.
    def identificar_numero(self, consulta):
        return agente.buscar_numero(consulta)

    # Propósito: ejecutar Dijkstra sobre el grafo activo, pedir al agente local
    # que explique el resultado y validar que no haya alterado ruta ni costo.
    # Parámetros:
    #   origen: vértice de inicio.
    #   destino: vértice de llegada.
    #   consulta: pregunta original del usuario.
    #   guardar_en_evidencia: si es True registra la interacción en evidencia_agente.txt.
    # Resultado esperado: diccionario devuelto por agente.explicar_ruta().
    def consultar_ruta(self, origen, destino, consulta, guardar_en_evidencia=True):
        modelo_usado = self.sincronizar_modelo_activo()
        grafo = self._app_state.obtener_grafo()
        salida = agente.explicar_ruta(grafo, origen, destino, consulta, modelo=modelo_usado)
        if guardar_en_evidencia:
            resultado = salida["resultado"]
            if resultado["costo"] is None:
                resumen_py = (
                    "Python: no existe ruta de "
                    + resultado["origen"] + " a " + resultado["destino"]
                )
            else:
                resumen_py = (
                    "Python calculó -> ruta: " + " -> ".join(resultado["ruta"])
                    + " | costo: " + str(resultado["costo"]) + " m"
                )
            if salida["correcta"]:
                etiqueta = "CORRECTO"
            else:
                etiqueta = "INCORRECTO"
            texto_registro = (
                resumen_py
                + "\nAgente: " + salida["respuesta"]
                + "\nValidación: " + etiqueta
            )
            agente.guardar_evidencia(consulta, texto_registro, modelo=modelo_usado)
        return salida

    # Propósito: responder una pregunta conceptual usando las notas teóricas del agente.
    # Parámetros:
    #   consulta: pregunta de teoría (Kruskal, Prim, Fleury, flujo máximo, Dijkstra).
    #   guardar_en_evidencia: si es True guarda el registro en evidencia_agente.txt.
    # Resultado esperado: cadena con la respuesta del modelo local.
    def consultar_teoria(self, consulta, guardar_en_evidencia=True):
        modelo_usado = self.sincronizar_modelo_activo()
        respuesta = agente.responder_teoria(consulta, modelo=modelo_usado)
        if guardar_en_evidencia:
            agente.guardar_evidencia(consulta, "Agente: " + respuesta, modelo=modelo_usado)
        return respuesta

    # Propósito: leer el archivo acumulado de evidencia del agente si existe.
    # Parámetros: ninguno.
    # Resultado esperado: texto completo del archivo o cadena vacía si no existe.
    def leer_evidencia(self):
        if not os.path.exists(agente.ARCHIVO_EVIDENCIA):
            return ""
        with open(agente.ARCHIVO_EVIDENCIA, "r", encoding="utf-8") as archivo:
            return archivo.read()
