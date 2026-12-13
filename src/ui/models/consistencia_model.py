# Integrante 1: Juan Sebastián Huertas Montoya – 2459505
# Integrante 2: Juan Esteban Herrera Jaramillo – 2569084
# Integrante 3: Juan José Cardona Rodríguez – 2569066
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5
#
# Archivo: src/ui/models/consistencia_model.py
# Propósito: envolver prueba_consistencia.py, descubrir dinámicamente todos los
# archivos resultados/prueba_consistencia_*.csv, leer sus tablas y calcular la
# precisión y tiempos promedio de cada evaluación.

import csv
import os

from src.services import agente, prueba_consistencia
from src.rutas import RESULTADOS


CARPETA_RESULTADOS = str(RESULTADOS)
PREFIJO_CONSISTENCIA = "prueba_consistencia_"
SUFIJO_CSV = ".csv"


class ConsistenciaModel:
    """Modelo MVC para cargar, comparar y ejecutar pruebas de consistencia del agente."""

    # Propósito: inicializar el modelo con la carpeta de resultados y el estado global.
    # Parámetros:
    #   app_state: instancia compartida de AppStateModel (opcional).
    # Resultado esperado: instancia de ConsistenciaModel lista para operar.
    def __init__(self, app_state=None):
        self._app_state = app_state
        self._carpeta_resultados = CARPETA_RESULTADOS

    # Propósito: derivar una etiqueta legible del modelo a partir del nombre del CSV.
    # Parámetros:
    #   nombre_archivo: nombre base del archivo (ej. prueba_consistencia_qwen2.5_7b.csv).
    # Resultado esperado: etiqueta limpia del experimento o modelo.
    def _etiqueta_desde_nombre(self, nombre_archivo):
        etiqueta = nombre_archivo
        if etiqueta.startswith(PREFIJO_CONSISTENCIA):
            etiqueta = etiqueta[len(PREFIJO_CONSISTENCIA):]
        if etiqueta.endswith(SUFIJO_CSV):
            etiqueta = etiqueta[:-len(SUFIJO_CSV)]
        return etiqueta

    # Propósito: descubrir dinámicamente todos los archivos
    # resultados/prueba_consistencia_*.csv ordenados alfabéticamente.
    # Parámetros: ninguno.
    # Resultado esperado: lista de diccionarios con ruta, nombre_archivo y etiqueta.
    def listar_archivos_consistencia(self):
        if not os.path.exists(self._carpeta_resultados):
            return []
        nombres = sorted(os.listdir(self._carpeta_resultados))
        archivos = []
        for nombre in nombres:
            es_prefijo = nombre.startswith(PREFIJO_CONSISTENCIA)
            es_csv = nombre.endswith(SUFIJO_CSV)
            if es_prefijo and es_csv:
                ruta_completa = os.path.join(self._carpeta_resultados, nombre)
                archivos.append({
                    "ruta": ruta_completa,
                    "nombre_archivo": nombre,
                    "etiqueta": self._etiqueta_desde_nombre(nombre),
                })
        return archivos

    # Propósito: leer un CSV de prueba de consistencia y calcular precisión,
    # conteo de aciertos/errores y promedios de tiempo.
    # Parámetros:
    #   ruta_archivo: ruta al archivo CSV de consistencia.
    # Resultado esperado: diccionario con metadatos, métricas y lista de filas.
    def cargar_reporte_csv(self, ruta_archivo):
        nombre_archivo = os.path.basename(ruta_archivo)
        etiqueta = self._etiqueta_desde_nombre(nombre_archivo)
        if not os.path.exists(ruta_archivo):
            return {
                "ruta": ruta_archivo,
                "nombre_archivo": nombre_archivo,
                "etiqueta": etiqueta,
                "total": 0,
                "correctas": 0,
                "incorrectas": 0,
                "precision_porcentaje": 0.0,
                "tiempo_dijkstra_promedio_ms": 0.0,
                "tiempo_total_promedio_ms": 0.0,
                "filas": [],
            }

        filas = []
        correctas = 0
        suma_dijkstra = 0.0
        suma_total = 0.0

        with open(ruta_archivo, "r", newline="", encoding="utf-8") as archivo:
            lector = csv.DictReader(archivo)
            for fila in lector:
                validacion = fila.get("validacion", "").strip().lower()
                if validacion == "correcto":
                    correctas = correctas + 1
                tiempo_dijkstra = float(fila.get("tiempo_dijkstra_ms", 0.0))
                tiempo_total = float(fila.get("tiempo_total_ms", 0.0))
                suma_dijkstra = suma_dijkstra + tiempo_dijkstra
                suma_total = suma_total + tiempo_total

                filas.append({
                    "consulta_num": int(fila.get("consulta_num", len(filas) + 1)),
                    "consulta": fila.get("consulta", ""),
                    "cambios_de_peso": fila.get("cambios_de_peso", "ninguno"),
                    "origen": fila.get("origen", ""),
                    "destino": fila.get("destino", ""),
                    "ruta_python": fila.get("ruta_python", ""),
                    "costo_python": fila.get("costo_python", ""),
                    "respuesta_agente": fila.get("respuesta_agente", ""),
                    "validacion": validacion,
                    "tiempo_dijkstra_ms": tiempo_dijkstra,
                    "tiempo_total_ms": tiempo_total,
                })

        total = len(filas)
        incorrectas = total - correctas
        if total > 0:
            precision = round((correctas / total) * 100.0, 1)
            promedio_dijkstra = round(suma_dijkstra / total, 4)
            promedio_total = round(suma_total / total, 1)
        else:
            precision = 0.0
            promedio_dijkstra = 0.0
            promedio_total = 0.0

        return {
            "ruta": ruta_archivo,
            "nombre_archivo": nombre_archivo,
            "etiqueta": etiqueta,
            "total": total,
            "correctas": correctas,
            "incorrectas": incorrectas,
            "precision_porcentaje": precision,
            "tiempo_dijkstra_promedio_ms": promedio_dijkstra,
            "tiempo_total_promedio_ms": promedio_total,
            "filas": filas,
        }

    # Propósito: descubrir y cargar todos los reportes de consistencia disponibles
    # en la carpeta resultados/ para comparar modelos entre sí.
    # Parámetros: ninguno.
    # Resultado esperado: lista de diccionarios retornados por cargar_reporte_csv().
    def cargar_todos_los_reportes(self):
        reportes = []
        archivos = self.listar_archivos_consistencia()
        for info in archivos:
            reportes.append(self.cargar_reporte_csv(info["ruta"]))
        return reportes

    # Propósito: obtener las consultas definidas en prueba_consistencia.py.
    # Parámetros: ninguno.
    # Resultado esperado: lista de diccionarios con numero, cambios y consulta.
    def obtener_consultas_oficiales(self):
        consultas = []
        for indice in range(len(prueba_consistencia.PRUEBAS)):
            cambios, texto_consulta = prueba_consistencia.PRUEBAS[indice]
            consultas.append({
                "numero": indice + 1,
                "cambios": prueba_consistencia.texto_cambios(cambios),
                "consulta": texto_consulta,
            })
        return consultas

    # Propósito: ejecutar las pruebas de consistencia contra Ollama usando el
    # modelo indicado (o el modelo activo en AppStateModel) y guardar el CSV.
    # Parámetros:
    #   modelo: tag del modelo de Ollama a evaluar (opcional).
    #   callback_progreso: función opcional (numero_actual, total, consulta).
    # Resultado esperado: diccionario del reporte generado (mismo formato de cargar_reporte_csv).
    def ejecutar_prueba_consistencia(self, modelo=None, callback_progreso=None):
        if modelo is not None and modelo.strip() != "":
            modelo_evaluado = modelo.strip()
        elif self._app_state is not None:
            modelo_evaluado = self._app_state.obtener_modelo_ollama()
        else:
            modelo_evaluado = agente.MODELO

        ruta_csv, _ = prueba_consistencia.ejecutar_prueba_consistencia(
            modelo_evaluado,
            carpeta_resultados=self._carpeta_resultados,
            callback_progreso=callback_progreso,
        )
        return self.cargar_reporte_csv(str(ruta_csv))
