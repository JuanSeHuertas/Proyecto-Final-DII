# Integrante1: PrimerNombre SegundoApellido – código1
# Integrante2: PrimerNombre SegundoApellido – código2
# Integrante3: PrimerNombre SegundoApellido – código3
# Docente: Luis Germán Toro Pareja
# Número de grupo:
# Laboratorio 5
#
# Archivo: grafo.py
# Propósito: definir el grafo académico del proyecto (campus Príncipe -> Villa
# Campestre) y funciones auxiliares para construir y modificar grafos
# representados como listas de adyacencia.

import json
import os

# Aristas del grafo original (Tabla de aristas y pesos del enunciado).
# Cada tupla es (vértice_1, vértice_2, peso en metros simulados).
# El grafo es NO dirigido: cada arista se puede recorrer en ambos sentidos.
ARISTAS_ORIGINALES = [
    ("P", "A", 350), ("P", "B", 520),
    ("A", "C", 400), ("A", "D", 600),
    ("B", "D", 220), ("B", "E", 500),
    ("C", "D", 250), ("C", "F", 450),
    ("D", "F", 180), ("D", "E", 300),
    ("E", "F", 250), ("E", "V", 350),
    ("F", "V", 390),
]

# Significado de cada nodo dentro del ejercicio.
SIGNIFICADO_NODOS = {
    "P": "Campus Príncipe (origen)",
    "A": "Punto intermedio A (abstracto)",
    "B": "Punto intermedio B (abstracto)",
    "C": "Punto intermedio C (abstracto)",
    "D": "Punto intermedio D (abstracto)",
    "E": "Punto intermedio E (abstracto)",
    "F": "Punto intermedio F (abstracto)",
    "V": "Campus Villa Campestre (destino)",
}


# Descripción de la función: construye un grafo no dirigido como lista de
# adyacencia a partir de una lista de aristas con peso.
# Parámetros:
#   aristas: lista de tuplas (u, v, peso).
#   vertices: (opcional) lista de vértices extra, útil para incluir nodos
#             aislados que no aparecen en ninguna arista.
# Retorna: diccionario {vértice: [(vecino, peso), ...]}.
# Ejemplo: construir_grafo([("P", "A", 350)])
#          -> {"P": [("A", 350)], "A": [("P", 350)]}
def construir_grafo(aristas, vertices=None):
    grafo = {}
    for vertice in (vertices or []):
        grafo.setdefault(vertice, [])
    for u, v, peso in aristas:
        grafo.setdefault(u, []).append((v, peso))
        grafo.setdefault(v, []).append((u, peso))
    return grafo


# Descripción de la función: devuelve una copia nueva del grafo original del
# proyecto (8 vértices, 13 aristas) como lista de adyacencia.
# Parámetros: ninguno.
# Retorna: diccionario {vértice: [(vecino, peso), ...]}.
# Ejemplo: grafo_original()["P"] -> [("A", 350), ("B", 520)]
def grafo_original():
    return construir_grafo(ARISTAS_ORIGINALES)


# Descripción de la función: cambia el peso de la arista u–v en ambos
# sentidos (el grafo es no dirigido). Sirve para las pruebas de cambios
# controlados de pesos que pide el enunciado.
# Parámetros:
#   grafo: lista de adyacencia que se va a modificar.
#   u, v: extremos de la arista.
#   nuevo_peso: número con el peso nuevo.
# Retorna: None. Lanza ValueError si la arista no existe.
# Ejemplo: cambiar_peso(g, "D", "F", 500) -> la arista D–F pasa de 180 a 500
def cambiar_peso(grafo, u, v, nuevo_peso):
    encontrada = False
    for a, b in ((u, v), (v, u)):
        vecinos = grafo.get(a, [])
        for i, (vecino, _) in enumerate(vecinos):
            if vecino == b:
                vecinos[i] = (vecino, nuevo_peso)
                encontrada = True
    if not encontrada:
        raise ValueError(f"La arista {u}–{v} no existe en el grafo.")


# Descripción de la función: lista las aristas del grafo sin repetirlas
# (cada arista no dirigida aparece una sola vez).
# Parámetros:
#   grafo: lista de adyacencia.
# Retorna: lista de tuplas (u, v, peso).
# Ejemplo: listar_aristas(construir_grafo([("P", "A", 350)])) -> [("P", "A", 350)]
def listar_aristas(grafo):
    vistas = set()
    aristas = []
    for u, vecinos in grafo.items():
        for v, peso in vecinos:
            clave = tuple(sorted((u, v)))
            if clave not in vistas:
                vistas.add(clave)
                aristas.append((u, v, peso))
    return aristas


# Descripción de la función: guarda un grafo en un archivo JSON como lista de
# aristas, junto con una descripción y datos básicos (vértices, aristas).
# Sirve para entregar el grafo original y los grafos experimentales.
# Parámetros:
#   grafo: lista de adyacencia.
#   ruta_archivo: ruta del archivo .json que se va a crear.
#   descripcion: texto corto que explica de dónde sale el grafo.
#   extra: (opcional) diccionario con datos adicionales (semilla, densidad...).
# Retorna: None (crea el archivo).
# Ejemplo: guardar_grafo_json(grafo_original(), "datos/grafo_original.json",
#                             "Grafo académico del enunciado")
def guardar_grafo_json(grafo, ruta_archivo, descripcion, extra=None):
    aristas = listar_aristas(grafo)
    contenido = {
        "descripcion": descripcion,
        "dirigido": False,
        "unidad_pesos": "metros simulados",
        "num_vertices": len(grafo),
        "num_aristas": len(aristas),
        "vertices": list(grafo.keys()),
        "aristas": [{"u": u, "v": v, "peso": peso} for u, v, peso in aristas],
    }
    if extra:
        contenido.update(extra)
    carpeta = os.path.dirname(ruta_archivo)
    if carpeta:
        os.makedirs(carpeta, exist_ok=True)
    with open(ruta_archivo, "w", encoding="utf-8") as archivo:
        json.dump(contenido, archivo, ensure_ascii=False, indent=2)


# Descripción de la función: carga un grafo guardado con guardar_grafo_json y
# lo devuelve como lista de adyacencia.
# Parámetros:
#   ruta_archivo: ruta del archivo .json.
# Retorna: diccionario {vértice: [(vecino, peso), ...]}.
# Ejemplo: cargar_grafo_json("datos/grafo_original.json")["P"]
#          -> [("A", 350), ("B", 520)]
def cargar_grafo_json(ruta_archivo):
    with open(ruta_archivo, "r", encoding="utf-8") as archivo:
        contenido = json.load(archivo)
    aristas = [(a["u"], a["v"], a["peso"]) for a in contenido["aristas"]]
    return construir_grafo(aristas, vertices=contenido.get("vertices"))


# Descripción de la función: al ejecutar este archivo directamente, guarda el
# grafo original del proyecto en datos/grafo_original.json.
# Parámetros: ninguno.
# Retorna: None.
# Ejemplo: python src/grafo.py -> crea datos/grafo_original.json
def main():
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ruta = os.path.join(raiz, "datos", "grafo_original.json")
    guardar_grafo_json(
        grafo_original(), ruta,
        "Grafo académico del enunciado: campus Príncipe (P) a Villa Campestre (V). "
        "Pesos simulados.",
        extra={"significado_nodos": SIGNIFICADO_NODOS},
    )
    print(f"Grafo original guardado en {ruta}")


if __name__ == "__main__":
    main()
