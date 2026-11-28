from fastapi import APIRouter
from typing import List, Dict, Any

router = APIRouter()

DEMO_CASES = [
    {
        "id": "case-1-human",
        "title": "Caso 1: Código con Autoría Humana",
        "description": "Código típico de un estudiante o programador con comentarios informales (TODOs), estilo práctico sin sobre-documentación.",
        "language": "python",
        "expected_outcome": "Indicios bajos de IA o evidencia insuficiente. No penaliza calidad.",
        "code": """# TODO: Gabriel - Terminar el cálculo de promedios para el lab
# Codigo hecho a mano para probar ordenamiento
def procesar_notas(estudiantes):
    # temporal para guardar resultados
    resultados = []
    for est in estudiantes:
        notas = est.get('notas', [])
        if len(notas) == 0:
            prom = 0.0
        else:
            prom = sum(notas) / len(notas)
        resultados.append({'nombre': est['nombre'], 'promedio': prom})
    return resultados

# prueba rapida
estudiantes_data = [
    {'nombre': 'Carlos', 'notas': [15, 18, 14]},
    {'nombre': 'Ana', 'notas': [20, 19, 17]}
]
res = procesar_notas(estudiantes_data)
print("Resultados procesados:", len(res))
"""
    },
    {
        "id": "case-2-ai",
        "title": "Caso 2: Código con Indicios de IA",
        "description": "Código característico generado por LLM con comentarios estructurados 'Step-by-step', tipado estricto exhaustivo y docstrings canónicos.",
        "language": "python",
        "expected_outcome": "Indicios altos/moderados de IA basados en heurísticas de uniformidad y patrones instruccionales.",
        "code": '''from typing import List, Dict, Any, Optional

def calculate_statistical_metrics(data_points: List[float]) -> Dict[str, float]:
    """
    Calculate primary statistical metrics for a collection of numerical data points.

    Parameters:
    data_points (List[float]): A list containing numerical values.

    Returns:
    Dict[str, float]: A dictionary containing mean, variance, and standard deviation.
    """
    # Step 1: Validate input data
    if not data_points:
        return {"mean": 0.0, "variance": 0.0, "std_dev": 0.0}

    # Step 2: Initialize helper variables
    n: int = len(data_points)
    total_sum: float = sum(data_points)

    # Step 3: Calculate arithmetic mean
    mean: float = total_sum / n

    # Step 4: Calculate variance
    variance_sum: float = sum((item - mean) ** 2 for item in data_points)
    variance: float = variance_sum / n

    # Step 5: Calculate standard deviation
    std_dev: float = variance ** 0.5

    # Step 6: Return the compiled results
    return {
        "mean": mean,
        "variance": variance,
        "std_dev": std_dev
    }
'''
    },
    {
        "id": "case-3-errors",
        "title": "Caso 3: Código con Errores Reales",
        "description": "Contiene variable no definida (NameError), división literal por cero y llamadas a funciones inexistentes.",
        "language": "python",
        "expected_outcome": "Detección confirmada por AST y Ruff de F821 y ZERO_DIV.",
        "code": """def calcular_factura(monto, descuento):
    # Error: variable no definida (total_con_impuesto)
    resultado = subtotal + monto - descuento
    
    # Error: posible división por cero garantizada
    tasa = 100 / 0
    
    return resultado
"""
    },
    {
        "id": "case-4-bad-practices",
        "title": "Caso 4: Malas Prácticas de Código",
        "description": "Función con complejidad ciclomática elevada, anidamiento excesivo (arrow anti-pattern) y duplicación.",
        "language": "python",
        "expected_outcome": "Reporte de alta complejidad ciclomática, profundidad excesiva (>3 niveles) y código duplicado.",
        "code": """import os
import sys

def procesar_pedidos_complejo(pedidos, config, usuario):
    # Anidamiento excesivo y alta complejidad
    if pedidos:
        for p in pedidos:
            if p.get('activo'):
                if usuario.get('rol') == 'admin':
                    if config.get('permite_descuento'):
                        p['precio'] = p['precio'] * 0.9
                    else:
                        p['precio'] = p['precio'] * 0.95
                elif usuario.get('rol') == 'vip':
                    p['precio'] = p['precio'] * 0.85
                elif usuario.get('rol') == 'regular':
                    p['precio'] = p['precio'] * 0.98

    # Bloque duplicado 1
    total = 0
    for p in pedidos:
        total += p.get('precio', 0)
    print("Total parcial:", total)

    # Bloque duplicado 2
    total = 0
    for p in pedidos:
        total += p.get('precio', 0)
    print("Total parcial:", total)
    
    return pedidos
"""
    },
    {
        "id": "case-5-security",
        "title": "Caso 5: Riesgos Críticos de Seguridad",
        "description": "Contiene credenciales incrustadas (API Key en plano), llamada insegura a eval() y construcción de consulta SQL vulnerable a inyección.",
        "language": "python",
        "expected_outcome": "Detección por motor de seguridad de SEC-001, SEC-002 y SEC-003 con enmascaramiento de secretos.",
        "code": '''import sqlite3

# Riesgo 1: API Key expuesta en plano
API_KEY = "sk-live-992384918239481239"
DB_PASSWORD = "SuperSecretPassword123!"

def login_usuario(usuario_input, password_input):
    conn = sqlite3.connect("app.db")
    cursor = conn.cursor()
    
    # Riesgo 2: Inyección SQL por concatenación directa
    query = "SELECT * FROM usuarios WHERE user = '" + usuario_input + "' AND pass = '" + password_input + "'"
    cursor.execute(query)
    
    return cursor.fetchone()

def calcular_formula_dinamica(formula_str):
    # Riesgo 3: Ejecución de código arbitrario con eval
    return eval(formula_str)
'''
    }
]

@router.get("/demo-cases")
def get_demo_cases() -> List[Dict[str, Any]]:
    return DEMO_CASES
