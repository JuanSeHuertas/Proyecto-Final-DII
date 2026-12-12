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
│   └── mediciones.py         # Medición de tiempos -> CSV y gráfica
├── tests/
│   ├── test_dijkstra.py      # Pruebas mínimas del enunciado
│   └── test_generador.py     # Los grafos de prueba son conexos y con pesos positivos
├── datos/
│   ├── grafo_original.csv
│   └── grafos_experimentales/    # grafo_50.csv, grafo_100.csv, grafo_500.csv
├── resultados/
│   ├── mediciones.csv            # Resumen: mediana, promedio, desviación...
│   ├── mediciones_detalle.csv    # Cada una de las 30 repeticiones
│   ├── equipo.txt                # Procesador, sistema operativo y versión de Python
│   └── graficas/
└── docs/
    └── desarrollo_manual_dijkstra.md   # Solución a mano y tabla de iteraciones
```

## Requisitos

- Python 3.10 o superior: https://www.python.org/downloads/
- Librerías de apoyo (solo para gráficas): `pip install -r requirements.txt`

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
- [ ] Agente de IA local con Ollama
- [ ] Prueba de consistencia del agente
- [ ] Análisis de Kruskal, Prim, Fleury y flujo máximo
- [ ] Informe final
