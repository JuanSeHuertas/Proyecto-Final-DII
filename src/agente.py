# Integrante1: PrimerNombre SegundoApellido – código1
# Integrante2: PrimerNombre SegundoApellido – código2
# Integrante3: PrimerNombre SegundoApellido – código3
# Docente: Luis Germán Toro Pareja
# Número de grupo:
# Laboratorio 5
#
# Archivo: agente.py
# Propósito: agente de IA local por consola. Hace las 4 actividades pedidas:
#   1. RECIBIR CONSULTA: lee una pregunta en lenguaje natural e identifica el
#      vértice de origen y el de destino.
#   2. EJECUTAR DIJKSTRA: llama a NUESTRA función dijkstra() de Python.
#   3. EXPLICAR: le pasa al modelo (Ollama) los resultados que calculó Python
#      para que los explique en lenguaje natural. La IA NO calcula la ruta.
#   4. ANALIZAR CÓDIGO: le pasa al modelo el código de Dijkstra y el resultado
#      de las pruebas automáticas para que haga observaciones.
# Además permite cambiar pesos de aristas para ver cómo cambia la ruta.
#
# Requisitos: Ollama abierto y el modelo descargado:
#   ollama pull qwen2.5:0.5b-instruct
# Uso (desde la raíz del repositorio):
#   python src/agente.py                 -> usa qwen2.5:0.5b-instruct
#   python src/agente.py qwen2.5:7b      -> usa otro modelo

import re
import subprocess
import sys
import time

import requests

from dijkstra import dijkstra
from grafo import cambiar_peso, grafo_original

URL_OLLAMA = "http://localhost:11434/api/generate"
MODELO = "qwen2.5:0.5b-instruct"
VERTICES = ["P", "A", "B", "C", "D", "E", "F", "V"]
ARCHIVO_EVIDENCIA = "resultados/evidencia_agente.txt"

# Notas de teoría que el modelo usa para responder preguntas conceptuales.
TEORIA = """
- Dijkstra: encuentra el camino de menor costo desde un origen. Solo funciona con
  pesos no negativos. En cada paso fija el vértice no fijado con menor distancia y
  relaja las aristas de sus vecinos. Con selección lineal hace O(n^2) operaciones.
  En nuestro grafo la ruta mínima de P a V es P -> B -> D -> F -> V con costo 1310 m.
- Kruskal: construye un árbol de expansión mínima. Ordena las aristas de menor a mayor
  peso y agrega cada una si no forma ciclo. Conecta TODOS los vértices con el menor
  costo total (en nuestro grafo 2000 m), pero no busca el camino más corto entre dos
  vértices: dentro de ese árbol, ir de P a V cuesta 1780 m, más que los 1310 m de Dijkstra.
  Por eso Kruskal no reemplaza a Dijkstra.
- Prim: también construye un árbol de expansión mínima, pero crece desde un vértice
  agregando siempre la arista más barata que sale del árbol. Da el mismo costo total
  que Kruskal (2000 m) y tampoco resuelve el camino mínimo entre P y V.
- Fleury: construye un camino o circuito euleriano, que recorre cada arista exactamente
  una vez. Solo existe si el grafo tiene 0 o 2 vértices de grado impar. Nuestro grafo
  tiene 4 vértices de grado impar (A, B, C y D), así que no tiene camino euleriano.
  Fleury busca recorrer aristas, no minimizar la distancia.
- Flujo máximo: trabaja con una red donde cada arista tiene una capacidad y calcula
  cuánto se puede enviar como máximo del origen al destino. La capacidad no es una
  distancia, así que el flujo máximo no da caminos mínimos.
"""


# Descripción de la función: envía un texto (prompt) al modelo local de
# Ollama y devuelve lo que responde. La respuesta se limita a un número
# máximo de tokens: los modelos pequeños a veces se quedan repitiendo texto
# sin parar, y el límite evita que el programa se quede esperando.
# Parámetros:
#   prompt: texto con las instrucciones y los datos.
#   limite_tokens: largo máximo de la respuesta (1 token ≈ 3/4 de palabra).
#   evitar_repeticion: si es True castiga repetir palabras. Solo se usa en el
#       análisis de código: en las rutas el modelo SÍ debe copiar la ruta de
#       los datos, y el castigo lo empuja a inventar otra.
# Retorna: texto de la respuesta del modelo (o un aviso si no respondió).
# Ejemplo: preguntar_al_modelo("Di hola") -> "¡Hola!"
def preguntar_al_modelo(prompt, limite_tokens=300, evitar_repeticion=False):
    opciones = {
        "temperature": 0,              # respuestas estables (sin azar)
        "num_predict": limite_tokens,  # largo máximo de la respuesta
        "num_ctx": 4096,               # memoria del modelo para el prompt
    }
    if evitar_repeticion:
        opciones["repeat_penalty"] = 1.3
    datos = {"model": MODELO, "prompt": prompt, "stream": False, "options": opciones}
    try:
        respuesta = requests.post(URL_OLLAMA, json=datos, timeout=300)
        return respuesta.json()["response"].strip()
    except requests.exceptions.RequestException:
        return "(El modelo no respondió a tiempo. Revisa que Ollama esté abierto.)"


# Descripción de la función: separa un texto en palabras, quitando signos de
# puntuación y flechas ("D–F" queda como "D" y "F").
# Parámetros:
#   texto: cualquier texto.
# Retorna: lista de palabras.
# Ejemplo: separar_palabras("¿De P a V?") -> ["De", "P", "a", "V"]
def separar_palabras(texto):
    for signo in "¿?¡!.,;:()[]-–—>→*\"'":
        texto = texto.replace(signo, " ")
    return texto.split()


# Descripción de la función: busca en la consulta los vértices mencionados,
# en el orden en que aparecen (el primero es el origen y el segundo el
# destino). También reconoce "Príncipe" (P) y "Villa" (V).
# Parámetros:
#   consulta: pregunta del usuario.
# Retorna: lista de vértices encontrados.
# Ejemplo: buscar_vertices("¿Ruta de menor costo entre P y V?") -> ["P", "V"]
def buscar_vertices(consulta):
    encontrados = []
    for palabra in separar_palabras(consulta):
        if palabra in VERTICES:
            encontrados.append(palabra)
        elif palabra.lower() in ["príncipe", "principe"]:
            encontrados.append("P")
        elif palabra.lower() == "villa":
            encontrados.append("V")
    return encontrados


# Descripción de la función: busca el primer número entero en la consulta.
# Parámetros:
#   consulta: pregunta del usuario.
# Retorna: el número, o None si no hay ninguno.
# Ejemplo: buscar_numero("cambia el peso de D-F a 500") -> 500
def buscar_numero(consulta):
    for palabra in separar_palabras(consulta):
        if palabra.isdigit():
            return int(palabra)
    return None


# Descripción de la función: suma los pesos de una ruta. Si dos vértices
# seguidos no están unidos por una arista, la ruta no es válida.
# Parámetros:
#   grafo: lista de adyacencia.
#   ruta: lista de vértices.
# Retorna: costo total, o None si la ruta no es válida.
# Ejemplo: costo_de_ruta(grafo_original(), ["P", "B", "D"]) -> 740
def costo_de_ruta(grafo, ruta):
    total = 0
    for i in range(len(ruta) - 1):
        peso_encontrado = None
        for vecino, peso in grafo[ruta[i]]:
            if vecino == ruta[i + 1]:
                peso_encontrado = peso
        if peso_encontrado is None:
            return None
        total = total + peso_encontrado
    return total


# Descripción de la función: busca en un texto las rutas escritas con
# flechas, por ejemplo "P -> B -> D" o "P → B → D".
# Parámetros:
#   texto: respuesta del agente.
# Retorna: lista de rutas; cada ruta es una lista de vértices.
# Ejemplo: rutas_con_flechas("Va de P -> B -> D y cuesta 740 m") -> [["P", "B", "D"]]
def rutas_con_flechas(texto):
    texto = texto.replace("→", "->")
    rutas = []
    # Una letra de vértice seguida de una o más parejas "-> letra".
    for grupo in re.findall(r"[PABCDEFV](?:\s*->\s*[PABCDEFV])+", texto):
        rutas.append(grupo.replace("->", " ").split())
    return rutas


# Descripción de la función: busca los números que el texto presenta como
# distancias, es decir, seguidos de "metros" o "m" (1.310 cuenta como 1310).
# Parámetros:
#   texto: respuesta del agente.
# Retorna: lista de números enteros.
# Ejemplo: numeros_en_metros("Cuesta 1.310 metros, no 1300 m") -> [1310, 1300]
def numeros_en_metros(texto):
    numeros = []
    for numero, unidad in re.findall(r"(\d[\d.,]*)\s*(metros|m)\b", texto):
        numeros.append(int(numero.replace(".", "").replace(",", "")))
    return numeros


# Descripción de la función: revisa si la respuesta del agente presenta la
# ruta y el costo que calculó Python. Reglas:
#   1. El costo calculado debe aparecer, y TODO número en metros que escriba
#      el agente debe ser ese costo (si inventa otra distancia, falla).
#   2. Debe escribir al menos una ruta con flechas, y TODA ruta con flechas
#      debe ir del origen al destino y costar lo mismo que calculó Python.
#      Así se acepta cualquier ruta óptima si hubiera empates.
# Parámetros:
#   respuesta: texto del agente.
#   grafo: grafo usado en la consulta.
#   resultado: diccionario devuelto por dijkstra().
# Retorna: True si la respuesta es correcta, False si no.
# Ejemplo: respuesta_correcta("La ruta es P -> B -> D -> F -> V con costo 1310 m",
#                             grafo_original(), dijkstra(g, "P", "V")) -> True
def respuesta_correcta(respuesta, grafo, resultado):
    costo = resultado["costo"]

    # Regla 1: el costo.
    if str(costo) not in respuesta.replace(".", "").replace(",", ""):
        return False
    for numero in numeros_en_metros(respuesta):
        if numero != costo:
            return False

    # Regla 2: las rutas.
    rutas = rutas_con_flechas(respuesta)
    if len(rutas) == 0:
        return False
    for ruta in rutas:
        if ruta[0] != resultado["origen"] or ruta[-1] != resultado["destino"]:
            return False
        if costo_de_ruta(grafo, ruta) != costo:
            return False
    return True


# Descripción de la función: ACTIVIDADES 2 y 3. Ejecuta nuestro Dijkstra,
# le pasa los resultados al modelo y le pide explicarlos sin cambiarlos.
# Mide el tiempo de Dijkstra y el tiempo total (incluye la respuesta del modelo).
# Parámetros:
#   grafo: grafo actual (puede tener pesos cambiados).
#   origen, destino: vértices de la consulta.
#   consulta: la pregunta original del usuario.
# Retorna: diccionario con resultado, respuesta, correcta y tiempos (ms).
# Ejemplo: explicar_ruta(grafo_original(), "P", "V", "¿Ruta de P a V?")
#          -> {"resultado": {...}, "respuesta": "La ruta ...", "correcta": True, ...}
def explicar_ruta(grafo, origen, destino, consulta):
    inicio_total = time.perf_counter()

    inicio = time.perf_counter()
    resultado = dijkstra(grafo, origen, destino)        # lo calcula PYTHON
    tiempo_dijkstra = (time.perf_counter() - inicio) * 1000

    if resultado["costo"] is None:
        datos = "No existe ruta de " + origen + " a " + destino + "."
    else:
        datos = ("- Origen: " + origen + "\n"
                 "- Destino: " + destino + "\n"
                 "- Ruta de menor costo: " + " -> ".join(resultado["ruta"]) + "\n"
                 "- Costo total: " + str(resultado["costo"]) + " metros\n"
                 "- Vértices seleccionados en orden: " + ", ".join(resultado["orden_seleccion"]) + "\n"
                 "- Cantidad de vértices seleccionados: " + str(resultado["nodos_extraidos"]) + "\n"
                 "- Relajaciones exitosas: " + str(resultado["relajaciones_exitosas"]))

    prompt = ("Eres un asistente que explica resultados de rutas en un grafo.\n"
              "Estos datos los calculó un programa en Python con el algoritmo de Dijkstra. "
              "Son correctos: NO los cambies y NO hagas cálculos propios.\n"
              + datos + "\n\n"
              "Pregunta del usuario: " + consulta + "\n\n"
              "Responde en español en máximo 4 oraciones. Escribe la ruta y el costo "
              "exactamente como aparecen en los datos.")
    respuesta = preguntar_al_modelo(prompt)
    tiempo_total = (time.perf_counter() - inicio_total) * 1000

    correcta = False
    if resultado["costo"] is not None:
        correcta = respuesta_correcta(respuesta, grafo, resultado)
    return {"resultado": resultado, "respuesta": respuesta, "correcta": correcta,
            "tiempo_dijkstra_ms": tiempo_dijkstra, "tiempo_total_ms": tiempo_total}


# Descripción de la función: ACTIVIDAD 4. Lee el código de nuestra función
# dijkstra(), corre las pruebas automáticas y le pide al modelo que analice
# el código y lo compare con el resultado de las pruebas.
# Parámetros: ninguno.
# Retorna: texto con el análisis del modelo.
# Ejemplo: analizar_codigo() -> "El código inicializa las distancias..."
def analizar_codigo():
    with open("src/dijkstra.py", encoding="utf-8") as archivo:
        codigo = archivo.read()
    # Solo se envía la función dijkstra() para que el modelo pequeño se concentre.
    inicio = codigo.find("def dijkstra(")
    fin = codigo.find("def dijkstra_heap(")
    funcion = codigo[inicio:fin]

    pruebas = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"],
                             capture_output=True, text=True)
    resumen_pruebas = pruebas.stderr.strip().splitlines()[-3:]   # "Ran 10 tests ... OK"
    resumen_pruebas = " ".join(resumen_pruebas)
    print("Resultado de las pruebas de Python:", resumen_pruebas)

    prompt = ("Eres un revisor de código Python. Analiza esta implementación del "
              "algoritmo de Dijkstra hecha por estudiantes.\n\n" + funcion + "\n\n"
              "Resultado de las pruebas automáticas: " + resumen_pruebas + "\n\n"
              "En español y en máximo 8 oraciones, comenta: 1) la estructura del código, "
              "2) la lógica del algoritmo, 3) en qué condiciones funciona (por ejemplo, "
              "pesos no negativos) y 4) posibles errores o mejoras. Ten en cuenta el "
              "resultado de las pruebas.")
    return preguntar_al_modelo(prompt, limite_tokens=500, evitar_repeticion=True)


# Descripción de la función: responde preguntas de teoría (Kruskal, Prim,
# Fleury, flujo máximo...) usando las notas TEORIA.
# Parámetros:
#   consulta: pregunta del usuario.
# Retorna: texto de la respuesta del modelo.
# Ejemplo: responder_teoria("¿Por qué Kruskal no reemplaza a Dijkstra?")
def responder_teoria(consulta):
    prompt = ("Eres un asistente de Matemáticas Discretas. Usa estas notas para responder:\n"
              + TEORIA + "\nPregunta: " + consulta + "\n"
              "Responde en español en máximo 5 oraciones, usando solo las notas.")
    return preguntar_al_modelo(prompt)


# Descripción de la función: agrega una consulta y su respuesta al archivo de
# evidencia (resultados/evidencia_agente.txt).
# Parámetros:
#   consulta: pregunta del usuario.
#   texto: lo que se mostró como respuesta.
# Retorna: None.
# Ejemplo: guardar_evidencia("¿Ruta de P a V?", "La ruta es ...")
def guardar_evidencia(consulta, texto):
    with open(ARCHIVO_EVIDENCIA, "a", encoding="utf-8") as archivo:
        archivo.write("=" * 70 + "\n")
        archivo.write(time.strftime("%Y-%m-%d %H:%M:%S") + " | modelo: " + MODELO + "\n")
        archivo.write("CONSULTA: " + consulta + "\n")
        archivo.write(texto + "\n")


# Descripción de la función: muestra en pantalla lo que calculó Python, la
# explicación del agente, la validación y los tiempos.
# Parámetros:
#   salida: diccionario devuelto por explicar_ruta().
# Retorna: el texto mostrado (para guardarlo como evidencia).
# Ejemplo: mostrar_explicacion(explicar_ruta(g, "P", "V", "¿Ruta?"))
def mostrar_explicacion(salida):
    resultado = salida["resultado"]
    if resultado["costo"] is None:
        python = "Python: no existe ruta de " + resultado["origen"] + " a " + resultado["destino"]
    else:
        python = ("Python calculó -> ruta: " + " -> ".join(resultado["ruta"])
                  + " | costo: " + str(resultado["costo"]) + " m | seleccionados: "
                  + ", ".join(resultado["orden_seleccion"]))
    if salida["correcta"]:
        validacion = "Validación: CORRECTO (la ruta y el costo del agente coinciden con Python)"
    else:
        validacion = "Validación: INCORRECTO (el agente no presentó la ruta o el costo de Python)"
    tiempos = ("Tiempo de Dijkstra: " + str(round(salida["tiempo_dijkstra_ms"], 4))
               + " ms | Tiempo total del agente: " + str(round(salida["tiempo_total_ms"], 1)) + " ms")
    texto = python + "\nAgente: " + salida["respuesta"] + "\n" + validacion + "\n" + tiempos
    print(texto)
    return texto


# Descripción de la función: revisa que Ollama esté abierto y que el modelo
# esté descargado.
# Parámetros: ninguno.
# Retorna: True si todo está listo.
# Ejemplo: revisar_ollama() -> True
def revisar_ollama():
    try:
        modelos = requests.get("http://localhost:11434/api/tags", timeout=5).json()["models"]
    except requests.exceptions.ConnectionError:
        print("No se pudo conectar con Ollama. Abre la aplicación Ollama e intenta de nuevo.")
        return False
    nombres = []
    for modelo in modelos:
        nombres.append(modelo["name"])
    if MODELO not in nombres:
        print("El modelo", MODELO, "no está descargado. Ejecuta: ollama pull", MODELO)
        print("Modelos disponibles:", nombres)
        return False
    return True


# Programa principal: ciclo de consultas por consola.
if __name__ == "__main__":
    if len(sys.argv) >= 2:
        MODELO = sys.argv[1]
    if not revisar_ollama():
        sys.exit()

    grafo = grafo_original()
    origen, destino = "P", "V"        # par por defecto (y última consulta)
    ultima = None                     # última explicación (para preguntas de tiempo)

    print("Agente de rutas (modelo:", MODELO + "). Escribe tu pregunta.")
    print("Ejemplos: '¿Cuál es la ruta de menor costo entre P y V?', 'analiza el código',")
    print("'¿Qué sucede si el peso de D-F cambia a 500?', 'restaurar', 'salir'.")

    while True:
        consulta = input("\nConsulta> ").strip()
        minuscula = consulta.lower()
        if consulta == "":
            continue
        if minuscula == "salir":
            break

        if minuscula == "restaurar":
            grafo = grafo_original()
            print("Se restauraron los pesos originales del grafo.")
            guardar_evidencia(consulta, "Pesos originales restaurados.")
            continue

        # ACTIVIDAD 4: analizar el código.
        if "código" in minuscula or "codigo" in minuscula:
            print("Analizando el código (puede tardar)...")
            analisis = analizar_codigo()
            print("Agente:", analisis)
            guardar_evidencia(consulta, "Agente: " + analisis)
            continue

        vertices = buscar_vertices(consulta)

        # Cambio controlado de peso: "¿Qué sucede si el peso de D-F cambia a 500?"
        palabras_cambio = ["cambia", "aumenta", "aumento", "disminuye", "sucede", "pon"]
        es_cambio = False
        for palabra in palabras_cambio:
            if palabra in minuscula:
                es_cambio = True
        if "peso" in minuscula and es_cambio and len(vertices) >= 2:
            u, v = vertices[0], vertices[1]
            nuevo = buscar_numero(consulta)
            if nuevo is None:
                nuevo = int(input("¿Cuál es el nuevo peso de la arista " + u + "-" + v + "? "))
            antes = dijkstra(grafo, origen, destino)
            if not cambiar_peso(grafo, u, v, nuevo):
                print("La arista", u + "-" + v, "no existe en el grafo.")
                continue
            print("Peso de", u + "-" + v, "cambiado a", nuevo, "| Antes, la ruta de", origen,
                  "a", destino, "era", " -> ".join(antes["ruta"]), "con costo", antes["costo"], "m")
            ultima = explicar_ruta(grafo, origen, destino,
                                   consulta + " (explica la nueva ruta de " + origen + " a " + destino + ")")
            texto = mostrar_explicacion(ultima)
            guardar_evidencia(consulta, "Cambio: " + u + "-" + v + " = " + str(nuevo) + "\n" + texto)
            continue

        # Pregunta sobre tiempos del agente.
        if "tiempo" in minuscula:
            if ultima is None:
                print("Primero haz una consulta de ruta para poder medir los tiempos.")
                continue
            datos = ("Tiempo de Dijkstra en Python: " + str(round(ultima["tiempo_dijkstra_ms"], 4))
                     + " ms. Tiempo total del agente (Dijkstra + modelo de IA): "
                     + str(round(ultima["tiempo_total_ms"], 1)) + " ms.")
            print("Python midió ->", datos)
            respuesta = preguntar_al_modelo("Explica en español, en máximo 3 oraciones, por qué hay "
                                            "tanta diferencia entre estos dos tiempos. Usa los "
                                            "números exactos y la unidad ms (milisegundos).\n" + datos)
            print("Agente:", respuesta)
            guardar_evidencia(consulta, "Python: " + datos + "\nAgente: " + respuesta)
            continue

        # Pregunta de teoría (Kruskal, Prim, Fleury, flujo máximo...).
        palabras = []
        for palabra in separar_palabras(minuscula):
            palabras.append(palabra)
        es_teoria = False
        for clave in ["kruskal", "prim", "fleury", "flujo", "euleriano", "árbol", "arbol"]:
            if clave in palabras:
                es_teoria = True
        if "por qué" in minuscula and len(vertices) < 2:
            es_teoria = True
        if es_teoria:
            respuesta = responder_teoria(consulta)
            print("Agente:", respuesta)
            guardar_evidencia(consulta, "Agente: " + respuesta)
            continue

        # ACTIVIDADES 1, 2 y 3: consulta de ruta.
        palabras_ruta = ["ruta", "camino", "costo", "distancia", "nodos", "vértices",
                         "vertices", "seleccionados", "llego", "ir de"]
        es_ruta = False
        for palabra in palabras_ruta:
            if palabra in minuscula:
                es_ruta = True
        if len(vertices) >= 2:
            origen, destino = vertices[0], vertices[1]
            es_ruta = True
        if es_ruta:
            ultima = explicar_ruta(grafo, origen, destino, consulta)
            texto = mostrar_explicacion(ultima)
            guardar_evidencia(consulta, texto)
            continue

        # Si no es nada de lo anterior, es una pregunta de teoría.
        respuesta = responder_teoria(consulta)
        print("Agente:", respuesta)
        guardar_evidencia(consulta, "Agente: " + respuesta)

    print("Fin. La evidencia quedó en", ARCHIVO_EVIDENCIA)
