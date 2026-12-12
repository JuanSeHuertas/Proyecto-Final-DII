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

Se modela un recorrido entre los campus **Príncipe (P)** y **Villa Campestre (V)** como un grafo
no dirigido y ponderado de 8 vértices y 13 aristas (pesos simulados, en metros). El proyecto:

1. Resuelve a mano e implementa **desde cero** el algoritmo de **Dijkstra** para hallar la ruta de costo mínimo.
2. Mide su tiempo de ejecución sobre grafos de 8, 50, 100 y 500 vértices.
3. Integra un **agente de IA local** (Ollama + Qwen2.5 0.5B) que recibe consultas en lenguaje natural,
   invoca el Dijkstra propio y explica los resultados. La IA no calcula la ruta: solo explica lo que calcula Python.
4. Explica de forma conceptual Kruskal, Prim, Fleury y flujo máximo, y por qué no resuelven el camino mínimo.

**Resultado principal:** la ruta de menor costo de P a V es **P → B → D → F → V**, con costo **1310 m**.

## Estructura del repositorio

```
Proyecto-Final-DII/
├── README.md
├── requirements.txt
├── src/
│   ├── grafo.py              # Grafo original, construcción, cambio de pesos, JSON
│   ├── dijkstra.py           # Dijkstra (selección lineal y heapq) + tabla de iteraciones
│   └── visualizar_grafo.py   # Dibujo del grafo y de la ruta óptima (matplotlib)
├── tests/
│   └── test_dijkstra.py      # Pruebas mínimas exigidas
├── datos/
│   ├── grafo_original.json   # Grafo del enunciado
│   └── grafos_experimentales/
├── resultados/
│   └── graficas/             # grafo_original.png, ruta_optima_P_V.png
└── docs/
    └── desarrollo_manual_dijkstra.md   # Solución manual y tabla de iteraciones
```

## Requisitos

- Python 3.10 o superior: https://www.python.org/downloads/
- Librerías de apoyo: `pip install -r requirements.txt`

## Ejecución

Todos los comandos se ejecutan desde la raíz del repositorio.

```bash
# Ruta de P a V con tabla de iteraciones
python src/dijkstra.py

# Otro par de vértices (y versión con heapq)
python src/dijkstra.py A E
python src/dijkstra.py A E heap

# Pruebas automatizadas
python -m unittest discover -s tests -v

# Regenerar datos/grafo_original.json
python src/grafo.py

# Dibujar el grafo y la ruta óptima (requiere matplotlib)
python src/visualizar_grafo.py
python src/visualizar_grafo.py A E
```

## Estado del proyecto

- [x] Grafo original modelado y exportado
- [x] Dijkstra implementado desde cero (lineal y heapq) con pruebas
- [x] Desarrollo manual de Dijkstra y tabla de iteraciones ([docs/desarrollo_manual_dijkstra.md](docs/desarrollo_manual_dijkstra.md))
- [ ] Grafos experimentales, mediciones (CSV) y gráficas
- [ ] Agente de IA local con Ollama
- [ ] Prueba de consistencia del agente
- [ ] Informe final
