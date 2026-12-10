# Integrante1: PrimerNombre SegundoApellido – código1
# Integrante2: PrimerNombre SegundoApellido – código2
# Integrante3: PrimerNombre SegundoApellido – código3
# Docente: Luis Germán Toro Pareja
# Número de grupo:
# Laboratorio 5
#
# Archivo: dijkstra.py
# Propósito: implementación DESDE CERO del algoritmo de Dijkstra para hallar
# el camino de costo mínimo en un grafo ponderado con pesos no negativos.
# Incluye dos versiones:
#   - dijkstra_lineal: selección lineal del vértice con menor distancia, O(V^2).
#   - dijkstra_heap: cola de prioridad con heapq, O((V + E) log V).
# heapq es solo una estructura de datos de apoyo (cola de prioridad); la
# lógica del algoritmo (selección, relajación, predecesores) es propia.
#
# Uso desde consola:
#   python src/dijkstra.py            -> ruta de P a V con tabla de iteraciones
#   python src/dijkstra.py A E        -> ruta de A a E
#   python src/dijkstra.py A E heap   -> misma consulta con la versión heapq

import heapq
import math
import sys

from grafo import grafo_original

INFINITO = math.inf


# Descripción de la función: verifica que el grafo sea válido para Dijkstra.
# Dijkstra NO admite pesos negativos, porque al fijar un vértice supone que
# ninguna ruta posterior puede abaratar su distancia.
# Parámetros:
#   grafo: lista de adyacencia {vértice: [(vecino, peso), ...]}.
#   origen, destino: vértices de la consulta.
# Retorna: None. Lanza ValueError si hay pesos negativos o vértices inexistentes.
# Ejemplo: validar_entrada({"P": [("A", -5)], "A": [("P", -5)]}, "P", "A")
#          -> ValueError: Dijkstra no admite pesos negativos...
def validar_entrada(grafo, origen, destino):
    if origen not in grafo:
        raise ValueError(f"El vértice de origen '{origen}' no existe en el grafo.")
    if destino not in grafo:
        raise ValueError(f"El vértice de destino '{destino}' no existe en el grafo.")
    for u, vecinos in grafo.items():
        for v, peso in vecinos:
            if peso < 0:
                raise ValueError(
                    f"Dijkstra no admite pesos negativos: la arista {u}–{v} "
                    f"tiene peso {peso}."
                )


# Descripción de la función: reconstruye la ruta desde el origen hasta el
# destino siguiendo los predecesores hacia atrás.
# Parámetros:
#   predecesores: diccionario {vértice: predecesor o None}.
#   origen, destino: extremos de la ruta.
# Retorna: lista de vértices desde el origen hasta el destino; lista vacía si
#          el destino no es alcanzable.
# Ejemplo: reconstruir_ruta({"P": None, "B": "P", "D": "B"}, "P", "D")
#          -> ["P", "B", "D"]
def reconstruir_ruta(predecesores, origen, destino):
    ruta = []
    actual = destino
    while actual is not None:
        ruta.append(actual)
        if actual == origen:
            return list(reversed(ruta))
        actual = predecesores[actual]
    return []  # se llegó a None sin pasar por el origen: no hay ruta


# Descripción de la función: arma el diccionario de resultados que devuelven
# ambas versiones de Dijkstra (formato común para pruebas, mediciones y agente).
# Parámetros: datos calculados por el algoritmo.
# Retorna: diccionario con ruta, costo, distancias, predecesores y contadores.
# Ejemplo: ver dijkstra_lineal.
def _armar_resultado(origen, destino, distancias, predecesores,
                     orden_seleccion, relajaciones, iteraciones, version):
    alcanzable = distancias[destino] != INFINITO
    return {
        "version": version,
        "origen": origen,
        "destino": destino,
        "alcanzable": alcanzable,
        "ruta": reconstruir_ruta(predecesores, origen, destino) if alcanzable else [],
        "costo": distancias[destino] if alcanzable else None,
        "distancias": dict(distancias),
        "predecesores": dict(predecesores),
        "orden_seleccion": list(orden_seleccion),
        "nodos_extraidos": len(orden_seleccion),
        "relajaciones_exitosas": relajaciones,
        "iteraciones": iteraciones,
    }


# Descripción de la función: Dijkstra con selección LINEAL. En cada iteración
# recorre todos los vértices no fijados para escoger el de menor distancia
# provisional; luego relaja sus aristas. Se detiene cuando el destino queda
# fijado (paso 6 de la solución manual) o cuando no quedan vértices alcanzables.
# Parámetros:
#   grafo: lista de adyacencia {vértice: [(vecino, peso), ...]} con pesos >= 0.
#   origen: vértice de partida.
#   destino: vértice de llegada.
#   registrar_iteraciones: si es True guarda una foto de distancias y
#                          predecesores en cada iteración (para la tabla).
# Retorna: diccionario con las claves
#   ruta, costo, alcanzable, distancias, predecesores, orden_seleccion,
#   nodos_extraidos, relajaciones_exitosas, iteraciones.
# Ejemplo: dijkstra_lineal(grafo_original(), "P", "V")
#          -> ruta = ["P", "B", "D", "F", "V"], costo = 1310
def dijkstra_lineal(grafo, origen, destino, registrar_iteraciones=True):
    validar_entrada(grafo, origen, destino)

    # Paso 2: distancia del origen en 0 y las demás en infinito.
    distancias = {v: INFINITO for v in grafo}
    predecesores = {v: None for v in grafo}
    distancias[origen] = 0
    fijados = set()
    orden_seleccion = []
    relajaciones = 0
    iteraciones = []

    while len(fijados) < len(grafo):
        # Paso 3: escoger el vértice no fijado con menor distancia (lineal).
        actual = None
        for v in grafo:
            if v not in fijados and (actual is None or distancias[v] < distancias[actual]):
                actual = v
        if distancias[actual] == INFINITO:
            break  # los vértices restantes son inalcanzables

        fijados.add(actual)
        orden_seleccion.append(actual)

        # Paso 4 y 5: relajar aristas y registrar predecesores.
        mejoras = []
        for vecino, peso in grafo[actual]:
            if vecino in fijados:
                continue
            nueva = distancias[actual] + peso
            if nueva < distancias[vecino]:
                distancias[vecino] = nueva
                predecesores[vecino] = actual
                relajaciones += 1
                mejoras.append((vecino, nueva))

        if registrar_iteraciones:
            iteraciones.append({
                "iteracion": len(orden_seleccion),
                "fijado": actual,
                "distancia_fijado": distancias[actual],
                "mejoras": mejoras,
                "distancias": dict(distancias),
                "predecesores": dict(predecesores),
                "fijados": list(orden_seleccion),
            })

        # Paso 6: detenerse cuando el destino queda fijado.
        if actual == destino:
            break

    return _armar_resultado(origen, destino, distancias, predecesores,
                            orden_seleccion, relajaciones, iteraciones, "lineal")


# Descripción de la función: Dijkstra con cola de prioridad (heapq). En lugar
# de recorrer todos los vértices, saca del montículo el de menor distancia.
# Las entradas viejas del montículo (distancias ya mejoradas) se descartan.
# Parámetros: los mismos de dijkstra_lineal.
# Retorna: el mismo diccionario de dijkstra_lineal (version = "heap").
# Ejemplo: dijkstra_heap(grafo_original(), "P", "V")["costo"] -> 1310
def dijkstra_heap(grafo, origen, destino, registrar_iteraciones=True):
    validar_entrada(grafo, origen, destino)

    distancias = {v: INFINITO for v in grafo}
    predecesores = {v: None for v in grafo}
    distancias[origen] = 0
    fijados = set()
    orden_seleccion = []
    relajaciones = 0
    iteraciones = []
    cola = [(0, origen)]

    while cola:
        distancia_actual, actual = heapq.heappop(cola)
        if actual in fijados or distancia_actual > distancias[actual]:
            continue  # entrada vieja: ese vértice ya se fijó con menor distancia

        fijados.add(actual)
        orden_seleccion.append(actual)

        mejoras = []
        for vecino, peso in grafo[actual]:
            if vecino in fijados:
                continue
            nueva = distancia_actual + peso
            if nueva < distancias[vecino]:
                distancias[vecino] = nueva
                predecesores[vecino] = actual
                relajaciones += 1
                mejoras.append((vecino, nueva))
                heapq.heappush(cola, (nueva, vecino))

        if registrar_iteraciones:
            iteraciones.append({
                "iteracion": len(orden_seleccion),
                "fijado": actual,
                "distancia_fijado": distancia_actual,
                "mejoras": mejoras,
                "distancias": dict(distancias),
                "predecesores": dict(predecesores),
                "fijados": list(orden_seleccion),
            })

        if actual == destino:
            break

    return _armar_resultado(origen, destino, distancias, predecesores,
                            orden_seleccion, relajaciones, iteraciones, "heap")


# Descripción de la función: convierte una distancia en texto para la tabla
# (infinito se muestra como "∞").
# Parámetros:
#   distancia: número o math.inf.
# Retorna: cadena de texto.
# Ejemplo: _texto_distancia(math.inf) -> "∞"
def _texto_distancia(distancia):
    return "∞" if distancia == INFINITO else str(distancia)


# Descripción de la función: imprime la tabla de iteraciones de Dijkstra.
# Cada celda muestra "distancia(predecesor)"; un asterisco (*) indica que el
# vértice ya quedó fijado como definitivo.
# Parámetros:
#   resultado: diccionario devuelto por dijkstra_lineal o dijkstra_heap.
# Retorna: None (solo imprime en consola).
# Ejemplo: imprimir_tabla_iteraciones(dijkstra_lineal(g, "P", "V"))
#          -> imprime 8 filas, una por iteración
def imprimir_tabla_iteraciones(resultado):
    if not resultado["iteraciones"]:
        print("(No se registraron iteraciones.)")
        return
    vertices = list(resultado["distancias"].keys())
    ancho = 11
    encabezado = "Iter | Fijado | " + " | ".join(v.center(ancho) for v in vertices)
    print(encabezado)
    print("-" * len(encabezado))
    for fila in resultado["iteraciones"]:
        celdas = []
        for v in vertices:
            d = fila["distancias"][v]
            pred = fila["predecesores"][v]
            texto = _texto_distancia(d) if pred is None else f"{_texto_distancia(d)}({pred})"
            if v in fila["fijados"]:
                texto += "*"
            celdas.append(texto.center(ancho))
        print(f"{fila['iteracion']:>4} | {fila['fijado']:^6} | " + " | ".join(celdas))


# Descripción de la función: imprime un resumen legible del resultado.
# Parámetros:
#   resultado: diccionario devuelto por dijkstra_lineal o dijkstra_heap.
# Retorna: None (solo imprime en consola).
# Ejemplo: imprimir_resumen(dijkstra_lineal(g, "P", "V"))
#          -> "Ruta: P -> B -> D -> F -> V | Costo: 1310 m"
def imprimir_resumen(resultado):
    print(f"\nVersión: {resultado['version']}")
    print(f"Consulta: {resultado['origen']} -> {resultado['destino']}")
    if resultado["alcanzable"]:
        print(f"Ruta: {' -> '.join(resultado['ruta'])}")
        print(f"Costo total: {resultado['costo']} m")
    else:
        print("No existe ruta: el destino es inalcanzable desde el origen.")
    print(f"Orden de selección: {', '.join(resultado['orden_seleccion'])}")
    print(f"Nodos extraídos/seleccionados: {resultado['nodos_extraidos']}")
    print(f"Relajaciones exitosas: {resultado['relajaciones_exitosas']}")
    print("Distancias finales conocidas:",
          {v: _texto_distancia(d) for v, d in resultado["distancias"].items()})
    print("Predecesores:", resultado["predecesores"])


# Descripción de la función: punto de entrada por consola. Lee origen,
# destino y versión opcional de los argumentos; por defecto resuelve P -> V.
# Parámetros: sys.argv (origen, destino, versión "lineal" o "heap").
# Retorna: None.
# Ejemplo: python src/dijkstra.py P V -> imprime tabla y resumen de P a V
def main():
    origen = sys.argv[1].upper() if len(sys.argv) > 1 else "P"
    destino = sys.argv[2].upper() if len(sys.argv) > 2 else "V"
    version = sys.argv[3].lower() if len(sys.argv) > 3 else "lineal"
    algoritmo = dijkstra_heap if version == "heap" else dijkstra_lineal

    grafo = grafo_original()
    try:
        resultado = algoritmo(grafo, origen, destino)
    except ValueError as error:
        print(f"Error: {error}")
        return
    imprimir_tabla_iteraciones(resultado)
    imprimir_resumen(resultado)


if __name__ == "__main__":
    main()
