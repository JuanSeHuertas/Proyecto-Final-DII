# Análisis conceptual: Kruskal, Prim, Fleury y flujo máximo

**Proyecto final — Matemáticas Discretas II · Laboratorio 5**

El objetivo es explicar para qué sirve cada algoritmo y por qué **no todos resuelven el problema de camino mínimo**. Para eso se aplica cada uno al grafo del proyecto (o a un ejemplo pequeño).

Recordatorio: con **Dijkstra**, la ruta de menor costo de P a V es **P → B → D → F → V = 1310 m**.

---

## 1. Kruskal: árbol de expansión mínima

**Qué hace:** busca un **árbol de expansión mínima (AEM)**. Es un subgrafo que conecta **todos** los vértices, no tiene ciclos y su suma de pesos es la menor posible.

**Cómo funciona:**
1. Ordena las aristas de menor a mayor peso.
2. Recorre esa lista y agrega cada arista **si no forma un ciclo** con las que ya escogió.
3. Termina cuando tiene n − 1 aristas (7 aristas para 8 vértices).

**Aplicado a nuestro grafo:**

| Paso | Arista | Peso | ¿Se agrega? | Total |
|---|---|---|---|---|
| 1 | D–F | 180 | ✔ | 180 |
| 2 | B–D | 220 | ✔ | 400 |
| 3 | C–D | 250 | ✔ | 650 |
| 4 | E–F | 250 | ✔ | 900 |
| 5 | D–E | 300 | ✘ forma el ciclo D–E–F | — |
| 6 | P–A | 350 | ✔ | 1250 |
| 7 | E–V | 350 | ✔ | 1600 |
| 8 | F–V | 390 | ✘ forma el ciclo F–E–V | — |
| 9 | A–C | 400 | ✔ (7 aristas: termina) | **2000** |

**Árbol de expansión mínima:** {D–F, B–D, C–D, E–F, P–A, E–V, A–C}, con un costo total de **2000 m**.

**¿Resuelve el camino mínimo P–V? No.** Dentro del árbol solo hay un camino de P a V:
P → A → C → D → F → E → V = 350 + 400 + 250 + 180 + 250 + 350 = **1780 m**, que es más que los **1310 m** de Dijkstra.

Esto pasa porque Kruskal minimiza **la suma de todo el árbol** para conectar a todos, no la distancia entre dos vértices en particular. Por eso **Kruskal no reemplaza a Dijkstra**.

---

## 2. Prim: árbol de expansión mínima (otra forma)

**Qué hace:** encuentra el mismo tipo de árbol que Kruskal, pero lo construye de otra manera.

**Cómo funciona:**
1. Empieza en un vértice.
2. En cada paso agrega la **arista más barata que sale del árbol** hacia un vértice que todavía no está en el árbol.
3. Termina cuando el árbol tiene todos los vértices.

**Aplicado a nuestro grafo, empezando en P:**

| Paso | Arista escogida | Peso | Vértices en el árbol | Total |
|---|---|---|---|---|
| 1 | P–A | 350 | P, A | 350 |
| 2 | A–C | 400 | P, A, C | 750 |
| 3 | C–D | 250 | P, A, C, D | 1000 |
| 4 | D–F | 180 | + F | 1180 |
| 5 | D–B | 220 | + B | 1400 |
| 6 | F–E | 250 | + E | 1650 |
| 7 | E–V | 350 | + V | **2000** |

Prim llega al **mismo árbol y al mismo costo (2000 m)** que Kruskal. Como es el mismo árbol, ir de P a V dentro de él cuesta otra vez 1780 m. **Prim tampoco resuelve el camino mínimo.**

> Diferencia con Dijkstra: los dos crecen desde un vértice, pero Prim escoge la arista **más barata** que sale del árbol, mientras que Dijkstra escoge el vértice con la menor **distancia acumulada desde el origen**.

---

## 3. Fleury: recorrido euleriano

**Qué hace:** encuentra un **camino o circuito euleriano**, es decir, un recorrido que pasa por **cada arista exactamente una vez**. No le interesa la distancia.

**Condiciones de existencia** (grafo conexo):
- **Circuito euleriano:** todos los vértices tienen grado par.
- **Camino euleriano:** exactamente 2 vértices tienen grado impar, y el camino empieza en uno y termina en el otro.

**Cómo funciona:** empieza en un vértice válido y avanza borrando cada arista que usa. Siempre evita usar un **puente** (una arista cuya eliminación desconecta lo que falta por recorrer), a menos que no tenga otra opción.

**Comprobación en nuestro grafo:**

| Vértice | P | A | B | C | D | E | F | V |
|---|---|---|---|---|---|---|---|---|
| Grado | 2 | 3 | 3 | 3 | 5 | 4 | 4 | 2 |
| ¿Par? | ✔ | ✘ | ✘ | ✘ | ✘ | ✔ | ✔ | ✔ |

Hay **4 vértices de grado impar** (A, B, C y D). Por eso **no existe circuito euleriano ni camino euleriano** y Fleury no se puede aplicar a este grafo.

**¿Resuelve el camino mínimo? No.** Aunque existiera, un recorrido euleriano usa **las 13 aristas** (4760 m en total) porque su objetivo es **recorrer todas las aristas**, no llegar de P a V lo más barato posible.

---

## 4. Flujo máximo

**Qué hace:** en una **red** donde cada arista tiene una **capacidad** (cuánto puede pasar por ella), calcula la **mayor cantidad** que se puede enviar desde un origen S hasta un destino T.

**Ejemplo pequeño:** buses por hora que pueden salir del campus Príncipe (S) hacia Villa Campestre (T) pasando por dos puntos X e Y. Las capacidades son buses por hora, **no metros**.

| Arista (dirigida) | Capacidad |
|---|---|
| S → X | 10 |
| S → Y | 5 |
| X → Y | 15 |
| X → T | 5 |
| Y → T | 10 |

**Solución (método de caminos de aumento):**
1. S → X → T: se pueden enviar 5 (lo limita X → T). Flujo total = 5.
2. S → Y → T: se pueden enviar 5 (lo limita S → Y). Flujo total = 10.
3. S → X → Y → T: a S → X le quedan 5 y a Y → T le quedan 5, así que se envían 5. Flujo total = **15**.
4. No quedan más caminos con capacidad libre. **Flujo máximo = 15 buses por hora.**

**Comprobación con el corte mínimo:** las aristas que llegan a T suman 5 + 10 = 15, así que no puede pasar más de 15. El flujo máximo coincide con la capacidad del corte mínimo.

**¿Resuelve el camino mínimo? No.** El flujo máximo responde a "¿cuánto puede pasar?", no a "¿cuál es el camino más corto?". **Una capacidad no es una distancia.** El resultado reparte el flujo entre varios caminos a la vez en lugar de dar una sola ruta.

---

## 5. Resumen

| Algoritmo | Qué resuelve | ¿Da el camino mínimo de P a V? | Resultado en nuestro caso |
|---|---|---|---|
| **Dijkstra** | Camino de menor costo desde un origen (pesos ≥ 0) | **Sí** | P → B → D → F → V = **1310 m** |
| **Kruskal** | Árbol de expansión mínima (ordena aristas) | No | AEM de 2000 m; P → V en el árbol = 1780 m |
| **Prim** | Árbol de expansión mínima (crece desde un vértice) | No | El mismo AEM de 2000 m |
| **Fleury** | Recorrido que usa cada arista una vez | No | No existe: hay 4 vértices de grado impar |
| **Flujo máximo** | Máxima cantidad que se puede enviar de S a T | No | Ejemplo: 15 buses/hora; capacidad ≠ distancia |

**Conclusión:** de estos algoritmos, el único que resuelve el problema del proyecto es **Dijkstra**. Kruskal y Prim conectan **todos** los vértices con el menor costo total, Fleury busca **recorrer todas las aristas** y el flujo máximo mide **capacidad**. Cada uno responde una pregunta distinta sobre el grafo.
