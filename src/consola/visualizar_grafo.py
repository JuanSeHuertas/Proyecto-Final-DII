# Integrante 1: Juan Sebastián Huertas Montoya – 2459505
# Integrante 2: Juan Esteban Herrera Jaramillo – 2569084
# Integrante 3: Juan José Cardona Rodríguez – 2569066
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5
#
# Archivo: visualizar_grafo.py
# Propósito: dibujar el grafo original con matplotlib y resaltar en rojo la
# ruta de costo mínimo que calcula nuestro Dijkstra.
#
# Uso (desde la raíz del repositorio):
#   python -m src.consola.visualizar_grafo

from src.models.dijkstra import dijkstra
from src.models.grafo import grafo_original
from src.rutas import RESULTADOS
from src.ui.models.app_state_model import AppStateModel
from src.ui.models.dijkstra_model import DijkstraModel


# Descripción de la función: dibuja el grafo con sus pesos. Si se da una
# ruta, sus aristas y vértices se pintan de rojo.
# Parámetros:
#   titulo: texto encima del dibujo.
#   ruta_archivo: nombre del .png que se va a crear.
#   ruta: lista de vértices a resaltar (vacía = no resaltar nada).
# Retorna: None (guarda la imagen).
# Ejemplo: dibujar("Grafo", "grafo.png", ["P", "B", "D", "F", "V"])
def dibujar(titulo, ruta_archivo, ruta):
    DijkstraModel(AppStateModel()).exportar_png(str(ruta_archivo), ruta=ruta, titulo=titulo)


# Programa principal: dibuja el grafo solo y luego con la ruta óptima P -> V.
if __name__ == "__main__":
    dibujar("Grafo ponderado del proyecto (pesos simulados, en metros)",
            RESULTADOS / "graficas" / "grafo_original.png", [])
    resultado = dijkstra(grafo_original(), "P", "V")
    dibujar("Ruta de costo mínimo con Dijkstra: " + " -> ".join(resultado["ruta"])
            + " (costo " + str(resultado["costo"]) + " m)",
            RESULTADOS / "graficas" / "ruta_optima_P_V.png", resultado["ruta"])
    print("Imágenes guardadas en resultados/graficas/")
