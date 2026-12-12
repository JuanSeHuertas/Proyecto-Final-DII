# Integrante1: PrimerNombre SegundoApellido – código1
# Integrante2: PrimerNombre SegundoApellido – código2
# Integrante3: PrimerNombre SegundoApellido – código3
# Docente: Luis Germán Toro Pareja
# Número de grupo:
# Laboratorio 5
#
# Archivo: visualizar_grafo.py
# Propósito: dibujar el grafo original con matplotlib y resaltar en rojo la
# ruta de costo mínimo que calcula nuestro Dijkstra.
#
# Uso (desde la raíz del repositorio):
#   python src/visualizar_grafo.py

import matplotlib.pyplot as plt

from dijkstra import dijkstra
from grafo import ARISTAS_ORIGINALES, grafo_original

# Posición (x, y) de cada vértice en el dibujo (parecida a la Figura 1).
POSICIONES = {
    "P": (0.0, 3.0), "A": (2.0, 4.6), "B": (2.0, 1.2), "C": (4.2, 5.3),
    "D": (4.3, 3.0), "E": (6.2, 0.9), "F": (6.2, 3.8), "V": (8.2, 2.6),
}


# Descripción de la función: dibuja el grafo con sus pesos. Si se da una
# ruta, sus aristas y vértices se pintan de rojo.
# Parámetros:
#   titulo: texto encima del dibujo.
#   ruta_archivo: nombre del .png que se va a crear.
#   ruta: lista de vértices a resaltar (vacía = no resaltar nada).
# Retorna: None (guarda la imagen).
# Ejemplo: dibujar("Grafo", "grafo.png", ["P", "B", "D", "F", "V"])
def dibujar(titulo, ruta_archivo, ruta):
    # Aristas que forman parte de la ruta, en los dos sentidos.
    aristas_ruta = []
    for i in range(len(ruta) - 1):
        aristas_ruta.append((ruta[i], ruta[i + 1]))
        aristas_ruta.append((ruta[i + 1], ruta[i]))

    plt.figure(figsize=(10, 6))
    for u, v, peso in ARISTAS_ORIGINALES:
        x1, y1 = POSICIONES[u]
        x2, y2 = POSICIONES[v]
        if (u, v) in aristas_ruta:
            plt.plot([x1, x2], [y1, y2], color="#d1495b", linewidth=4)
        else:
            plt.plot([x1, x2], [y1, y2], color="#5b6c7d", linewidth=1.5)
        plt.text((x1 + x2) / 2, (y1 + y2) / 2, str(peso), ha="center", va="center",
                 bbox=dict(facecolor="white", edgecolor="none"))

    for vertice in POSICIONES:
        x, y = POSICIONES[vertice]
        if vertice in ruta:
            color = "#f6d5d9"
        else:
            color = "#dbe9f6"
        plt.scatter(x, y, s=900, color=color, edgecolors="#2e4057", zorder=2)
        plt.text(x, y, vertice, fontsize=13, fontweight="bold",
                 ha="center", va="center", zorder=3)

    plt.title(titulo)
    plt.axis("off")
    plt.savefig(ruta_archivo, dpi=150, bbox_inches="tight")
    plt.close()


# Programa principal: dibuja el grafo solo y luego con la ruta óptima P -> V.
if __name__ == "__main__":
    dibujar("Grafo ponderado del proyecto (pesos simulados, en metros)",
            "resultados/graficas/grafo_original.png", [])
    resultado = dijkstra(grafo_original(), "P", "V")
    dibujar("Ruta de costo mínimo con Dijkstra: " + " -> ".join(resultado["ruta"])
            + " (costo " + str(resultado["costo"]) + " m)",
            "resultados/graficas/ruta_optima_P_V.png", resultado["ruta"])
    print("Imágenes guardadas en resultados/graficas/")
