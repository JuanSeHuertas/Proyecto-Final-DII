# Integrante 1: Juan Sebastián Huertas Montoya – 2459505
# Integrante 2: Juan Esteban Herrera Jaramillo – 2569084
# Integrante 3: Juan José Cardona Rodríguez – 2569066
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5
#
# Archivo: generador_grafos.py
# Propósito: generar los grafos de prueba de 50, 100 y 500 vértices que pide
# el enunciado. Todos son no dirigidos, CONEXOS y con pesos POSITIVOS.
# Se usa una semilla fija para que siempre salgan los mismos grafos.
#
# Uso (desde la raíz del repositorio):
#   python -m src.models.generador_grafos  -> crea datos/grafos_experimentales/grafo_N.csv

import random

from src.models.grafo import guardar_aristas_csv
from src.rutas import DATOS

TAMANIOS = [50, 100, 500]   # número de vértices de cada grafo de prueba
ARISTAS_POR_VERTICE = 3     # cada grafo tiene 3 veces más aristas que vértices
PESO_MINIMO = 50
PESO_MAXIMO = 1000
SEMILLA = 2026


# Descripción de la función: genera un grafo conexo con pesos positivos.
#   Paso 1: cada vértice nuevo se une con uno anterior escogido al azar.
#           Así ningún vértice queda aislado y el grafo es CONEXO.
#   Paso 2: se agregan aristas al azar (sin repetir) hasta completar.
# Parámetros:
#   num_vertices: cantidad de vértices (se llaman "0", "1", ..., "n-1").
#   num_aristas: cantidad total de aristas (debe ser al menos n-1).
# Retorna: lista de aristas [(u, v, peso), ...].
# Ejemplo: generar_aristas(4, 5) -> 5 aristas que conectan los vértices 0 a 3
def generar_aristas(num_vertices, num_aristas):
    aristas = []
    usadas = []   # parejas que ya tienen arista, para no repetir

    # Paso 1: árbol que conecta todos los vértices.
    for i in range(1, num_vertices):
        u = str(i)
        v = str(random.randint(0, i - 1))
        aristas.append((u, v, random.randint(PESO_MINIMO, PESO_MAXIMO)))
        usadas.append((u, v))
        usadas.append((v, u))

    # Paso 2: aristas extra al azar.
    while len(aristas) < num_aristas:
        u = str(random.randint(0, num_vertices - 1))
        v = str(random.randint(0, num_vertices - 1))
        if u != v and (u, v) not in usadas:
            aristas.append((u, v, random.randint(PESO_MINIMO, PESO_MAXIMO)))
            usadas.append((u, v))
            usadas.append((v, u))
    return aristas


# Descripción de la función: calcula la densidad de un grafo no dirigido:
# aristas que tiene / aristas posibles.
# Parámetros:
#   num_vertices: n.
#   num_aristas: m.
# Retorna: número entre 0 y 1.
# Ejemplo: densidad(8, 13) -> 0.4643   (13 de 28 aristas posibles)
def densidad(num_vertices, num_aristas):
    posibles = num_vertices * (num_vertices - 1) / 2
    return round(num_aristas / posibles, 4)


# Programa principal: genera y guarda los tres grafos de prueba.
if __name__ == "__main__":
    random.seed(SEMILLA)
    for n in TAMANIOS:
        m = n * ARISTAS_POR_VERTICE
        aristas = generar_aristas(n, m)
        archivo = DATOS / "grafos_experimentales" / ("grafo_" + str(n) + ".csv")
        guardar_aristas_csv(aristas, archivo)
        print("Grafo de", n, "vértices y", m, "aristas (densidad",
              densidad(n, m), ") guardado en", archivo)
