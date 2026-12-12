# Optimización de rutas mediante algoritmos de grafos e inteligencia artificial local

Proyecto final de **Matemáticas Discretas II** — Universidad del Valle, sede Tuluá.
Escuela de Ingeniería de Sistemas y Computación · Laboratorio 5 · 2026-2.

**Docente:** Luis Germán Toro Pareja
**Número de grupo:** _(completar)_

| Integrante | Código |
|---|---|
| _(completar)_ | _(completar)_ |
| _(completar)_ | _(completar)_ |
| _(completar)_ | _(completar)_ |

## Descripción

El recorrido entre los campus **Príncipe (P)** y **Villa Campestre (V)** se modela como un grafo
no dirigido y ponderado de 8 vértices y 13 aristas (pesos simulados, en metros). En el proyecto:

1. Se resuelve a mano y se programa **desde cero** el algoritmo de **Dijkstra**.
2. Se mide su tiempo de ejecución en grafos de 8, 50, 100 y 500 vértices.
3. Se construye un **agente de IA local** (Ollama + Qwen2.5 0.5B) que recibe preguntas, llama a nuestro
   Dijkstra y explica el resultado. **La IA no calcula la ruta**: solo explica lo que calcula Python.
4. Se explican Kruskal, Prim, Fleury y flujo máximo, y por qué no resuelven el camino mínimo.

**Resultado principal:** la ruta de menor costo de P a V es **P → B → D → F → V**, con costo **1310 m**.

## Estructura del repositorio

```
Proyecto-Final-DII/
├── README.md
├── requirements.txt
├── src/
│   ├── grafo.py              # Grafo del enunciado, cambiar pesos, leer/guardar CSV
│   ├── dijkstra.py           # Dijkstra desde cero: versión lineal y versión con heapq
│   ├── visualizar_grafo.py   # Dibujo del grafo y de la ruta óptima
│   ├── generador_grafos.py   # Grafos de prueba de 50, 100 y 500 vértices
│   ├── mediciones.py         # Medición de tiempos -> CSV y gráfica
│   ├── agente.py             # Agente de IA local (Ollama) por consola
│   └── prueba_consistencia.py  # 13 consultas: Python vs agente y precisión
├── tests/
│   ├── test_dijkstra.py      # Pruebas mínimas del enunciado
│   ├── test_generador.py     # Los grafos de prueba son conexos y con pesos positivos
│   └── test_agente.py        # Identificar vértices y validar respuestas del agente
├── datos/
│   ├── grafo_original.csv
│   └── grafos_experimentales/    # grafo_50.csv, grafo_100.csv, grafo_500.csv
├── resultados/
│   ├── mediciones.csv            # Resumen: mediana, promedio, desviación...
│   ├── mediciones_detalle.csv    # Cada una de las 30 repeticiones
│   ├── equipo.txt                # Procesador, sistema operativo y versión de Python
│   ├── evidencia_agente.txt      # Registro de las consultas hechas al agente
│   ├── prueba_consistencia_*.csv # Tabla de validación del agente por modelo
│   └── graficas/
└── docs/
    ├── desarrollo_manual_dijkstra.md   # Solución a mano y tabla de iteraciones
    └── analisis_conceptual.md          # Kruskal, Prim, Fleury y flujo máximo
```

## Requisitos

- Python 3.10 o superior: https://www.python.org/downloads/
- Librerías de apoyo (gráficas y conexión con Ollama): `pip install -r requirements.txt`
- Ollama: https://ollama.com/download y el modelo pequeño:
  ```bash
  ollama pull qwen2.5:0.5b-instruct
  ollama run qwen2.5:0.5b-instruct "Hola"     # prueba rápida
  ```
  El servicio local queda en http://localhost:11434.

## Ejecución

Todos los comandos se ejecutan **desde la carpeta del repositorio**.

```bash
# Dijkstra de P a V mostrando cada iteración
python src/dijkstra.py

# Otro par de vértices
python src/dijkstra.py A E

# Pruebas automáticas
python -m unittest discover -s tests -v

# Dibujar el grafo y la ruta óptima
python src/visualizar_grafo.py

# Generar los grafos de prueba y medir tiempos
python src/generador_grafos.py
python src/mediciones.py
```

## Agente de IA local

```bash
python src/agente.py                 # usa qwen2.5:0.5b-instruct
python src/agente.py qwen2.5:7b      # usa otro modelo descargado
```

El agente hace las 4 actividades del enunciado:

1. **Recibe la consulta** e identifica el origen y el destino (P, A, ..., V, "Príncipe", "Villa").
2. **Ejecuta Dijkstra** llamando a `dijkstra()` de `src/dijkstra.py`.
3. **Explica** la ruta, el costo y los vértices seleccionados. Al modelo solo se le pasan los
   resultados que calculó Python, con la instrucción de no cambiarlos. Después, Python **valida**
   que la ruta y el costo que escribió el agente coincidan.
4. **Analiza el código**: con `analiza el código` le envía al modelo la función `dijkstra()` y el
   resultado de las pruebas automáticas.

También acepta cambios de peso (`¿Qué sucede si el peso de D-F cambia a 500?`), `restaurar`,
preguntas sobre tiempos y preguntas de teoría (Kruskal, Prim, Fleury, flujo máximo).
Cada consulta queda guardada en `resultados/evidencia_agente.txt`.

**Prueba de consistencia** (13 consultas, con cambios controlados de pesos):

```bash
python src/prueba_consistencia.py
```

Genera `resultados/prueba_consistencia_<modelo>.csv` con la tabla pedida (consulta, origen, destino,
ruta y costo de Python, respuesta del agente, validación) y la precisión:
Precisión (%) = consultas correctas / total × 100.

## Cómo se midieron los tiempos

- Los grafos de prueba se generan con semilla fija, son **conexos** y tienen pesos positivos (50 a 1000).
  Cada uno tiene 3 aristas por cada vértice.
- El grafo se carga **antes** de medir y se usa el mismo grafo para las dos versiones.
- Origen: P en el original y el vértice 0 en los generados. Destino: el vértice **más lejano** del origen,
  para que Dijkstra tenga que recorrer todo el grafo.
- Una ejecución de calentamiento y luego **30 repeticiones** medidas con `time.perf_counter_ns()`.
- Se reportan mediana, promedio, desviación, mínimo y máximo. Se marca "variación importante"
  cuando la desviación supera el 20 % del promedio.

## Estado del proyecto

- [x] Grafo original modelado
- [x] Dijkstra implementado desde cero (lineal y heapq) con pruebas
- [x] Desarrollo manual de Dijkstra y tabla de iteraciones ([docs/desarrollo_manual_dijkstra.md](docs/desarrollo_manual_dijkstra.md))
- [x] Grafos de prueba, mediciones (CSV) y gráfica
- [x] Agente de IA local con Ollama
- [x] Prueba de consistencia del agente
- [x] Análisis de Kruskal, Prim, Fleury y flujo máximo ([docs/analisis_conceptual.md](docs/analisis_conceptual.md))
- [ ] Informe final
