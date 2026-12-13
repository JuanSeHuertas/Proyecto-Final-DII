# Integrante 1: Juan Sebastián Huertas Montoya – 2459505
# Integrante 2: Juan Esteban Herrera Jaramillo – 2569084
# Integrante 3: Juan José Cardona Rodríguez – 2569066
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5
#
# Archivo: src/ui/models/rendimiento_model.py
# Propósito: envolver los módulos de generación de grafos experimentales y
# mediciones de rendimiento, además de leer resultados/mediciones.csv,
# resultados/equipo.txt y resultados/graficas/tiempos_dijkstra.png para la vista.

import base64
import csv
import os
import random

import matplotlib

matplotlib.use("Agg")

from src.services import mediciones
from src.models import generador_grafos
from src.models.grafo import guardar_aristas_csv
from src.rutas import DATOS, RESULTADOS


RUTA_MEDICIONES_CSV = RESULTADOS / "mediciones.csv"
RUTA_MEDICIONES_DETALLE_CSV = RESULTADOS / "mediciones_detalle.csv"
RUTA_EQUIPO_TXT = RESULTADOS / "equipo.txt"
RUTA_GRAFICA_TIEMPOS = RESULTADOS / "graficas" / "tiempos_dijkstra.png"


class RendimientoModel:
    """Modelo MVC encargado de leer y ejecutar las pruebas empíricas de rendimiento."""

    # Propósito: inicializar el modelo con las rutas estándar de los resultados.
    # Parámetros: ninguno.
    # Resultado esperado: instancia de RendimientoModel configurada.
    def __init__(self):
        self._ruta_mediciones = RUTA_MEDICIONES_CSV
        self._ruta_detalle = RUTA_MEDICIONES_DETALLE_CSV
        self._ruta_equipo = RUTA_EQUIPO_TXT
        self._ruta_grafica = RUTA_GRAFICA_TIEMPOS

    # Propósito: leer el archivo resultados/mediciones.csv y convertir sus campos
    # numéricos a enteros o flotantes para mostrarlos en tablas y gráficas.
    # Parámetros: ninguno.
    # Resultado esperado: lista de diccionarios con cada fila de mediciones.
    def leer_mediciones_csv(self):
        if not os.path.exists(self._ruta_mediciones):
            return []
        filas = []
        with open(self._ruta_mediciones, "r", newline="", encoding="utf-8") as archivo:
            lector = csv.DictReader(archivo)
            for fila in lector:
                filas.append({
                    "grafo": fila.get("grafo", ""),
                    "vertices": int(fila.get("vertices", 0)),
                    "aristas": int(fila.get("aristas", 0)),
                    "densidad": float(fila.get("densidad", 0.0)),
                    "version": fila.get("version", ""),
                    "origen": fila.get("origen", ""),
                    "destino": fila.get("destino", ""),
                    "costo": int(fila.get("costo", 0)),
                    "nodos_extraidos": int(fila.get("nodos_extraidos", 0)),
                    "relajaciones_exitosas": int(fila.get("relajaciones_exitosas", 0)),
                    "repeticiones": int(fila.get("repeticiones", 0)),
                    "mediana_ms": float(fila.get("mediana_ms", 0.0)),
                    "promedio_ms": float(fila.get("promedio_ms", 0.0)),
                    "desviacion_ms": float(fila.get("desviacion_ms", 0.0)),
                    "minimo_ms": float(fila.get("minimo_ms", 0.0)),
                    "maximo_ms": float(fila.get("maximo_ms", 0.0)),
                    "variacion_importante": fila.get("variacion_importante", ""),
                })
        return filas

    # Propósito: leer el archivo resultados/equipo.txt como texto completo y
    # como diccionario clave-valor.
    # Parámetros: ninguno.
    # Resultado esperado: diccionario con "existe", "texto" y "datos" (pares clave-valor).
    def leer_datos_equipo(self):
        if not os.path.exists(self._ruta_equipo):
            return {
                "existe": False,
                "texto": "",
                "datos": {},
            }
        with open(self._ruta_equipo, "r", encoding="utf-8") as archivo:
            texto = archivo.read().strip()

        datos = {}
        for linea in texto.splitlines():
            if ":" in linea:
                partes = linea.split(":", 1)
                clave = partes[0].strip()
                valor = partes[1].strip()
                datos[clave] = valor

        return {
            "existe": True,
            "texto": texto,
            "datos": datos,
        }

    # Propósito: verificar la existencia de la gráfica de tiempos y devolver su
    # ruta y contenido opcional codificado en base64.
    # Parámetros:
    #   incluir_base64: si es True lee la imagen y devuelve su cadena base64.
    # Resultado esperado: diccionario con "existe", "ruta" y "base64".
    def obtener_grafica_tiempos(self, incluir_base64=True):
        if not os.path.exists(self._ruta_grafica):
            return {
                "existe": False,
                "ruta": self._ruta_grafica,
                "base64": None,
            }
        contenido_b64 = None
        if incluir_base64:
            with open(self._ruta_grafica, "rb") as archivo:
                contenido_b64 = base64.b64encode(archivo.read()).decode("utf-8")
        return {
            "existe": True,
            "ruta": self._ruta_grafica,
            "base64": contenido_b64,
        }

    # Propósito: calcular la aceleración (speedup) entre la versión lineal y la
    # versión con heap para cada tamaño de grafo presente en las mediciones,
    # manejando limpiamente posibles filas duplicadas en el CSV.
    # Parámetros:
    #   filas: lista de diccionarios retornada por leer_mediciones_csv().
    # Resultado esperado: lista ordenada de diccionarios comparativos por tamaño.
    def calcular_resumen_comparativo(self, filas):
        por_vertices = {}
        for fila in filas:
            clave_vertices = int(fila["vertices"])
            if clave_vertices not in por_vertices:
                por_vertices[clave_vertices] = {}
            version = fila["version"].strip().lower()
            por_vertices[clave_vertices][version] = fila

        resumen = []
        for vertices in sorted(por_vertices.keys()):
            grupo = por_vertices[vertices]
            fila_lineal = grupo.get("lineal")
            fila_heap = grupo.get("heap")
            if fila_lineal is not None and fila_heap is not None:
                mediana_lineal = fila_lineal["mediana_ms"]
                mediana_heap = fila_heap["mediana_ms"]
                if mediana_heap > 0:
                    aceleracion = round(mediana_lineal / mediana_heap, 2)
                else:
                    aceleracion = 0.0
                resumen.append({
                    "grafo": fila_lineal["grafo"],
                    "vertices": fila_lineal["vertices"],
                    "aristas": fila_lineal["aristas"],
                    "densidad": fila_lineal["densidad"],
                    "mediana_lineal_ms": mediana_lineal,
                    "mediana_heap_ms": mediana_heap,
                    "promedio_lineal_ms": fila_lineal["promedio_ms"],
                    "desviacion_lineal_ms": fila_lineal["desviacion_ms"],
                    "promedio_heap_ms": fila_heap["promedio_ms"],
                    "desviacion_heap_ms": fila_heap["desviacion_ms"],
                    "aceleracion_x": aceleracion,
                })
        return resumen

    # Propósito: regenerar los grafos experimentales de 50, 100 y 500 vértices
    # utilizando exactamente la semilla y parámetros de generador_grafos.py.
    # Parámetros: ninguno.
    # Resultado esperado: lista de diccionarios describiendo cada grafo generado.
    def generar_grafos_experimentales(self):
        directorio = str(DATOS / "grafos_experimentales")
        if not os.path.exists(directorio):
            os.makedirs(directorio, exist_ok=True)

        random.seed(generador_grafos.SEMILLA)
        generados = []
        for n in generador_grafos.TAMANIOS:
            m = n * generador_grafos.ARISTAS_POR_VERTICE
            aristas = generador_grafos.generar_aristas(n, m)
            ruta_archivo = directorio + "/grafo_" + str(n) + ".csv"
            guardar_aristas_csv(aristas, ruta_archivo)
            generados.append({
                "vertices": n,
                "aristas": m,
                "densidad": generador_grafos.densidad(n, m),
                "archivo": ruta_archivo,
            })
        return generados

    # Propósito: ejecutar el protocolo completo de mediciones de rendimiento
    # (lineal vs heap) y actualizar mediciones.csv, mediciones_detalle.csv,
    # equipo.txt y tiempos_dijkstra.png.
    # Parámetros:
    #   callback_progreso: función opcional (paso_actual, total_pasos, mensaje).
    # Resultado esperado: lista de filas de resumen generadas.
    def ejecutar_mediciones(self, callback_progreso=None):
        return mediciones.ejecutar_mediciones(
            ruta_mediciones=self._ruta_mediciones,
            ruta_detalle=self._ruta_detalle,
            ruta_equipo=self._ruta_equipo,
            ruta_grafica=self._ruta_grafica,
            callback_progreso=callback_progreso,
        )
