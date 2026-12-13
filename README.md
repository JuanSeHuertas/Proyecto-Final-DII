# Optimización de rutas mediante algoritmos de grafos e inteligencia artificial local

Proyecto final de **Matemáticas Discretas II** — Universidad del Valle, sede Tuluá.
Escuela de Ingeniería de Sistemas y Computación · Laboratorio 5 · 2026-2.

**Docente:** Luis Germán Toro Pareja
**Número de grupo:** 51

| Integrante | Código |
|---|---|
| Juan Sebastián Huertas Montoya | 2459505 |
| Juan Esteban Herrera Jaramillo | 2569084 |
| Juan José Cardona Rodríguez | 2569066 |

## Descripción

El recorrido entre los campus **Príncipe (P)** y **Villa Campestre (V)** se modela como un grafo
no dirigido y ponderado de 8 vértices y 13 aristas (pesos simulados, en metros). En el proyecto:

1. Se resuelve a mano y se programa **desde cero** el algoritmo de **Dijkstra**.
2. Se mide su tiempo de ejecución en grafos de 8, 50, 100 y 500 vértices.
3. Se construye un **agente de IA local** (Ollama + Qwen2.5 0.5B) que recibe preguntas, llama a nuestro
   Dijkstra y recibe sus resultados para explicarlos. La ruta de referencia la calcula Python;
   la respuesta generada por la IA puede contener errores y debe revisarse.
4. Se explican Kruskal, Prim, Fleury y flujo máximo, y por qué no resuelven el camino mínimo.

**Resultado principal:** la ruta de menor costo de P a V es **P → B → D → F → V**, con costo **1310 m**.

## Estructura del repositorio

```
Proyecto-Final-DII/
├── README.md
├── app.py                   # Aplicación de escritorio Flet
├── requirements.txt
├── src/
│   ├── models/               # Grafo, Dijkstra y generación de grafos
│   ├── services/             # Agente, mediciones y pruebas de consistencia
│   ├── consola/              # Visualización de grafos por consola
│   ├── ui/                   # Interfaz gráfica Flet
│   │   ├── models/           # Estado y adaptación de datos para la interfaz
│   │   ├── views/            # Controles y presentación
│   │   └── controllers/      # Eventos que coordinan vistas y modelos
│   ├── configuracion.py      # Configuración común de Ollama
│   ├── rutas.py              # Rutas independientes del directorio de ejecución
│   └── verificar_requisitos.py  # Comprobación previa al inicio
├── tests/
│   ├── test_dijkstra.py      # Pruebas mínimas del enunciado
│   ├── test_generador.py     # Los grafos de prueba son conexos y con pesos positivos
│   ├── test_agente.py        # Identificar vértices y validar respuestas del agente
│   ├── test_dijkstra_controller.py  # Selectores y diálogos de Flet
│   ├── test_integracion.py   # Rutas, métricas, grafos externos y concurrencia
│   └── test_verificar_requisitos.py  # Comprobación de dependencias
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

La interfaz sigue MVC: las vistas muestran los controles, los controladores
atienden las acciones y los modelos de interfaz gestionan el estado y adaptan
los datos. Los algoritmos están en `src/models/` y las operaciones compartidas,
como el agente y las mediciones, en `src/services/`. `src/consola/` contiene
los puntos de entrada de visualización que no son parte de la interfaz gráfica.

## Requisitos

- Python 3.10 o superior: https://www.python.org/downloads/
- Librerías de apoyo (gráficas y conexión con Ollama): `pip install -r requirements.txt`
- Ollama: https://ollama.com/download y el modelo pequeño:
  ```bash
  ollama pull qwen2.5:0.5b-instruct
  ollama run qwen2.5:0.5b-instruct "Hola"     # prueba rápida
  ```
  El servicio local queda en http://localhost:11434.

El grafo original se define en `datos/grafo_original.csv`, que es la fuente usada
por el código. Los resultados experimentales se conservan en `resultados/` como
evidencia y pueden sobrescribirse al repetir un experimento; el registro del agente
se amplía con las consultas registradas.

## Ejecución

Todos los comandos se ejecutan **desde la carpeta del repositorio**.

Para iniciar la aplicación de escritorio:

```bash
python app.py
```

Antes de abrir la aplicación se comprueban las versiones de Python y los paquetes,
el servicio de Ollama y el modelo `qwen2.5:0.5b-instruct`. Si falta algo, se solicita
confirmación antes de instalarlo o iniciar el servicio. Las instalaciones usan el
intérprete con el que se ejecuta la aplicación; se recomienda utilizar un entorno
virtual. Si no hay interfaz gráfica para la confirmación, se utiliza la terminal.

La instalación automática de Ollama está disponible en Linux x86-64 y ARM64 y se
realiza en `~/.local/ollama`; la descarga puede ocupar aproximadamente 1,7 GB,
además de unos 400 MB para el modelo. En otros sistemas, instala Ollama desde
https://ollama.com/download. Python 3.10 o superior debe instalarse por separado.
Sin conexión, permisos para instalar paquetes o acceso a una terminal/interfaz
gráfica, el programa informa el problema y no inicia hasta resolverlo.

```bash
# Dijkstra de P a V mostrando cada iteración
python -m src.models.dijkstra

# Otro par de vértices
python -m src.models.dijkstra A E

# Pruebas automáticas
python -m unittest discover -s tests -v

# Dibujar el grafo y la ruta óptima
python -m src.consola.visualizar_grafo

# Generar los grafos de prueba y medir tiempos
python -m src.models.generador_grafos
python -m src.services.mediciones
```

## Agente de IA local

```bash
python -m src.services.agente                 # usa qwen2.5:0.5b-instruct
python -m src.services.agente qwen2.5:7b      # usa otro modelo descargado
```

El agente hace las 4 actividades del enunciado:

1. **Recibe la consulta** e identifica el origen y el destino (P, A, ..., V, "Príncipe", "Villa").
2. **Ejecuta Dijkstra** llamando a `dijkstra()` de [src/models/dijkstra.py](src/models/dijkstra.py).
3. **Explica** la ruta, el costo y los vértices seleccionados. El modelo recibe los
   resultados calculados por Python y la instrucción de no cambiarlos. Después, Python
   comprueba las rutas con flechas y los costos explícitos reconocidos; si se solicita el
   orden de selección, comprueba también que aparezca como lista en el orden calculado.
4. **Analiza el código**: con `analiza el código` le envía al modelo la función `dijkstra()` y el
   resultado de las pruebas automáticas.

También acepta cambios de peso (`¿Qué sucede si el peso de D-F cambia a 500?`), `restaurar`,
preguntas sobre tiempos y preguntas de teoría (Kruskal, Prim, Fleury, flujo máximo).
Las consultas registradas por el agente se guardan en `resultados/evidencia_agente.txt`;
la prueba de consistencia genera su propio CSV.

La validación es una comprobación textual conservadora, **no una verificación semántica
completa**: puede rechazar respuestas correctas con formatos no reconocidos o negaciones,
y no garantiza detectar todas las contradicciones. El análisis de código y las respuestas
teóricas también deben contrastarse manualmente con el código, las pruebas y el material
del curso.

**Prueba de consistencia** (15 consultas con 11 pares distintos y cambios controlados de pesos):

```bash
python -m src.services.prueba_consistencia
```

Genera `resultados/prueba_consistencia_<modelo>.csv` con la tabla pedida (consulta, origen, destino,
ruta y costo de Python, respuesta del agente, validación) y la precisión:
Precisión (%) = consultas correctas / total × 100.
**Al repetir el comando o ejecutar la suite desde la interfaz, el CSV del mismo modelo se
sobrescribe**; conserva una copia antes si necesitas mantener la evidencia anterior.

La ejecución del 13 de diciembre de 2026 con `qwen2.5:0.5b-instruct` está guardada por
separado en [el CSV del protocolo de 15 consultas](resultados/prueba_consistencia_qwen2.5_0.5b-instruct_protocolo15_20261213.csv):
**14/15 respuestas aceptadas (93,3 %)**, según las reglas de validación actuales.
La respuesta no aceptada se repitió hasta quedar truncada. Los otros CSV conservados
corresponden al protocolo anterior de 13 consultas y 9 pares ordenados; sus porcentajes
no son directamente comparables con los del protocolo y validador actuales.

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
- [x] Aplicación de escritorio MVC en Flet (4 vistas: Dijkstra, Agente IA, Rendimiento y Consistencia)
- [x] Suite automatizada de 48 pruebas (algoritmos, integración, UI y verificador de requisitos)
- [ ] Informe final
