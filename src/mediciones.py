# Integrante1: PrimerNombre SegundoApellido – código1
# Integrante2: PrimerNombre SegundoApellido – código2
# Integrante3: PrimerNombre SegundoApellido – código3
# Docente: Luis Germán Toro Pareja
# Número de grupo:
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
#   python src/generador_grafos.py   (primero, una sola vez)
#   python src/mediciones.py

import csv
import platform
import statistics
import time

import matplotlib.pyplot as plt

from dijkstra import dijkstra, dijkstra_heap
from generador_grafos import densidad
from grafo import cargar_grafo_csv, grafo_original

REPETICIONES = 30

# Grafos que se van a medir: (nombre, archivo CSV, origen).
# El destino es el vértice MÁS LEJANO del origen (en el original es V), así
# Dijkstra tiene que fijar todos los vértices y los tamaños son comparables.
CASOS = [
    ("original (8)", None, "P"),
    ("50 vértices", "datos/grafos_experimentales/grafo_50.csv", "0"),
    ("100 vértices", "datos/grafos_experimentales/grafo_100.csv", "0"),
    ("500 vértices", "datos/grafos_experimentales/grafo_500.csv", "0"),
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


# Descripción de la función: guarda en un archivo de texto los datos del
# equipo donde se hicieron las mediciones.
# Parámetros:
#   ruta_archivo: nombre del archivo .txt.
# Retorna: None.
# Ejemplo: guardar_datos_equipo("resultados/equipo.txt")
def guardar_datos_equipo(ruta_archivo):
    with open(ruta_archivo, "w", encoding="utf-8") as archivo:
        archivo.write("Procesador: " + platform.processor() + "\n")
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


# Programa principal.
if __name__ == "__main__":
    print("Equipo:", platform.processor(), "|", platform.platform(),
          "| Python", platform.python_version())
    guardar_datos_equipo("resultados/equipo.txt")

    filas = []          # resumen (una fila por grafo y versión)
    detalle = []        # cada una de las repeticiones

    for nombre, archivo, origen in CASOS:
        # 1. Cargar el grafo y escoger el destino ANTES de medir.
        if archivo is None:
            grafo = grafo_original()
        else:
            grafo = cargar_grafo_csv(archivo)
        destino = vertice_mas_lejano(grafo, origen)
        n = len(grafo)
        m = contar_aristas(grafo)

        # 3. Prueba inicial: las dos versiones deben dar el mismo costo.
        prueba_lineal = dijkstra(grafo, origen, destino)
        prueba_heap = dijkstra_heap(grafo, origen, destino)
        if prueba_lineal["costo"] != prueba_heap["costo"]:
            print("ERROR: las dos versiones no coinciden en", nombre)

        for version, algoritmo in [("lineal", dijkstra), ("heap", dijkstra_heap)]:
            tiempos = medir(algoritmo, grafo, origen, destino)
            mediana = statistics.median(tiempos)
            promedio = statistics.mean(tiempos)
            desviacion = statistics.stdev(tiempos)
            # Variación importante: la desviación supera el 20 % del promedio.
            if desviacion > 0.20 * promedio:
                variacion = "si"
            else:
                variacion = "no"

            filas.append({
                "grafo": nombre, "vertices": n, "aristas": m,
                "densidad": densidad(n, m), "version": version,
                "origen": origen, "destino": destino,
                "costo": prueba_lineal["costo"],
                "nodos_extraidos": prueba_lineal["nodos_extraidos"],
                "relajaciones_exitosas": prueba_lineal["relajaciones_exitosas"],
                "repeticiones": REPETICIONES,
                "mediana_ms": round(mediana, 4), "promedio_ms": round(promedio, 4),
                "desviacion_ms": round(desviacion, 4),
                "minimo_ms": round(min(tiempos), 4), "maximo_ms": round(max(tiempos), 4),
                "variacion_importante": variacion,
            })
            for i in range(len(tiempos)):
                detalle.append({"grafo": nombre, "version": version,
                                "repeticion": i + 1, "tiempo_ms": round(tiempos[i], 4)})
            print(nombre, "|", version, "| mediana", round(mediana, 4), "ms | promedio",
                  round(promedio, 4), "ms | variación importante:", variacion)

    # Guardar los resultados en CSV (se pueden abrir en Excel).
    with open("resultados/mediciones.csv", "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(filas[0].keys()))
        escritor.writeheader()
        escritor.writerows(filas)
    with open("resultados/mediciones_detalle.csv", "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(detalle[0].keys()))
        escritor.writeheader()
        escritor.writerows(detalle)

    graficar(filas, "resultados/graficas/tiempos_dijkstra.png")
    print("Listo: resultados/mediciones.csv, resultados/mediciones_detalle.csv,")
    print("       resultados/equipo.txt y resultados/graficas/tiempos_dijkstra.png")
