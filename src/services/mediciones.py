# Integrante 1: Juan Sebastián Huertas Montoya – 2459505
# Integrante 2: Juan Esteban Herrera Jaramillo – 2569084
# Integrante 3: Juan José Cardona Rodríguez – 2569066
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5
#
# Archivo: mediciones.py
# Propósito: medir el tiempo de Dijkstra (versión lineal y versión heapq) en
# grafos de 8, 50, 100 y 500 vértices, siguiendo el protocolo del enunciado:
#   1. Los grafos se cargan ANTES de iniciar el cronómetro y se usa el mismo
#      grafo para las dos versiones.
#   2. Los grafos son conexos y con pesos positivos (ver generador_grafos.py).
#   3. Se hace una prueba inicial y una ejecución de calentamiento.
#   4. Cada medición se repite 30 veces (el mínimo pedido es 10).
#   5. Se mide con time.perf_counter_ns().
#   6. Dentro del tiempo NO hay carga del grafo, impresiones ni gráficas.
#   7. Se reportan mediana y promedio, y se marca si hubo mucha variación.
#   8. Se guardan los datos del equipo, Python, estructura de datos y densidad.
#
# Uso (desde la raíz del repositorio):
#   python -m src.models.generador_grafos   (primero, una sola vez)
#   python -m src.services.mediciones

import csv
import platform
import statistics
import time

import matplotlib.pyplot as plt

from src.models.dijkstra import dijkstra, dijkstra_heap
from src.models.generador_grafos import densidad
from src.models.grafo import cargar_grafo_csv, grafo_original
from src.rutas import DATOS, RESULTADOS

REPETICIONES = 30

# Grafos que se van a medir: (nombre, archivo CSV, origen).
# El destino es el vértice MÁS LEJANO del origen (en el original es V), así
# Dijkstra tiene que fijar todos los vértices y los tamaños son comparables.
CASOS = [
    ("original (8)", None, "P"),
    ("50 vértices", DATOS / "grafos_experimentales" / "grafo_50.csv", "0"),
    ("100 vértices", DATOS / "grafos_experimentales" / "grafo_100.csv", "0"),
    ("500 vértices", DATOS / "grafos_experimentales" / "grafo_500.csv", "0"),
]


# Descripción de la función: cuenta las aristas de un grafo no dirigido
# (cada arista aparece dos veces en la lista de adyacencia).
# Parámetros:
#   grafo: lista de adyacencia.
# Retorna: número de aristas.
# Ejemplo: contar_aristas(grafo_original()) -> 13
def contar_aristas(grafo):
    total = 0
    for vertice in grafo:
        total = total + len(grafo[vertice])
    return total // 2


# Descripción de la función: busca el vértice más lejano del origen (el de
# mayor costo mínimo). Se calcula antes de medir, fuera del cronómetro.
# Parámetros:
#   grafo: lista de adyacencia.
#   origen: vértice de partida.
# Retorna: el vértice más lejano.
# Ejemplo: vertice_mas_lejano(grafo_original(), "P") -> "V"
def vertice_mas_lejano(grafo, origen):
    mas_lejano = origen
    mayor_costo = 0
    for vertice in grafo:
        costo = dijkstra_heap(grafo, origen, vertice)["costo"]
        if costo > mayor_costo:
            mayor_costo = costo
            mas_lejano = vertice
    return mas_lejano


# Descripción de la función: mide varias veces el tiempo de una versión de
# Dijkstra. Solo la llamada al algoritmo queda dentro del cronómetro.
# Parámetros:
#   algoritmo: la función dijkstra o dijkstra_heap.
#   grafo, origen, destino: datos de la consulta.
# Retorna: lista con los tiempos en milisegundos.
# Ejemplo: medir(dijkstra, grafo_original(), "P", "V") -> [0.021, 0.019, ...]
def medir(algoritmo, grafo, origen, destino):
    algoritmo(grafo, origen, destino)          # calentamiento (no se mide)
    tiempos = []
    for i in range(REPETICIONES):
        inicio = time.perf_counter_ns()
        algoritmo(grafo, origen, destino)
        fin = time.perf_counter_ns()
        tiempos.append((fin - inicio) / 1_000_000)   # nanosegundos -> ms
    return tiempos


# Descripción de la función: obtiene el nombre del procesador de forma
# multiplataforma (incluye lectura de /proc/cpuinfo en Linux cuando
# platform.processor() devuelve una cadena vacía).
# Parámetros: ninguno.
# Retorna: cadena con el nombre o arquitectura del procesador.
def obtener_nombre_procesador():
    nombre = platform.processor().strip()
    if nombre != "":
        return nombre
    try:
        with open("/proc/cpuinfo", "r", encoding="utf-8") as archivo:
            for linea in archivo:
                if linea.lower().startswith("model name"):
                    partes = linea.split(":", 1)
                    if len(partes) == 2 and partes[1].strip() != "":
                        return partes[1].strip()
    except OSError:
        pass
    maquina = platform.machine().strip()
    if maquina != "":
        return maquina
    return "Desconocido"


# Descripción de la función: guarda en un archivo de texto los datos del
# equipo donde se hicieron las mediciones.
# Parámetros:
#   ruta_archivo: nombre del archivo .txt.
# Retorna: None.
# Ejemplo: guardar_datos_equipo("resultados/equipo.txt")
def guardar_datos_equipo(ruta_archivo):
    with open(ruta_archivo, "w", encoding="utf-8") as archivo:
        archivo.write("Procesador: " + obtener_nombre_procesador() + "\n")
        archivo.write("Sistema operativo: " + platform.platform() + "\n")
        archivo.write("Versión de Python: " + platform.python_version() + "\n")
        archivo.write("Estructura de datos: lista de adyacencia "
                      "(diccionario de listas de tuplas)\n")
        archivo.write("Repeticiones por medición: " + str(REPETICIONES) + "\n")
        archivo.write("Fecha: " + time.strftime("%Y-%m-%d %H:%M") + "\n")


# Descripción de la función: dibuja la mediana del tiempo de cada versión
# según el número de vértices.
# Parámetros:
#   filas: lista de diccionarios con los resultados.
#   ruta_archivo: nombre del .png.
# Retorna: None.
# Ejemplo: graficar(filas, "resultados/graficas/tiempos_dijkstra.png")
def graficar(filas, ruta_archivo):
    plt.figure(figsize=(8, 5))
    colores = {"lineal": "#257de0", "heap": "#f47230"}
    for version in ["lineal", "heap"]:
        vertices = []
        medianas = []
        for fila in filas:
            if fila["version"] == version:
                vertices.append(fila["vertices"])
                medianas.append(fila["mediana_ms"])
        plt.plot(vertices, medianas, marker="o", linewidth=2, color=colores[version],
                 label="Dijkstra " + version)
        # etiqueta con el valor del último punto
        plt.annotate(str(round(medianas[-1], 2)) + " ms", (vertices[-1], medianas[-1]),
                     xytext=(6, 0), textcoords="offset points", va="center")
    plt.title("Tiempo de Dijkstra según el número de vértices\n"
              "(mediana de " + str(REPETICIONES) + " repeticiones)")
    plt.xlabel("Número de vértices")
    plt.ylabel("Mediana del tiempo (ms)")
    plt.xticks([8, 50, 100, 500])
    plt.xlim(0, 600)
    plt.grid(axis="y", color="#e6e6e6")
    plt.legend()
    plt.tight_layout()
    plt.savefig(ruta_archivo, dpi=150)
    plt.close()


# Descripción de la función: ejecuta el protocolo completo de mediciones
# (lineal y heap) sobre los grafos de 8, 50, 100 y 500 vértices y guarda los
# archivos CSV, datos del equipo y gráfica comparativa.
# Parámetros:
#   ruta_mediciones, ruta_detalle, ruta_equipo, ruta_grafica: rutas de salida (opcionales).
#   callback_progreso: función opcional (paso_actual, total_pasos, mensaje).
# Retorna: lista de diccionarios con el resumen de mediciones.
def ejecutar_mediciones(ruta_mediciones=None, ruta_detalle=None, ruta_equipo=None,
                        ruta_grafica=None, callback_progreso=None):
    ruta_mediciones = ruta_mediciones or RESULTADOS / "mediciones.csv"
    ruta_detalle = ruta_detalle or RESULTADOS / "mediciones_detalle.csv"
    ruta_equipo = ruta_equipo or RESULTADOS / "equipo.txt"
    ruta_grafica = ruta_grafica or RESULTADOS / "graficas" / "tiempos_dijkstra.png"
    guardar_datos_equipo(ruta_equipo)
    filas = []
    detalle = []
    paso_actual = 0
    total_pasos = len(CASOS) * 2
    for nombre, archivo, origen in CASOS:
        if archivo is None:
            grafo = grafo_original()
        else:
            grafo = cargar_grafo_csv(archivo)
        destino = vertice_mas_lejano(grafo, origen)
        n = len(grafo)
        m = contar_aristas(grafo)

        prueba_lineal = dijkstra(grafo, origen, destino)
        prueba_heap = dijkstra_heap(grafo, origen, destino)
        if prueba_lineal["costo"] != prueba_heap["costo"]:
            raise ValueError("Las dos versiones de Dijkstra no coinciden en " + nombre)

        for version, algoritmo in [("lineal", dijkstra), ("heap", dijkstra_heap)]:
            if version == "lineal":
                resultado_version = prueba_lineal
            else:
                resultado_version = prueba_heap
            paso_actual += 1
            if callback_progreso is not None:
                callback_progreso(paso_actual, total_pasos, "Midiendo " + nombre + " (" + version + ")")
            tiempos = medir(algoritmo, grafo, origen, destino)
            mediana = statistics.median(tiempos)
            promedio = statistics.mean(tiempos)
            desviacion = statistics.stdev(tiempos)
            if desviacion > 0.20 * promedio:
                variacion = "si"
            else:
                variacion = "no"

            filas.append({
                "grafo": nombre, "vertices": n, "aristas": m,
                "densidad": densidad(n, m), "version": version,
                "origen": origen, "destino": destino,
                "costo": resultado_version["costo"],
                "nodos_extraidos": resultado_version["nodos_extraidos"],
                "relajaciones_exitosas": resultado_version["relajaciones_exitosas"],
                "repeticiones": REPETICIONES,
                "mediana_ms": round(mediana, 4), "promedio_ms": round(promedio, 4),
                "desviacion_ms": round(desviacion, 4),
                "minimo_ms": round(min(tiempos), 4), "maximo_ms": round(max(tiempos), 4),
                "variacion_importante": variacion,
            })
            for i in range(len(tiempos)):
                detalle.append({"grafo": nombre, "version": version,
                                "repeticion": i + 1, "tiempo_ms": round(tiempos[i], 4)})
    with open(ruta_mediciones, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(filas[0].keys()))
        escritor.writeheader()
        escritor.writerows(filas)
    with open(ruta_detalle, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(detalle[0].keys()))
        escritor.writeheader()
        escritor.writerows(detalle)

    graficar(filas, ruta_grafica)
    return filas


if __name__ == "__main__":
    print("Equipo:", obtener_nombre_procesador(), "|", platform.platform(),
          "| Python", platform.python_version())
    for fila in ejecutar_mediciones():
        print(fila["grafo"], "|", fila["version"], "| mediana", fila["mediana_ms"],
              "ms | promedio", fila["promedio_ms"], "ms | variación importante:",
              fila["variacion_importante"])
    print("Listo: resultados/mediciones.csv, resultados/mediciones_detalle.csv,")
    print("       resultados/equipo.txt y resultados/graficas/tiempos_dijkstra.png")
