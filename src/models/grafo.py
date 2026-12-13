# Integrante 1: Juan Sebastián Huertas Montoya – 2459505
# Integrante 2: Juan Esteban Herrera Jaramillo – 2569084
# Integrante 3: Juan José Cardona Rodríguez – 2569066
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5
#
# Archivo: grafo.py
# Propósito: guardar el grafo del proyecto (campus Príncipe -> Villa Campestre)
# y las funciones para construirlo, cambiar pesos y guardarlo/leerlo en CSV.
#
# El grafo se representa con una LISTA DE ADYACENCIA: un diccionario donde
# cada vértice tiene la lista de sus vecinos con el peso de la arista.
#   grafo = {"P": [("A", 350), ("B", 520)], "A": [("P", 350), ...], ...}

import csv

from src.rutas import DATOS


# Descripción de la función: lee las aristas base del grafo del proyecto desde
# datos/grafo_original.csv.
# Parámetros: ninguno.
# Retorna: lista de tuplas (vertice_1, vertice_2, peso).
def _leer_aristas_originales():
    with open(DATOS / "grafo_original.csv", newline="", encoding="utf-8") as archivo:
        lector = csv.DictReader(archivo)
        return [(fila["vertice_1"], fila["vertice_2"], int(fila["peso"])) for fila in lector]


ARISTAS_ORIGINALES = _leer_aristas_originales()

# Qué significa cada vértice dentro del ejercicio.
SIGNIFICADO = {
    "P": "Campus Príncipe (origen)",
    "A": "Punto intermedio A",
    "B": "Punto intermedio B",
    "C": "Punto intermedio C",
    "D": "Punto intermedio D",
    "E": "Punto intermedio E",
    "F": "Punto intermedio F",
    "V": "Campus Villa Campestre (destino)",
}


# Descripción de la función: construye la lista de adyacencia a partir de una
# lista de aristas. Como el grafo es no dirigido, cada arista se agrega en
# los dos vértices.
# Parámetros:
#   aristas: lista de tuplas (u, v, peso).
# Retorna: diccionario {vértice: [(vecino, peso), ...]}.
# Ejemplo: construir_grafo([("P", "A", 350)])
#          -> {"P": [("A", 350)], "A": [("P", 350)]}
def construir_grafo(aristas):
    grafo = {}
    for u, v, peso in aristas:
        if u not in grafo:
            grafo[u] = []
        if v not in grafo:
            grafo[v] = []
        grafo[u].append((v, peso))
        grafo[v].append((u, peso))
    return grafo


# Descripción de la función: devuelve el grafo original del proyecto.
# Parámetros: ninguno.
# Retorna: lista de adyacencia del grafo de 8 vértices y 13 aristas.
# Ejemplo: grafo_original()["P"] -> [("A", 350), ("B", 520)]
def grafo_original():
    return construir_grafo(ARISTAS_ORIGINALES)


# Descripción de la función: cambia el peso de la arista u–v en los dos
# sentidos. Se usa para las pruebas de cambios controlados de pesos.
# Parámetros:
#   grafo: lista de adyacencia que se va a modificar.
#   u, v: extremos de la arista.
#   nuevo_peso: número con el peso nuevo.
# Retorna: True si la arista existía y se cambió, False si no existe.
# Ejemplo: cambiar_peso(g, "D", "F", 500) -> True (D–F pasa de 180 a 500)
def cambiar_peso(grafo, u, v, nuevo_peso):
    if u not in grafo or v not in grafo:
        return False
    encontrada = False
    for i in range(len(grafo[u])):
        if grafo[u][i][0] == v:
            grafo[u][i] = (v, nuevo_peso)
            encontrada = True
    for i in range(len(grafo[v])):
        if grafo[v][i][0] == u:
            grafo[v][i] = (u, nuevo_peso)
    return encontrada


# Descripción de la función: guarda una lista de aristas en un archivo CSV
# (se puede abrir en Excel). Cada fila es: origen, destino, peso.
# Parámetros:
#   aristas: lista de tuplas (u, v, peso).
#   ruta_archivo: nombre del archivo .csv.
# Retorna: None (crea el archivo).
# Ejemplo: guardar_aristas_csv(ARISTAS_ORIGINALES, "datos/grafo_original.csv")
def guardar_aristas_csv(aristas, ruta_archivo):
    with open(ruta_archivo, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(["vertice_1", "vertice_2", "peso"])
        for u, v, peso in aristas:
            escritor.writerow([u, v, peso])


# Descripción de la función: lee un CSV de aristas y construye el grafo.
# Parámetros:
#   ruta_archivo: nombre del archivo .csv.
# Retorna: lista de adyacencia.
# Ejemplo: cargar_grafo_csv("datos/grafo_original.csv")["P"]
#          -> [("A", 350), ("B", 520)]
def cargar_grafo_csv(ruta_archivo):
    aristas = []
    with open(ruta_archivo, newline="", encoding="utf-8") as archivo:
        lector = csv.reader(archivo)
        next(lector)  # se salta el encabezado
        for fila in lector:
            aristas.append((fila[0], fila[1], int(fila[2])))
    return construir_grafo(aristas)


# Al ejecutar este archivo se guarda el grafo original en datos/.
# Uso (desde la raíz del repositorio): python -m src.models.grafo
if __name__ == "__main__":
    guardar_aristas_csv(ARISTAS_ORIGINALES, DATOS / "grafo_original.csv")
    print("Grafo original guardado en datos/grafo_original.csv")
