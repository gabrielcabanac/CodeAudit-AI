# METODOLOGÍA DE AUDITORÍA Y EVALUACIÓN

## 1. Detección de Indicios de IA
El análisis de procedencia del código es un problema probabilístico abierto. Por ello, CodeAudit AI implementa un sistema híbrido con salvaguardas metodológicas:

> **Advertencia Metodológica Permanente:**  
> "El análisis de procedencia del código es orientativo. No constituye una prueba definitiva de que un programa haya sido generado por inteligencia artificial. Existe la posibilidad de falsos positivos y falsos negativos."

### Criterios Heurísticos Transparentes:
1. **Comentarios Explicativos Paso a Paso:** Los modelos de IA suelen generar comentarios del tipo `# Step 1: Initialize...` o `# Aquí calculamos...`.
2. **Anotaciones de Tipos Exhaustivas:** Firmas de funciones con type hints completos en todos los argumentos y retornos.
3. **Densidad de Docstrings:** Bloques estructurados de documentación estilo Google o Sphinx presentes de forma sistemática.
4. **Marcadores Informales Humanos:** La presencia de comentarios como `# TODO`, `# FIXME`, o `# hack temporal` reduce significativamente la probabilidad de IA.

---

## 2. Detección Estática de Errores
Se basa en dos niveles complementarios:
- **Análisis Sintáctico Directo:** El módulo nativo `ast` de Python genera el AST. Cualquier fallo de gramática detiene el parsing y se clasifica como `CRITICAL - CONFIRMED`.
- **Resolución de Nombres en Ámbitos:** El visitor rastrea la pila de scopes (global, funciones, clases) para comprobar si un identificador fue declarado antes de ser cargado.
- **Ruff Linter:** Ejecuta reglas de Pyflakes (`F821`, `F401`) y Bugbear (`B`) con localización exacta de fila y columna.

---

## 3. Malas Prácticas y Calidad de Código
- **Complejidad Ciclomática (McCabe):** Mide la cantidad de caminos independientes en una función contando nodos condicionales (`if`, `for`, `while`, `except`, operadores booleanos). Funciones con $CC > 7$ reciben advertencia; con $CC > 12$ se catalogan como alta complejidad.
- **Profundidad de Anidamiento:** Detecta el antipatrón de flecha (*Arrow Anti-Pattern*) cuando la indentación de bloques condicionales supera 3 niveles.
- **Principio DRY (Duplicación):** Compara bloques consecutivos de instrucciones normalizadas detectando secuencias idénticas en diferentes puntos del archivo.

---

## 4. Fórmula del Índice de Calidad (0 - 100)
Para evitar que proyectos grandes sean penalizados injustamente solo por su tamaño, se utiliza una fórmula ponderada basada en densidad de defectos:

$$\text{Índice} = \max\left(0, 100 - \frac{\text{Puntos de Penalización}}{\max(50, \text{Líneas}) / 50}\right)$$

### Ponderaciones:
- Error confirmado (Sintaxis / `NameError`): **15 puntos**
- Riesgo de seguridad (SQLi / `eval` / Credencial expuesta): **12 puntos**
- Error potencial / Mala práctica media: **4 - 5 puntos**
- Mala práctica menor / Info: **2 puntos**

*Nota: La clasificación de IA NO influye en la penalización de calidad técnica.*
