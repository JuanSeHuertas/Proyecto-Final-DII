# Desarrollo manual del algoritmo de Dijkstra

**Proyecto final — Matemáticas Discretas II · Laboratorio 5**
Docente: Luis Germán Toro Pareja · Grupo: 51
Integrantes: Juan Sebastián Huertas Montoya (2459505), Juan Esteban Herrera Jaramillo (2569084), Juan José Cardona Rodríguez (2569066)

---

## 1. Modelamiento del escenario

El recorrido entre los campus se modela como un grafo **G = (V, E)**:

- **V** = {P, A, B, C, D, E, F, V}, con |V| = 8 vértices.
  P es el campus Príncipe (origen), V es el campus Villa Campestre (destino) y A–F son puntos intermedios abstractos.
- **E** es el conjunto de 13 aristas de la tabla. Cada arista {u, v} tiene un peso w(u, v) > 0 que representa el costo de desplazamiento en metros simulados.

El grafo es:
- **no dirigido**, porque cada arista se recorre en ambos sentidos;
- **ponderado**, porque cada arista tiene un peso;
- **conexo**, porque existe un camino entre cualquier par de vértices;
- **simple**, porque no tiene lazos ni aristas múltiples;
- **de pesos positivos**, porque el menor peso es 180 (arista D–F).

### Tabla de aristas y pesos

| Arista | w | Arista | w |
|---|---|---|---|
| P–A | 350 | P–B | 520 |
| A–C | 400 | A–D | 600 |
| B–D | 220 | B–E | 500 |
| C–D | 250 | C–F | 450 |
| D–F | 180 | D–E | 300 |
| E–F | 250 | E–V | 350 |
| F–V | 390 | | |

### Lista de adyacencia y grados

| Vértice | Vecinos (peso) | Grado |
|---|---|---|
| P | A(350), B(520) | 2 |
| A | P(350), C(400), D(600) | 3 |
| B | P(520), D(220), E(500) | 3 |
| C | A(400), D(250), F(450) | 3 |
| D | A(600), B(220), C(250), F(180), E(300) | 5 |
| E | B(500), D(300), F(250), V(350) | 4 |
| F | C(450), D(180), E(250), V(390) | 4 |
| V | E(350), F(390) | 2 |

La suma de los grados es 26 = 2·|E|, como dice el teorema del apretón de manos.

![Grafo original](../resultados/graficas/grafo_original.png)

---

## 2. ¿Por qué se puede usar Dijkstra?

Dijkstra exige que **todos los pesos sean no negativos**, y en este grafo todos son positivos.

La razón es la siguiente. Cuando el algoritmo selecciona el vértice u con la menor etiqueta L(u) y lo agrega a S, da por hecho que L(u) ya es definitiva. Cualquier otro camino hacia u tendría que pasar por un vértice que todavía no está en S, cuya etiqueta ya es mayor o igual que L(u). Como los pesos son no negativos, seguir avanzando por ese camino nunca puede costar menos que L(u).

Si existiera un peso negativo, un camino más largo en número de aristas podría resultar más barato y la etiqueta "definitiva" quedaría mal. Por eso nuestra implementación rechaza los pesos negativos con un `ValueError`.

---

## 3. Procedimiento (notación de clase)

```
Procedimiento Dijkstra(G: grafo ponderado conexo con pesos positivos, a: origen, z: destino)
  Para cada vértice v:  L(v) = ∞,  pred(v) = —
  L(a) = 0
  S = ∅
  Mientras z ∉ S:
      u = vértice que no está en S con L(u) mínima
      S = S ∪ {u}
      Para cada vecino v de u que no está en S:
          Si L(u) + w(u, v) < L(v):
              L(v) = L(u) + w(u, v)        ← relajación exitosa
              pred(v) = u                  ← se registra el predecesor
  L(z) es la longitud del camino más corto de a a z
```

En la tabla, la notación **740<sub>B</sub>** significa L(v) = 740 con predecesor B.

---

## 4. Solución paso a paso (origen P, destino V)

**Inicialización:** L(P) = 0 y todas las demás etiquetas valen ∞. S = ∅.

### Iteración 1: se selecciona **P** (L = 0)
S = {P}

| Vecino | Cálculo | ¿Mejora? |
|---|---|---|
| A | 0 + 350 = 350 < ∞ | ✔ L(A) = 350, pred = P |
| B | 0 + 520 = 520 < ∞ | ✔ L(B) = 520, pred = P |

### Iteración 2: candidatos A = 350, B = 520, resto ∞ → se selecciona **A** (350)
S = {P, A}

| Vecino | Cálculo | ¿Mejora? |
|---|---|---|
| P | ya está en S | — |
| C | 350 + 400 = 750 < ∞ | ✔ L(C) = 750, pred = A |
| D | 350 + 600 = 950 < ∞ | ✔ L(D) = 950, pred = A |

### Iteración 3: candidatos B = 520, C = 750, D = 950 → se selecciona **B** (520)
S = {P, A, B}

| Vecino | Cálculo | ¿Mejora? |
|---|---|---|
| P | ya está en S | — |
| D | 520 + 220 = **740 < 950** | ✔ L(D) = 740, **el predecesor cambia de A a B** |
| E | 520 + 500 = 1020 < ∞ | ✔ L(E) = 1020, pred = B |

> Este es el momento clave del ejercicio: la ruta P→A→D (950) parecía la mejor forma de llegar a D, pero P→B→D (740) resulta más barata.

### Iteración 4: candidatos C = 750, D = 740, E = 1020 → se selecciona **D** (740)
S = {P, A, B, D}

| Vecino | Cálculo | ¿Mejora? |
|---|---|---|
| A, B | ya están en S | — |
| C | 740 + 250 = 990, no es < 750 | ✘ |
| F | 740 + 180 = 920 < ∞ | ✔ L(F) = 920, pred = D |
| E | 740 + 300 = 1040, no es < 1020 | ✘ |

### Iteración 5: candidatos C = 750, E = 1020, F = 920 → se selecciona **C** (750)
S = {P, A, B, D, C}

| Vecino | Cálculo | ¿Mejora? |
|---|---|---|
| A, D | ya están en S | — |
| F | 750 + 450 = 1200, no es < 920 | ✘ |

### Iteración 6: candidatos E = 1020, F = 920 → se selecciona **F** (920)
S = {P, A, B, D, C, F}

| Vecino | Cálculo | ¿Mejora? |
|---|---|---|
| C, D | ya están en S | — |
| E | 920 + 250 = 1170, no es < 1020 | ✘ |
| V | 920 + 390 = 1310 < ∞ | ✔ L(V) = 1310, pred = F |

### Iteración 7: candidatos E = 1020, V = 1310 → se selecciona **E** (1020)
S = {P, A, B, D, C, F, E}

| Vecino | Cálculo | ¿Mejora? |
|---|---|---|
| B, D, F | ya están en S | — |
| V | 1020 + 350 = 1370, no es < 1310 | ✘ |

### Iteración 8: único candidato V = 1310 → se selecciona **V**
S = {P, A, B, D, C, F, E, V}. Como el destino V ya está en S, **el algoritmo termina**.

---

## 5. Tabla de iteraciones

Cada fila muestra las etiquetas **después** de relajar las aristas del vértice seleccionado. En **negrita** aparece el vértice que entra a S en esa iteración, y "—" indica que el vértice ya estaba en S.

| Iter. | Seleccionado | L(P) | L(A) | L(B) | L(C) | L(D) | L(E) | L(F) | L(V) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | — | 0 | ∞ | ∞ | ∞ | ∞ | ∞ | ∞ | ∞ |
| 1 | P | **0** | 350<sub>P</sub> | 520<sub>P</sub> | ∞ | ∞ | ∞ | ∞ | ∞ |
| 2 | A | — | **350<sub>P</sub>** | 520<sub>P</sub> | 750<sub>A</sub> | 950<sub>A</sub> | ∞ | ∞ | ∞ |
| 3 | B | — | — | **520<sub>P</sub>** | 750<sub>A</sub> | 740<sub>B</sub> | 1020<sub>B</sub> | ∞ | ∞ |
| 4 | D | — | — | — | 750<sub>A</sub> | **740<sub>B</sub>** | 1020<sub>B</sub> | 920<sub>D</sub> | ∞ |
| 5 | C | — | — | — | **750<sub>A</sub>** | — | 1020<sub>B</sub> | 920<sub>D</sub> | ∞ |
| 6 | F | — | — | — | — | — | 1020<sub>B</sub> | **920<sub>D</sub>** | 1310<sub>F</sub> |
| 7 | E | — | — | — | — | — | **1020<sub>B</sub>** | — | 1310<sub>F</sub> |
| 8 | V | — | — | — | — | — | — | — | **1310<sub>F</sub>** |

**Orden de selección:** P, A, B, D, C, F, E, V.

### Distancias y predecesores finales

| Vértice | P | A | B | C | D | E | F | V |
|---|---|---|---|---|---|---|---|---|
| L(v) | 0 | 350 | 520 | 750 | 740 | 1020 | 920 | 1310 |
| pred(v) | — | P | P | A | B | B | D | F |

---

## 6. Reconstrucción de la ruta y costo

Se parte del destino y se siguen los predecesores hacia atrás:

V ← pred(V) = **F** ← pred(F) = **D** ← pred(D) = **B** ← pred(B) = **P**

Al invertir esa secuencia se obtiene la ruta:

### **P → B → D → F → V**

Costo total:

w(P,B) + w(B,D) + w(D,F) + w(F,V) = 520 + 220 + 180 + 390 = **1310 m** = L(V) ✔

![Ruta óptima](../resultados/graficas/ruta_optima_P_V.png)

---

## 7. Comprobaciones

**Conteo de operaciones:**
- Nodos seleccionados (extraídos): **8**.
- Relajaciones exitosas: **8**. Son las de A, B, C, D (950), D (740), E, F y V.
- Comparaciones que no mejoraron: **5**. Son C vía D (990), E vía D (1040), F vía C (1200), E vía F (1170) y V vía E (1370).

**Comparación con otras rutas.** Entre P y V hay 31 caminos simples. Los más baratos son:

| Ruta | Costo |
|---|---|
| **P–B–D–F–V** | **1310** |
| P–B–E–V | 1370 |
| P–B–D–E–V | 1390 |
| P–A–D–F–V | 1520 |
| P–B–D–F–E–V | 1520 |
| P–A–C–D–F–V | 1570 |
| P–A–C–F–V | 1590 |

La ruta de Dijkstra es la única de costo 1310, así que no hay empate.

**Verificación con el programa.** `python -m src.models.dijkstra` imprime la misma tabla, la misma ruta y el mismo costo:

```
Ruta: P -> B -> D -> F -> V
Costo total: 1310 m
Orden de selección: P, A, B, D, C, F, E, V
Nodos extraídos/seleccionados: 8
Relajaciones exitosas: 8
```

**Complejidad.** Con selección lineal, Dijkstra hace O(n²) operaciones para n vértices (Teorema 2 de clase). La versión con cola de prioridad (`heapq`) baja a O((n + m) log n), donde m es el número de aristas.
