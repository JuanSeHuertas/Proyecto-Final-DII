# Integrante1: PrimerNombre SegundoApellido – código1
# Integrante2: PrimerNombre SegundoApellido – código2
# Integrante3: PrimerNombre SegundoApellido – código3
# Docente: Luis Germán Toro Pareja
# Número de grupo:
# Laboratorio 5
#
# Archivo: prueba_consistencia.py
# Propósito: prueba de consistencia del agente que pide el enunciado.
#   - 13 consultas con distintos pares de origen y destino.
#   - Cambios controlados de pesos para comprobar que el agente presenta los
#     resultados del grafo actualizado.
#   - Para cada consulta se compara lo que calculó Python con lo que dijo el
#     agente y se marca CORRECTO o INCORRECTO.
#   - Precisión (%) = consultas correctas / total de consultas x 100.
#
# Uso (desde la raíz del repositorio, con Ollama abierto):
#   python src/prueba_consistencia.py               -> modelo qwen2.5:0.5b-instruct
#   python src/prueba_consistencia.py qwen2.5:7b    -> otro modelo

import csv
import sys

import agente
from agente import buscar_vertices, explicar_ruta
from grafo import cambiar_peso, grafo_original

# Cada prueba: (cambios de peso aplicados al grafo original, consulta).
PRUEBAS = [
    ([], "¿Cuál es la ruta de menor costo entre P y V?"),
    ([], "¿Cuál es el camino más corto de A a E?"),
    ([], "Ruta de menor costo desde C hasta V"),
    ([], "¿Cuál es la mejor ruta entre B y F?"),
    ([], "¿Cómo llego de V a P con el menor costo?"),
    ([], "¿Cuál es la ruta más barata de D a A?"),
    ([], "Camino de menor costo entre E y C"),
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


# Programa principal.
if __name__ == "__main__":
    if len(sys.argv) >= 2:
        agente.MODELO = sys.argv[1]
    if not agente.revisar_ollama():
        sys.exit()

    filas = []
    correctas = 0
    for numero in range(len(PRUEBAS)):
        cambios, consulta = PRUEBAS[numero]

        # Grafo original + los cambios de esta prueba.
        grafo = grafo_original()
        for u, v, peso in cambios:
            cambiar_peso(grafo, u, v, peso)

        vertices = buscar_vertices(consulta)          # el agente identifica los nodos
        origen, destino = vertices[0], vertices[1]
        print("\nConsulta", numero + 1, ":", consulta, "| cambios:", texto_cambios(cambios))
        salida = explicar_ruta(grafo, origen, destino, consulta)
        resultado = salida["resultado"]

        if salida["correcta"]:
            validacion = "correcto"
            correctas = correctas + 1
        else:
            validacion = "incorrecto"
        print("  Python:", " -> ".join(resultado["ruta"]), "| costo", resultado["costo"])
        print("  Agente:", salida["respuesta"])
        print("  Validación:", validacion)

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

    precision = correctas / len(PRUEBAS) * 100
    nombre = agente.MODELO.replace(":", "_")
    archivo_csv = "resultados/prueba_consistencia_" + nombre + ".csv"
    with open(archivo_csv, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(filas[0].keys()))
        escritor.writeheader()
        escritor.writerows(filas)

    print("\nModelo:", agente.MODELO)
    print("Consultas correctas:", correctas, "de", len(PRUEBAS))
    print("Precisión:", round(precision, 1), "%")
    print("Tabla guardada en", archivo_csv)
