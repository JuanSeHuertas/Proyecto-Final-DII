# Integrante 1: Juan Sebastián Huertas Montoya – 2459505
# Integrante 2: Juan Esteban Herrera Jaramillo – 2569084
# Integrante 3: Juan José Cardona Rodríguez – 2569066
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5
#
# Archivo: src/ui/models/dijkstra_model.py
# Propósito: envolver la lógica del grafo, el algoritmo de Dijkstra y la
# visualización con Matplotlib (usando el backend no interactivo Agg) para
# entregar resultados y gráficos en base64 o PNG a la interfaz MVC.

import base64
import contextlib
import csv
import io
import math
import os
import time

import matplotlib

matplotlib.use("Agg")

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

from src.models.dijkstra import INFINITO, dijkstra, dijkstra_heap, texto_distancia
from src.models.grafo import SIGNIFICADO
from src.ui.posiciones import POSICIONES


class DijkstraModel:
    """Modelo MVC que coordina el grafo y las ejecuciones de Dijkstra."""

    # Propósito: inicializar el modelo de Dijkstra vinculado al estado global.
    # Parámetros:
    #   app_state: instancia compartida de AppStateModel.
    # Resultado esperado: instancia de DijkstraModel lista para ejecutar consultas.
    def __init__(self, app_state):
        self._app_state = app_state

    # Propósito: devolver la lista ordenada de vértices del grafo activo.
    # Parámetros: ninguno.
    # Resultado esperado: lista de etiquetas de vértices presentes en el grafo.
    def obtener_vertices(self):
        vertices_activos = self._app_state.obtener_vertices()
        ordenados = []
        for vertice_original in SIGNIFICADO:
            if vertice_original in vertices_activos:
                ordenados.append(vertice_original)
        for vertice in vertices_activos:
            if vertice not in ordenados:
                ordenados.append(vertice)
        return ordenados

    # Propósito: leer y validar un archivo CSV de aristas (vertice_1, vertice_2, peso)
    # y cargarlo en AppStateModel como grafo activo.
    # Parámetros:
    #   ruta_archivo: ruta absoluta o relativa al archivo .csv seleccionado.
    # Resultado esperado: diccionario con cantidad de vértices y aristas cargadas.
    def cargar_grafo_desde_csv(self, ruta_archivo):
        if not os.path.exists(ruta_archivo):
            raise FileNotFoundError("El archivo seleccionado no existe.")

        aristas = []
        encabezados_validos = [
            ("vertice_1", "vertice_2", "peso"),
            ("origen", "destino", "peso"),
        ]
        with open(ruta_archivo, "r", newline="", encoding="utf-8") as archivo:
            lector = csv.reader(archivo)
            encabezado = next(lector, None)
            if encabezado is None or len(encabezado) != 3:
                raise ValueError(
                    "El CSV debe tener exactamente 3 columnas con encabezado: "
                    "vertice_1,vertice_2,peso (o origen,destino,peso)."
                )
            columnas = (
                encabezado[0].strip().lower().lstrip("\ufeff"),
                encabezado[1].strip().lower(),
                encabezado[2].strip().lower(),
            )
            if columnas not in encabezados_validos:
                raise ValueError(
                    "Encabezado CSV inválido (" + ",".join(encabezado)
                    + "). Se esperaba: vertice_1,vertice_2,peso."
                )
            numero_fila = 1
            for fila in lector:
                numero_fila = numero_fila + 1
                if len(fila) == 0:
                    continue
                if len(fila) < 3:
                    raise ValueError(
                        "La fila " + str(numero_fila) + " no tiene 3 columnas válidas."
                    )
                u = fila[0].strip()
                v = fila[1].strip()
                peso_texto = fila[2].strip()
                if u == "" or v == "":
                    raise ValueError(
                        "La fila " + str(numero_fila) + " contiene un vértice vacío."
                    )
                try:
                    peso = int(peso_texto)
                except ValueError:
                    raise ValueError(
                        "El peso '" + peso_texto + "' en la fila "
                        + str(numero_fila) + " no es un número entero."
                    )
                if peso < 0:
                    raise ValueError(
                        "Dijkstra no admite pesos negativos (fila "
                        + str(numero_fila) + ": " + u + "-" + v + " = " + str(peso) + ")."
                    )
                aristas.append((u, v, peso))

        if len(aristas) == 0:
            raise ValueError("El archivo CSV no contiene aristas para construir el grafo.")

        self._app_state.cargar_grafo_externo(aristas, ruta_archivo)
        return {
            "vertices": len(self._app_state.obtener_vertices()),
            "aristas": len(aristas),
            "archivo": ruta_archivo,
        }

    # Propósito: devolver el diccionario con la descripción de cada vértice.
    # Parámetros: ninguno.
    # Resultado esperado: copia del diccionario SIGNIFICADO.
    def obtener_significados(self):
        return dict(SIGNIFICADO)

    # Propósito: devolver las aristas del grafo activo junto con su estado de
    # modificación respecto al grafo original.
    # Parámetros: ninguno.
    # Resultado esperado: lista de diccionarios con u, v, peso_actual y modificada.
    def obtener_aristas_con_estado(self):
        aristas_actuales = self._app_state.obtener_aristas_actuales()
        modificadas = self._app_state.obtener_aristas_modificadas()
        resultado = []
        for u, v, peso in aristas_actuales:
            esta_modificada = (u, v) in modificadas or (v, u) in modificadas
            resultado.append({
                "u": u,
                "v": v,
                "peso_actual": peso,
                "modificada": esta_modificada,
            })
        return resultado

    # Propósito: ejecutar el algoritmo de Dijkstra (lineal o con heap) sobre el
    # grafo activo y medir su duración en milisegundos.
    # Parámetros:
    #   origen: vértice de partida.
    #   destino: vértice de llegada.
    #   version: "lineal" para dijkstra() o "heap" para dijkstra_heap().
    # Resultado esperado: diccionario con el resultado de Dijkstra, la versión
    # usada y el tiempo de ejecución en milisegundos.
    def ejecutar_dijkstra(self, origen, destino, version="lineal"):
        grafo = self._app_state.obtener_grafo()
        inicio = time.perf_counter_ns()
        if version == "heap":
            resultado = dijkstra_heap(grafo, origen, destino)
        else:
            resultado = dijkstra(grafo, origen, destino, mostrar_pasos=False)
        fin = time.perf_counter_ns()
        resultado_completo = dict(resultado)
        resultado_completo["version"] = version
        resultado_completo["tiempo_ms"] = (fin - inicio) / 1_000_000
        return resultado_completo

    # Propósito: ejecutar Dijkstra lineal capturando la traza textual paso a paso
    # sin imprimir en consola ni modificar el algoritmo original.
    # Parámetros:
    #   origen: vértice de partida.
    #   destino: vértice de llegada.
    # Resultado esperado: diccionario con el resultado, tiempo_ms y lista de líneas de traza.
    def ejecutar_con_traza(self, origen, destino):
        grafo = self._app_state.obtener_grafo()
        buffer_salida = io.StringIO()
        inicio = time.perf_counter_ns()
        with contextlib.redirect_stdout(buffer_salida):
            resultado = dijkstra(grafo, origen, destino, mostrar_pasos=True)
        fin = time.perf_counter_ns()
        lineas = []
        for linea in buffer_salida.getvalue().splitlines():
            if linea.strip() != "":
                lineas.append(linea)
        resultado_completo = dict(resultado)
        resultado_completo["version"] = "lineal"
        resultado_completo["tiempo_ms"] = (fin - inicio) / 1_000_000
        resultado_completo["traza"] = lineas
        return resultado_completo

    # Propósito: formatear una distancia de Dijkstra en texto legible (incluye ∞).
    # Parámetros:
    #   distancia: valor numérico o INFINITO.
    # Resultado esperado: representación textual de la distancia.
    def formatear_distancia(self, distancia):
        if distancia is None or distancia == INFINITO:
            return texto_distancia(INFINITO)
        return texto_distancia(distancia)

    # Propósito: actualizar el peso de una arista en el estado compartido.
    # Parámetros:
    #   u: vértice 1.
    #   v: vértice 2.
    #   nuevo_peso: peso no negativo a asignar.
    # Resultado esperado: True si el cambio fue aplicado, False si la arista no existe.
    def cambiar_peso_arista(self, u, v, nuevo_peso):
        return self._app_state.modificar_peso(u, v, nuevo_peso)

    # Propósito: restaurar el grafo activo a sus pesos originales.
    # Parámetros: ninguno.
    # Resultado esperado: None.
    def restaurar_grafo(self):
        self._app_state.restaurar_grafo_original()

    # Propósito: renderizar el grafo activo en base64 delegando en RenderizadorGrafo.
    # Parámetros:
    #   ruta: lista de vértices de la ruta óptima a resaltar (opcional).
    #   titulo: título superior de la figura (opcional).
    # Resultado esperado: cadena PNG codificada en base64.
    def renderizar_grafo_base64(self, ruta=None, titulo=None):
        return RenderizadorGrafo(self._app_state, self.obtener_vertices).renderizar_grafo_base64(ruta, titulo)

    # Propósito: exportar el grafo activo a un archivo PNG delegando en RenderizadorGrafo.
    # Parámetros:
    #   ruta_archivo: ruta destino del archivo .png.
    #   ruta: lista de vértices a resaltar (opcional).
    #   titulo: título superior de la imagen (opcional).
    # Resultado esperado: ruta del archivo PNG generado.
    def exportar_png(self, ruta_archivo, ruta=None, titulo=None):
        return RenderizadorGrafo(self._app_state, self.obtener_vertices).exportar_png(ruta_archivo, ruta, titulo)


class RenderizadorGrafo:
    """Construye las representaciones gráficas del grafo activo."""

    # Propósito: inicializar el renderizador con el estado compartido y el proveedor de vértices.
    # Parámetros:
    #   app_state: instancia de AppStateModel.
    #   obtener_vertices: función que devuelve la lista ordenada de vértices activos.
    # Resultado esperado: instancia de RenderizadorGrafo lista para dibujar.
    def __init__(self, app_state, obtener_vertices):
        self._app_state = app_state
        self.obtener_vertices = obtener_vertices

    # Propósito: obtener coordenadas (x, y) para todos los vértices del grafo activo.
    # Usa POSICIONES para el grafo original y genera una distribución circular
    # automática si se cargó un grafo externo desde CSV.
    # Parámetros: ninguno.
    # Resultado esperado: diccionario {vertice: (x, y)}.
    def _obtener_posiciones_dibujo(self):
        vertices = self.obtener_vertices()
        todos_en_original = True
        for vertice in vertices:
            if vertice not in POSICIONES:
                todos_en_original = False
                break

        if todos_en_original and len(vertices) > 0:
            posiciones_activas = {}
            for vertice in vertices:
                posiciones_activas[vertice] = POSICIONES[vertice]
            return posiciones_activas

        posiciones_circulares = {}
        total = len(vertices)
        radio = 4.0
        for indice in range(total):
            angulo = (2.0 * math.pi * indice) / max(total, 1)
            x = radio * math.cos(angulo)
            y = radio * math.sin(angulo)
            posiciones_circulares[vertices[indice]] = (x, y)
        return posiciones_circulares

    # Propósito: construir internamente una figura de Matplotlib (sin usar pyplot
    # interactivo) con los pesos actuales del grafo y la ruta óptima resaltada.
    # Parámetros:
    #   ruta: lista de vértices de la ruta óptima a resaltar (opcional).
    #   titulo: título superior de la figura (opcional).
    # Resultado esperado: instancia de matplotlib.figure.Figure lista para renderizar.
    def _construir_figura_grafo(self, ruta=None, titulo=None):
        ruta_activa = []
        if ruta is not None:
            ruta_activa = list(ruta)

        aristas_ruta = set()
        for i in range(len(ruta_activa) - 1):
            aristas_ruta.add((ruta_activa[i], ruta_activa[i + 1]))
            aristas_ruta.add((ruta_activa[i + 1], ruta_activa[i]))

        modificadas = self._app_state.obtener_aristas_modificadas()
        aristas_actuales = self._app_state.obtener_aristas_actuales()
        posiciones_dibujo = self._obtener_posiciones_dibujo()
        mostrar_etiquetas_peso = len(posiciones_dibujo) <= 20

        figura = Figure(figsize=(9.5, 5.4), dpi=150, facecolor="#FFFFFF")
        eje = figura.add_subplot(111)
        eje.set_facecolor("#FFFFFF")

        for u, v, peso in aristas_actuales:
            if u not in posiciones_dibujo or v not in posiciones_dibujo:
                continue
            x1, y1 = posiciones_dibujo[u]
            x2, y2 = posiciones_dibujo[v]
            en_ruta = (u, v) in aristas_ruta
            esta_modificada = (u, v) in modificadas or (v, u) in modificadas

            if en_ruta:
                color_linea = "#DC2626"
                grosor = 3.8
                estilo = "-"
                color_texto_peso = "#DC2626"
                fondo_etiqueta = "#FEF2F2"
                borde_etiqueta = "#FECACA"
            elif esta_modificada:
                color_linea = "#1E293B"
                grosor = 2.4
                estilo = "--"
                color_texto_peso = "#1E293B"
                fondo_etiqueta = "#F1F5F9"
                borde_etiqueta = "#94A3B8"
            else:
                color_linea = "#94A3B8"
                grosor = 1.6
                estilo = "-"
                color_texto_peso = "#334155"
                fondo_etiqueta = "#FFFFFF"
                borde_etiqueta = "#E2E8F0"

            eje.plot(
                [x1, x2],
                [y1, y2],
                color=color_linea,
                linewidth=grosor,
                linestyle=estilo,
                zorder=1,
            )

            if mostrar_etiquetas_peso or en_ruta:
                etiqueta_peso = str(peso)
                if esta_modificada:
                    etiqueta_peso = str(peso) + " *"

                eje.text(
                    (x1 + x2) / 2.0,
                    (y1 + y2) / 2.0,
                    etiqueta_peso,
                    ha="center",
                    va="center",
                    fontsize=9.5,
                    fontweight="bold",
                    color=color_texto_peso,
                    bbox=dict(
                        facecolor=fondo_etiqueta,
                        edgecolor=borde_etiqueta,
                        boxstyle="round,pad=0.22",
                        linewidth=0.8,
                    ),
                    zorder=2,
                )

        if len(posiciones_dibujo) <= 20:
            tamano_nodo = 950
            tamano_fuente = 12.5
        else:
            tamano_nodo = 240
            tamano_fuente = 7.5

        for vertice in posiciones_dibujo:
            x, y = posiciones_dibujo[vertice]
            if vertice in ruta_activa:
                color_relleno = "#FEF2F2"
                color_borde = "#DC2626"
                color_letra = "#DC2626"
            else:
                color_relleno = "#FFFFFF"
                color_borde = "#1E293B"
                color_letra = "#1E293B"

            eje.scatter(
                x,
                y,
                s=tamano_nodo,
                color=color_relleno,
                edgecolors=color_borde,
                linewidths=2.2,
                zorder=3,
            )
            eje.text(
                x,
                y,
                vertice,
                fontsize=tamano_fuente,
                fontweight="bold",
                color=color_letra,
                ha="center",
                va="center",
                zorder=4,
            )

        if titulo is not None and titulo.strip() != "":
            eje.set_title(
                titulo,
                fontsize=11.5,
                fontweight="bold",
                color="#1E293B",
                pad=12,
            )

        eje.axis("off")
        figura.tight_layout()
        return figura

    # Propósito: renderizar el grafo activo en memoria como imagen PNG codificada
    # en base64 usando Matplotlib Agg sin abrir ventanas ni crear archivos en disco.
    # Parámetros:
    #   ruta: lista de vértices de la ruta óptima a resaltar (opcional).
    #   titulo: texto superior de la gráfica (opcional).
    # Resultado esperado: cadena base64 compatible con la propiedad Image.src de Flet.
    def renderizar_grafo_base64(self, ruta=None, titulo=None):
        figura = self._construir_figura_grafo(ruta=ruta, titulo=titulo)
        canvas = FigureCanvasAgg(figura)
        buffer = io.BytesIO()
        canvas.print_png(buffer)
        bytes_png = buffer.getvalue()
        buffer.close()
        return base64.b64encode(bytes_png).decode("utf-8")

    # Propósito: exportar el grafo activo (con sus pesos actuales y ruta opcional)
    # a un archivo PNG en disco usando el backend no interactivo Agg.
    # Parámetros:
    #   ruta_archivo: ruta de destino del archivo .png.
    #   ruta: lista de vértices a resaltar en rojo (opcional).
    #   titulo: título superior de la imagen (opcional).
    # Resultado esperado: cadena con la ruta del archivo PNG generado.
    def exportar_png(self, ruta_archivo, ruta=None, titulo=None):
        directorio = os.path.dirname(ruta_archivo)
        if directorio != "" and not os.path.exists(directorio):
            os.makedirs(directorio, exist_ok=True)
        figura = self._construir_figura_grafo(ruta=ruta, titulo=titulo)
        canvas = FigureCanvasAgg(figura)
        with open(ruta_archivo, "wb") as archivo:
            canvas.print_png(archivo)
        return ruta_archivo
