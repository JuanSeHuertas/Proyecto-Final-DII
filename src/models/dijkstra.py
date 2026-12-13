# Integrante 1: Juan Sebastián Huertas Montoya – 2459505
# Integrante 2: Juan Esteban Herrera Jaramillo – 2569084
# Integrante 3: Juan José Cardona Rodríguez – 2569066
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5
#
# Archivo: dijkstra.py
# Propósito: algoritmo de Dijkstra implementado DESDE CERO para encontrar el
# camino de costo mínimo en un grafo con pesos no negativos.
# Tiene dos versiones (el enunciado sugiere comparar ambas):
#   - dijkstra:      selección lineal, igual al pseudocódigo de clase. O(n^2)
#   - dijkstra_heap: usa una cola de prioridad (heapq) para escoger más
#                    rápido el vértice con menor distancia.
# heapq solo es una estructura de datos de apoyo; el algoritmo es propio.
#
# Uso (desde la raíz del repositorio):
#   python -m src.models.dijkstra        -> resuelve P -> V mostrando cada iteración
#   python -m src.models.dijkstra A E    -> resuelve A -> E

import heapq
import sys

from src.models.grafo import grafo_original

INFINITO = float("inf")


# Descripción de la función: convierte una distancia en texto; infinito se
# muestra con el símbolo ∞.
# Parámetros:
#   distancia: número o INFINITO.
# Retorna: texto.
# Ejemplo: texto_distancia(INFINITO) -> "∞"
def texto_distancia(distancia):
    if distancia == INFINITO:
        return "∞"
    return str(distancia)


# Descripción de la función: revisa que los datos sirvan para Dijkstra.
# Dijkstra NO admite pesos negativos: cuando fija un vértice supone que
# ningún camino posterior puede salir más barato.
# Parámetros:
#   grafo: lista de adyacencia {vértice: [(vecino, peso), ...]}.
#   origen, destino: vértices de la consulta.
# Retorna: None. Lanza ValueError si hay un problema.
# Ejemplo: validar(grafo_original(), "P", "Z") -> ValueError (Z no existe)
def validar(grafo, origen, destino):
    if origen not in grafo:
        raise ValueError("El origen " + str(origen) + " no existe en el grafo.")
    if destino not in grafo:
        raise ValueError("El destino " + str(destino) + " no existe en el grafo.")
    for u in grafo:
        for v, peso in grafo[u]:
            if peso < 0:
                raise ValueError("Dijkstra no admite pesos negativos: la arista "
                                 + u + "-" + v + " tiene peso " + str(peso) + ".")


# Descripción de la función: reconstruye la ruta siguiendo los predecesores
# desde el destino hacia atrás y luego la invierte.
# Parámetros:
#   predecesores: diccionario {vértice: vértice anterior en la ruta}.
#   origen, destino: extremos de la ruta.
# Retorna: lista de vértices desde el origen hasta el destino.
# Ejemplo: reconstruir_ruta({"P": None, "B": "P", "D": "B"}, "P", "D")
#          -> ["P", "B", "D"]
def reconstruir_ruta(predecesores, origen, destino):
    ruta = [destino]
    actual = destino
    while actual != origen:
        actual = predecesores[actual]
        ruta.append(actual)
    ruta.reverse()
    return ruta


# Descripción de la función: arma el resultado que devuelven las dos
# versiones de Dijkstra (así las dos entregan lo mismo).
# Parámetros: datos calculados por el algoritmo.
# Retorna: diccionario con ruta, costo, distancias, predecesores y contadores.
# Ejemplo: ver dijkstra().
def armar_resultado(origen, destino, distancias, predecesores, orden, relajaciones):
    if distancias[destino] == INFINITO:
        ruta = []        # no existe ruta
        costo = None
    else:
        ruta = reconstruir_ruta(predecesores, origen, destino)
        costo = distancias[destino]
    return {
        "origen": origen,
        "destino": destino,
        "ruta": ruta,
        "costo": costo,
        "distancias": distancias,
        "predecesores": predecesores,
        "orden_seleccion": orden,
        "nodos_extraidos": len(orden),
        "relajaciones_exitosas": relajaciones,
    }


# Descripción de la función: Dijkstra con SELECCIÓN LINEAL (pseudocódigo de
# clase). En cada iteración busca, entre los vértices que aún no están en S,
# el de menor distancia; lo agrega a S y relaja las aristas hacia sus vecinos.
# Termina cuando el destino entra a S.
# Parámetros:
#   grafo: lista de adyacencia con pesos >= 0.
#   origen: vértice de partida.
#   destino: vértice de llegada.
#   mostrar_pasos: si es True imprime cada iteración (para comparar con la
#                  tabla hecha a mano). En las mediciones de tiempo va False.
# Retorna: diccionario con "ruta", "costo", "distancias", "predecesores",
#          "orden_seleccion", "nodos_extraidos" y "relajaciones_exitosas".
#          Si el destino es inalcanzable: ruta = [] y costo = None.
# Ejemplo: dijkstra(grafo_original(), "P", "V")
#          -> ruta = ["P", "B", "D", "F", "V"], costo = 1310
def dijkstra(grafo, origen, destino, mostrar_pasos=False):
    validar(grafo, origen, destino)

    # 1. Todas las distancias empiezan en infinito, menos la del origen.
    distancias = {}
    predecesores = {}
    for vertice in grafo:
        distancias[vertice] = INFINITO
        predecesores[vertice] = None
    distancias[origen] = 0

    S = set()            # vértices fijados (distancia definitiva)
    orden = []           # orden en que se fijaron
    relajaciones = 0     # cuántas veces se mejoró una distancia

    # 2. Repetir mientras el destino no esté en S.
    while destino not in S:
        # 2.1 Buscar el vértice fuera de S con la menor distancia.
        actual = None
        for vertice in grafo:
            if vertice not in S:
                if actual is None or distancias[vertice] < distancias[actual]:
                    actual = vertice

        # Si la menor distancia es infinito, lo que queda no es alcanzable.
        if distancias[actual] == INFINITO:
            break

        # 2.2 Fijar el vértice.
        S.add(actual)
        orden.append(actual)
        if mostrar_pasos:
            print("Iteración", len(orden), ": se fija", actual,
                  "con distancia", distancias[actual])

        # 2.3 Relajar: ¿pasar por 'actual' mejora la distancia de un vecino?
        for vecino, peso in grafo[actual]:
            if vecino not in S:
                nueva_distancia = distancias[actual] + peso
                if nueva_distancia < distancias[vecino]:
                    if mostrar_pasos:
                        print("     ", vecino, ":", texto_distancia(distancias[vecino]), "->",
                              nueva_distancia, "(viniendo de", actual + ")")
                    distancias[vecino] = nueva_distancia
                    predecesores[vecino] = actual
                    relajaciones = relajaciones + 1

    return armar_resultado(origen, destino, distancias, predecesores, orden, relajaciones)


# Descripción de la función: Dijkstra con COLA DE PRIORIDAD (heapq). Hace lo
# mismo que dijkstra(), pero en vez de recorrer todos los vértices para
# encontrar el menor, los guarda en una cola que siempre entrega primero el
# de menor distancia. Si un vértice sale de la cola y ya estaba en S, se ignora.
# Parámetros: los mismos de dijkstra() (sin mostrar_pasos).
# Retorna: el mismo diccionario de dijkstra().
# Ejemplo: dijkstra_heap(grafo_original(), "P", "V")["costo"] -> 1310
def dijkstra_heap(grafo, origen, destino):
    validar(grafo, origen, destino)

    distancias = {}
    predecesores = {}
    for vertice in grafo:
        distancias[vertice] = INFINITO
        predecesores[vertice] = None
    distancias[origen] = 0

    S = set()
    orden = []
    relajaciones = 0
    cola = [(0, origen)]          # parejas (distancia, vértice)

    while len(cola) > 0 and destino not in S:
        distancia_actual, actual = heapq.heappop(cola)   # el de menor distancia
        if actual in S:
            continue                                     # ya estaba fijado
        S.add(actual)
        orden.append(actual)

        for vecino, peso in grafo[actual]:
            if vecino not in S:
                nueva_distancia = distancia_actual + peso
                if nueva_distancia < distancias[vecino]:
                    distancias[vecino] = nueva_distancia
                    predecesores[vecino] = actual
                    relajaciones = relajaciones + 1
                    heapq.heappush(cola, (nueva_distancia, vecino))

    return armar_resultado(origen, destino, distancias, predecesores, orden, relajaciones)


# Descripción de la función: imprime el resultado de Dijkstra de forma clara.
# Parámetros:
#   resultado: diccionario devuelto por dijkstra() o dijkstra_heap().
# Retorna: None (solo imprime).
# Ejemplo: imprimir_resultado(dijkstra(g, "P", "V"))
#          -> "Ruta: P -> B -> D -> F -> V" ... "Costo total: 1310 m"
def imprimir_resultado(resultado):
    print()
    print("Consulta:", resultado["origen"], "->", resultado["destino"])
    if resultado["costo"] is None:
        print("No existe ruta: el destino no es alcanzable desde el origen.")
    else:
        print("Ruta:", " -> ".join(resultado["ruta"]))
        print("Costo total:", resultado["costo"], "m")
    print("Orden de selección:", ", ".join(resultado["orden_seleccion"]))
    print("Nodos extraídos/seleccionados:", resultado["nodos_extraidos"])
    print("Relajaciones exitosas:", resultado["relajaciones_exitosas"])
    print("Distancias al finalizar (definitivas en S / provisionales fuera de S):")
    fijados = set(resultado["orden_seleccion"])
    for vertice in resultado["distancias"]:
        valor = resultado["distancias"][vertice]
        distancia = texto_distancia(valor)
        if vertice not in fijados and valor != INFINITO:
            distancia = distancia + " (provisional)"
        print("   ", vertice, "=", distancia, "  predecesor:", resultado["predecesores"][vertice])


# Programa principal: lee origen y destino (por defecto P y V), ejecuta
# Dijkstra mostrando las iteraciones e imprime el resultado.
if __name__ == "__main__":
    origen = "P"
    destino = "V"
    if len(sys.argv) >= 3:
        origen = sys.argv[1].upper()
        destino = sys.argv[2].upper()
    try:
        resultado = dijkstra(grafo_original(), origen, destino, mostrar_pasos=True)
        imprimir_resultado(resultado)
    except ValueError as error:
        print("Error:", error)
