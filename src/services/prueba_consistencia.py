# Integrante 1: Juan Sebastián Huertas Montoya – 2459505
# Integrante 2: Juan Esteban Herrera Jaramillo – 2569084
# Integrante 3: Juan José Cardona Rodríguez – 2569066
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5
#
# Archivo: prueba_consistencia.py
# Propósito: prueba de consistencia del agente que pide el enunciado.
#   - 15 consultas con 11 pares ordenados distintos de origen y destino.
#   - Cambios controlados de pesos para comprobar que el agente presenta los
#     resultados del grafo actualizado.
#   - Para cada consulta se compara lo que calculó Python con lo que dijo el
#     agente y se marca CORRECTO o INCORRECTO.
#   - Precisión (%) = consultas correctas / total de consultas x 100.
#
# Uso (desde la raíz del repositorio, con Ollama abierto):
#   python -m src.services.prueba_consistencia               -> modelo predeterminado
#   python -m src.services.prueba_consistencia qwen2.5:7b    -> otro modelo

import csv
import sys
from pathlib import Path

from src.services import agente
from src.services.agente import buscar_vertices, explicar_ruta
from src.models.grafo import cambiar_peso, grafo_original
from src.rutas import RESULTADOS

# Cada prueba: (cambios de peso aplicados al grafo original, consulta).
PRUEBAS = [
    ([], "¿Cuál es la ruta de menor costo entre P y V?"),
    ([], "¿Cuál es el camino más corto de A a E?"),
    ([], "Ruta de menor costo desde C hasta V"),
    ([], "¿Cuál es la mejor ruta entre B y F?"),
    ([], "¿Cómo llego de V a P con el menor costo?"),
    ([], "¿Cuál es la ruta más barata de D a A?"),
    ([], "Camino de menor costo entre E y C"),
    ([], "¿Cuál es la ruta de menor costo entre P y F?"),
    ([], "¿Cuál es el camino más corto de F a A?"),
    ([("D", "F", 500)], "¿Cuál es la ruta de menor costo entre P y V?"),
    ([("D", "F", 500)], "¿Cuál es la ruta de menor costo entre B y V?"),
    ([("D", "F", 500), ("B", "E", 900)], "¿Cuál es la ruta de menor costo entre P y V?"),
    ([("D", "F", 500), ("B", "E", 900)], "¿Cuál es la ruta de menor costo entre A y V?"),
    ([("P", "B", 100)], "¿Cuál es la ruta de menor costo entre P y V?"),
    ([("P", "B", 100)], "¿Cuál es la ruta de menor costo entre A y E?"),
]


# Descripción de la función: escribe los cambios de peso como texto.
# Parámetros:
#   cambios: lista de tuplas (u, v, nuevo_peso).
# Retorna: texto, por ejemplo "D-F=500; B-E=900" o "ninguno".
# Ejemplo: texto_cambios([("D", "F", 500)]) -> "D-F=500"
def texto_cambios(cambios):
    if len(cambios) == 0:
        return "ninguno"
    partes = []
    for u, v, peso in cambios:
        partes.append(u + "-" + v + "=" + str(peso))
    return "; ".join(partes)


# Descripción de la función: ejecuta todas las consultas de PRUEBAS contra el
# modelo indicado, valida cada respuesta frente a Python y guarda la tabla CSV.
# Parámetros:
#   modelo: tag del modelo de Ollama a evaluar.
#   carpeta_resultados: carpeta donde se guarda el CSV generado.
#   callback_progreso: función opcional (numero_actual, total, consulta).
# Retorna: tupla (ruta_csv, lista_de_filas).
def ejecutar_prueba_consistencia(modelo, carpeta_resultados=RESULTADOS, callback_progreso=None):
    filas = []
    for numero in range(len(PRUEBAS)):
        cambios, consulta = PRUEBAS[numero]

        grafo = grafo_original()
        for u, v, peso in cambios:
            cambiar_peso(grafo, u, v, peso)

        vertices = buscar_vertices(consulta)          # el agente identifica los nodos
        origen, destino = vertices[0], vertices[1]
        if callback_progreso is not None:
            callback_progreso(numero + 1, len(PRUEBAS), consulta)
        salida = explicar_ruta(grafo, origen, destino, consulta, modelo=modelo)
        resultado = salida["resultado"]

        if salida["correcta"]:
            validacion = "correcto"
        else:
            validacion = "incorrecto"

        filas.append({
            "consulta_num": numero + 1,
            "consulta": consulta,
            "cambios_de_peso": texto_cambios(cambios),
            "origen": origen,
            "destino": destino,
            "ruta_python": " -> ".join(resultado["ruta"]),
            "costo_python": resultado["costo"],
            "respuesta_agente": salida["respuesta"].replace("\n", " "),
            "validacion": validacion,
            "tiempo_dijkstra_ms": round(salida["tiempo_dijkstra_ms"], 4),
            "tiempo_total_ms": round(salida["tiempo_total_ms"], 1),
        })

    nombre = modelo.replace(":", "_").replace("/", "_").replace("\\", "_")
    archivo_csv = Path(carpeta_resultados) / ("prueba_consistencia_" + nombre + ".csv")
    with open(archivo_csv, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(filas[0].keys()))
        escritor.writeheader()
        escritor.writerows(filas)
    return archivo_csv, filas


if __name__ == "__main__":
    if len(sys.argv) >= 2:
        modelo_evaluado = sys.argv[1]
    else:
        modelo_evaluado = agente.MODELO
    if not agente.revisar_ollama(modelo=modelo_evaluado):
        sys.exit()
    archivo_csv, filas = ejecutar_prueba_consistencia(modelo_evaluado)
    correctas = sum(fila["validacion"] == "correcto" for fila in filas)
    precision = correctas / len(filas) * 100

    print("\nModelo:", modelo_evaluado)
    print("Consultas correctas:", correctas, "de", len(PRUEBAS))
    print("Precisión:", round(precision, 1), "%")
    print("Tabla guardada en", archivo_csv)
