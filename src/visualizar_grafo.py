# Integrante1: PrimerNombre SegundoApellido – código1
# Integrante2: PrimerNombre SegundoApellido – código2
# Integrante3: PrimerNombre SegundoApellido – código3
# Docente: Luis Germán Toro Pareja
# Número de grupo:
# Laboratorio 5
#
# Archivo: visualizar_grafo.py
# Propósito: dibujar el grafo original con matplotlib (librería de apoyo
# permitida para gráficas) y resaltar la ruta de costo mínimo que calcula
# NUESTRO Dijkstra. No se usa ninguna librería de grafos.
#
# Uso desde la raíz del repositorio:
#   python src/visualizar_grafo.py          -> grafo original + ruta P -> V
#   python src/visualizar_grafo.py A E      -> grafo original + ruta A -> E

import os
import sys

import matplotlib
matplotlib.use("Agg")  # genera imágenes sin abrir ventanas
import matplotlib.pyplot as plt

from dijkstra import dijkstra_lineal
from grafo import grafo_original, listar_aristas

# Posiciones (x, y) de cada vértice para el dibujo, parecidas a la Figura 1.
POSICIONES = {
    "P": (0.0, 3.0), "A": (2.0, 4.6), "B": (2.0, 1.2), "C": (4.2, 5.3),
    "D": (4.3, 3.0), "E": (6.2, 0.9), "F": (6.2, 3.8), "V": (8.2, 2.6),
}

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARPETA_GRAFICAS = os.path.join(RAIZ, "resultados", "graficas")


# Descripción de la función: dibuja el grafo con sus pesos y, si se indica,
# resalta en otro color las aristas de una ruta.
# Parámetros:
#   grafo: lista de adyacencia {vértice: [(vecino, peso), ...]}.
#   titulo: texto que aparece encima del dibujo.
#   ruta_archivo: ruta del .png que se va a crear.
#   ruta: (opcional) lista de vértices a resaltar, por ejemplo ["P", "B", "D"].
# Retorna: None (guarda la imagen).
# Ejemplo: dibujar_grafo(grafo_original(), "Grafo", "grafo.png")
#          -> crea grafo.png con los 8 vértices y 13 aristas
def dibujar_grafo(grafo, titulo, ruta_archivo, ruta=None):
    aristas_ruta = set()
    if ruta:
        for u, v in zip(ruta, ruta[1:]):
            aristas_ruta.add(frozenset((u, v)))

    fig, ax = plt.subplots(figsize=(10, 6))
    for u, v, peso in listar_aristas(grafo):
        (x1, y1), (x2, y2) = POSICIONES[u], POSICIONES[v]
        en_ruta = frozenset((u, v)) in aristas_ruta
        ax.plot([x1, x2], [y1, y2],
                color="#d1495b" if en_ruta else "#5b6c7d",
                linewidth=3.5 if en_ruta else 1.5, zorder=1)
        ax.text((x1 + x2) / 2, (y1 + y2) / 2, str(peso), fontsize=10,
                ha="center", va="center", zorder=3,
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none"))

    for vertice, (x, y) in POSICIONES.items():
        en_ruta = ruta is not None and vertice in ruta
        ax.scatter(x, y, s=900, zorder=2,
                   color="#f6d5d9" if en_ruta else "#dbe9f6",
                   edgecolors="#d1495b" if en_ruta else "#2e4057", linewidths=2)
        ax.text(x, y, vertice, fontsize=13, fontweight="bold",
                ha="center", va="center", zorder=4)

    ax.set_title(titulo, fontsize=13)
    ax.axis("off")
    ax.margins(0.08)
    os.makedirs(os.path.dirname(ruta_archivo), exist_ok=True)
    fig.savefig(ruta_archivo, dpi=150, bbox_inches="tight")
    plt.close(fig)


# Descripción de la función: genera el dibujo del grafo original y el de la
# ruta de costo mínimo entre el origen y el destino indicados.
# Parámetros: sys.argv (origen y destino opcionales; por defecto P y V).
# Retorna: None (crea dos imágenes en resultados/graficas/).
# Ejemplo: python src/visualizar_grafo.py
#          -> grafo_original.png y ruta_optima_P_V.png
def main():
    origen = sys.argv[1].upper() if len(sys.argv) > 1 else "P"
    destino = sys.argv[2].upper() if len(sys.argv) > 2 else "V"
    grafo = grafo_original()

    archivo_grafo = os.path.join(CARPETA_GRAFICAS, "grafo_original.png")
    dibujar_grafo(grafo, "Grafo ponderado del proyecto (pesos simulados, en metros)",
                  archivo_grafo)
    print(f"Imagen creada: {archivo_grafo}")

    resultado = dijkstra_lineal(grafo, origen, destino)
    if not resultado["alcanzable"]:
        print(f"No existe ruta de {origen} a {destino}.")
        return
    archivo_ruta = os.path.join(CARPETA_GRAFICAS, f"ruta_optima_{origen}_{destino}.png")
    titulo = (f"Ruta de costo mínimo {origen} → {destino} con Dijkstra: "
              f"{' → '.join(resultado['ruta'])} (costo {resultado['costo']} m)")
    dibujar_grafo(grafo, titulo, archivo_ruta, ruta=resultado["ruta"])
    print(f"Imagen creada: {archivo_ruta}")


if __name__ == "__main__":
    main()
