# Integrante 1: Juan Sebastián Huertas Montoya – 2459505
# Integrante 2: Juan Esteban Herrera Jaramillo – 2569084
# Integrante 3: Juan José Cardona Rodríguez – 2569066
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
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
#   python -m src.services.agente                 -> usa qwen2.5:0.5b-instruct
#   python -m src.services.agente qwen2.5:7b      -> usa otro modelo

import re
import subprocess
import sys
import time

import requests

from src.configuracion import MODELO_OLLAMA, URL_BASE_OLLAMA
from src.models.dijkstra import dijkstra
from src.models.grafo import cambiar_peso, grafo_original
from src.rutas import RAIZ, RESULTADOS

URL_OLLAMA = URL_BASE_OLLAMA + "/api/generate"
MODELO = MODELO_OLLAMA
VERTICES = ["P", "A", "B", "C", "D", "E", "F", "V"]
ARCHIVO_EVIDENCIA = RESULTADOS / "evidencia_agente.txt"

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
def preguntar_al_modelo(prompt, limite_tokens=300, evitar_repeticion=False, modelo=None):
    opciones = {
        "temperature": 0,              # respuestas estables (sin azar)
        "num_predict": limite_tokens,  # largo máximo de la respuesta
        "num_ctx": 4096,               # memoria del modelo para el prompt
    }
    if evitar_repeticion:
        opciones["repeat_penalty"] = 1.3
    datos = {"model": modelo or MODELO, "prompt": prompt, "stream": False, "options": opciones}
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
def buscar_vertices(consulta, vertices=None):
    if vertices is None:
        disponibles = list(VERTICES)
    else:
        disponibles = list(vertices)
    alternativas = {vertice: vertice for vertice in disponibles if vertice}
    if "P" in disponibles:
        alternativas.update({"Príncipe": "P", "Principe": "P", "príncipe": "P", "principe": "P"})
    if "V" in disponibles:
        alternativas.update({"Villa": "V", "villa": "V"})
    if not alternativas:
        return []
    patron = "|".join(re.escape(nombre) for nombre in sorted(alternativas, key=len, reverse=True))
    return [alternativas[coincidencia.group()] for coincidencia in
            re.finditer(r"(?<!\w)(?:" + patron + r")(?!\w)", consulta)]


# Descripción de la función: busca el primer número entero en la consulta.
# Parámetros:
#   consulta: pregunta del usuario.
# Retorna: el número, o None si no hay ninguno.
# Ejemplo: buscar_numero("cambia el peso de D-F a 500") -> 500
def buscar_numero(consulta, ultimo=False):
    numeros = re.findall(r"(?<![\w-])[+-]?\d+(?!\w)", consulta)
    if not numeros:
        return None
    if ultimo:
        return int(numeros[-1])
    return int(numeros[0])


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
def rutas_con_flechas(texto, vertices=None):
    texto = texto.replace("→", "->")
    rutas = []
    if vertices is None:
        base_vertices = VERTICES
    else:
        base_vertices = vertices
    disponibles = [vertice for vertice in base_vertices if vertice]
    if not disponibles:
        return rutas
    etiqueta = "(?:" + "|".join(re.escape(vertice) for vertice in sorted(disponibles, key=len, reverse=True)) + ")"
    patron = r"(?<!\w)" + etiqueta + r"(?:\s*->\s*" + etiqueta + r")+(?!\w)"
    for grupo in re.findall(patron, texto):
        rutas.append([vertice.strip() for vertice in grupo.split("->")])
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


# Descripción de la función: comprueba si un número entero aparece como número
# independiente en el texto (acepta separadores de miles como 1.310, pero evita
# falsos positivos como encontrar 1310 dentro de 13100).
# Parámetros:
#   texto: respuesta del agente.
#   valor: número entero exacto a buscar.
# Retorna: True si aparece exactamente ese número, False en caso contrario.
# Ejemplo: contiene_numero_exacto("Costo: 13100 m", 1310) -> False
def contiene_numero_exacto(texto, valor):
    patron = r"(?<!\d)(\d{1,3}(?:[.,]\d{3})+|\d+)(?!\d)"
    for coincidencia in re.findall(patron, texto):
        normalizado = coincidencia.replace(".", "").replace(",", "")
        if normalizado.isdigit() and int(normalizado) == valor:
            return True
    return False


# Descripción de la función: comprueba las cantidades atribuidas explícitamente
# al costo o a la distancia y rechaza cualquier distancia en metros contradictoria.
# Parámetros:
#   respuesta: texto del agente.
#   costo: costo calculado por Dijkstra.
#   vertices: etiquetas del grafo para reconocer rutas mencionadas junto al costo.
# Retorna: True si hay un costo explícito y todas las cantidades reconocidas coinciden.
def costo_explicito_correcto(respuesta, costo, vertices=None):
    texto = respuesta
    for ruta in rutas_con_flechas(respuesta, vertices):
        partes = []
        for vertice in ruta:
            partes.append(re.escape(vertice))
        patron_ruta = r"(?<!\w)" + r"\s*(?:->|→)\s*".join(partes) + r"(?!\w)"
        texto = re.sub(patron_ruta, " ", texto)
    numero = r"([+-]?(?:\d{1,3}(?:[.,]\d{3})+|\d+))(?!\d|[.,]\d)"
    patron = (
        r"\b(?:costo|coste|distancia|cuesta)\b\s*"
        r"(?:(?:total|mínim[oa]|minim[oa]|final|es|de|del|la|el|ruta|camino|recorrido|"
        r"sería|seria|igual|a)\b\s*|[:=]\s*)*"
        + numero
    )
    valores = []
    for coincidencia in re.findall(patron, texto, re.IGNORECASE):
        valores.append(int(coincidencia.replace(".", "").replace(",", "")))
    if not valores:
        return False
    for valor in valores + numeros_en_metros(respuesta):
        if valor != costo:
            return False
    return True


# Descripción de la función: detecta si la consulta del usuario pide listar o
# explicar los nodos/vértices seleccionados durante la ejecución de Dijkstra.
# Parámetros:
#   consulta: pregunta del usuario.
# Retorna: True si solicita los nodos seleccionados, False en caso contrario.
# Ejemplo: pide_nodos_seleccionados("¿Qué nodos fueron seleccionados?") -> True
def pide_nodos_seleccionados(consulta):
    if not consulta:
        return False
    minuscula = consulta.lower()
    claves = [
        "nodos seleccionados",
        "vértices seleccionados",
        "vertices seleccionados",
        "orden de selección",
        "orden de seleccion",
        "fueron seleccionados",
    ]
    for clave in claves:
        if clave in minuscula:
            return True
    return False


# Descripción de la función: verifica que el orden aparezca como lista consecutiva
# en una frase que identifique la selección de Dijkstra.
# Parámetros:
#   respuesta: texto del agente.
#   orden_seleccion: lista de vértices fijados por Dijkstra en orden.
# Retorna: True si hay una lista explícita en orden, False en otro caso.
# Ejemplo: menciona_orden_seleccion("Orden: P, A, B", ["P", "A", "B"]) -> True
def menciona_orden_seleccion(respuesta, orden_seleccion):
    if len(orden_seleccion) == 0:
        return True
    if re.search(r"\b(?:no|nunca|jamás|jamas|tampoco|sin)\b", respuesta, re.IGNORECASE):
        return False
    vertices = []
    for vertice in orden_seleccion:
        vertices.append(r"(?<!\w)" + re.escape(str(vertice)) + r"(?!\w)")
    separador = r"\s*(?:,|;|→|->|\by\b)\s*"
    lista = separador.join(vertices)
    contexto = r"(?:\borden\b|\b(?:nodos|vértices|vertices)\s+seleccionados\b)"
    patron = contexto + r"[^.\n;]{0,100}?" + lista
    return re.search(patron, respuesta, re.IGNORECASE) is not None


# Descripción de la función: revisa si la respuesta del agente presenta la
# ruta y el costo que calculó Python (y el orden de selección si se solicitó).
# Reglas:
#   1. Debe haber un costo explícito y todas las cantidades reconocidas deben
#      coincidir; las negaciones se rechazan por ser ambiguas para este validador.
#   2. Debe escribir al menos una ruta con flechas, y TODA ruta con flechas
#      debe ir del origen al destino y costar lo mismo que calculó Python.
#   3. Si verificar_seleccion es True, debe mencionar los nodos seleccionados
#      en el mismo orden que calculó Python.
# Parámetros:
#   respuesta: texto del agente.
#   grafo: grafo usado en la consulta.
#   resultado: diccionario devuelto por dijkstra().
#   verificar_seleccion: si es True exige también el orden de selección.
# Retorna: True si la respuesta es correcta, False si no.
# Ejemplo: respuesta_correcta("La ruta es P -> B -> D -> F -> V con costo 1310 m",
#                             grafo_original(), dijkstra(g, "P", "V")) -> True
def respuesta_correcta(respuesta, grafo, resultado, verificar_seleccion=False):
    costo = resultado["costo"]

    if re.search(r"\b(?:no|nunca|jamás|jamas|tampoco|sin)\b", respuesta, re.IGNORECASE):
        return False
    if not costo_explicito_correcto(respuesta, costo, grafo):
        return False

    # Regla 2: las rutas.
    rutas = rutas_con_flechas(respuesta, grafo)
    if len(rutas) == 0:
        return False
    for ruta in rutas:
        if ruta[0] != resultado["origen"] or ruta[-1] != resultado["destino"]:
            return False
        if costo_de_ruta(grafo, ruta) != costo:
            return False

    # Regla 3: nodos seleccionados en orden cuando la consulta los solicita.
    if verificar_seleccion:
        if not menciona_orden_seleccion(respuesta, resultado["orden_seleccion"]):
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
def explicar_ruta(grafo, origen, destino, consulta, modelo=None):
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

    requiere_seleccion = pide_nodos_seleccionados(consulta)
    instruccion_extra = (
        "Escribe la ruta, el costo y los vértices seleccionados en orden "
        "exactamente como aparecen en los datos."
    )
    if requiere_seleccion:
        instruccion_extra = (
            "Es obligatorio escribir la ruta, el costo y enumerar TODOS los "
            "vértices seleccionados en el orden exacto que aparece en los datos: "
            + ", ".join(resultado["orden_seleccion"]) + "."
        )

    prompt = ("Eres un asistente que explica resultados de rutas en un grafo.\n"
              "Estos datos los calculó un programa en Python con el algoritmo de Dijkstra. "
              "Son correctos: NO los cambies y NO hagas cálculos propios.\n"
              + datos + "\n\n"
              "Pregunta del usuario: " + consulta + "\n\n"
              "Responde en español en máximo 4 oraciones. " + instruccion_extra)
    respuesta = preguntar_al_modelo(prompt, modelo=modelo)
    tiempo_total = (time.perf_counter() - inicio_total) * 1000

    correcta = False
    if resultado["costo"] is not None:
        correcta = respuesta_correcta(
            respuesta,
            grafo,
            resultado,
            verificar_seleccion=requiere_seleccion,
        )
    return {"resultado": resultado, "respuesta": respuesta, "correcta": correcta,
            "tiempo_dijkstra_ms": tiempo_dijkstra, "tiempo_total_ms": tiempo_total}


# Descripción de la función: ACTIVIDAD 4. Lee el código de nuestra función
# dijkstra(), corre las pruebas automáticas y le pide al modelo que analice
# el código y lo compare con el resultado de las pruebas.
# Parámetros: ninguno.
# Retorna: texto con el análisis del modelo.
# Ejemplo: analizar_codigo() -> "El código inicializa las distancias..."
def analizar_codigo(modelo=None):
    with open(RAIZ / "src" / "models" / "dijkstra.py", encoding="utf-8") as archivo:
        codigo = archivo.read()
    # Solo se envía la función dijkstra() para que el modelo pequeño se concentre.
    inicio = codigo.find("def dijkstra(")
    fin = codigo.find("def dijkstra_heap(")
    funcion = codigo[inicio:fin]

    pruebas = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"],
                             capture_output=True, text=True, cwd=RAIZ)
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
    return preguntar_al_modelo(prompt, limite_tokens=500, evitar_repeticion=True, modelo=modelo)


# Descripción de la función: responde preguntas de teoría (Kruskal, Prim,
# Fleury, flujo máximo...) usando las notas TEORIA.
# Parámetros:
#   consulta: pregunta del usuario.
# Retorna: texto de la respuesta del modelo.
# Ejemplo: responder_teoria("¿Por qué Kruskal no reemplaza a Dijkstra?")
def responder_teoria(consulta, modelo=None):
    prompt = ("Eres un asistente de Matemáticas Discretas. Usa estas notas para responder:\n"
              + TEORIA + "\nPregunta: " + consulta + "\n"
              "Responde en español en máximo 5 oraciones, usando solo las notas.")
    return preguntar_al_modelo(prompt, modelo=modelo)


# Descripción de la función: agrega una consulta y su respuesta al archivo de
# evidencia (resultados/evidencia_agente.txt).
# Parámetros:
#   consulta: pregunta del usuario.
#   texto: lo que se mostró como respuesta.
# Retorna: None.
# Ejemplo: guardar_evidencia("¿Ruta de P a V?", "La ruta es ...")
def guardar_evidencia(consulta, texto, modelo=None):
    with open(ARCHIVO_EVIDENCIA, "a", encoding="utf-8") as archivo:
        archivo.write("=" * 70 + "\n")
        archivo.write(time.strftime("%Y-%m-%d %H:%M:%S") + " | modelo: " + (modelo or MODELO) + "\n")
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
def revisar_ollama(modelo=None):
    modelo_actual = modelo or MODELO
    try:
        modelos = requests.get(URL_BASE_OLLAMA + "/api/tags", timeout=5).json()["models"]
    except requests.exceptions.ConnectionError:
        print("No se pudo conectar con Ollama. Abre la aplicación Ollama e intenta de nuevo.")
        return False
    nombres = []
    for modelo in modelos:
        nombres.append(modelo["name"])
    if modelo_actual not in nombres:
        print("El modelo", modelo_actual, "no está descargado. Ejecuta: ollama pull", modelo_actual)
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
            nuevo = buscar_numero(consulta, ultimo=True)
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
