from app.services.orchestrator import AnalysisOrchestrator

orchestrator = AnalysisOrchestrator()

code_test = """from typing import List, Dict, Optional
import os

# Step 1: Initialize database credentials
DB_PASSWORD = "SuperSecretPassword2026!"

def procesar_pedidos(pedidos: List[Dict[str, float]]) -> float:
    \"\"\"
    Calculate total order amounts.
    
    Parameters:
    pedidos: Collection of orders.
    
    Returns:
    float: Total sum of orders.
    \"\"\"
    # Step 2: Validate list of items
    if not pedidos:
        # Error: variable no definida que causara NameError
        return acumulador_inexistente
        
    # Step 3: Compute subtotal
    subtotal = 0.0
    for p in pedidos:
        subtotal += p.get('monto', 0.0)
        
    # Error critico: division literal por cero
    tasa = 100 / 0
    
    # Riesgo de seguridad: llamada dinamica eval
    resultado = eval("subtotal * 1.18")
    
    return resultado
"""

report = orchestrator.analyze_single_snippet(code_test, 'python', 'pedidos_demo.py')

print('=== REPORTE GENERADO REAL ===')
print(f'Calidad: {report.quality_metric.score}/100')
print(f'Errores confirmados: {report.quality_metric.confirmed_errors}')
print(f'Riesgos de seguridad: {report.quality_metric.security_risks}')
print(f'Indicios de IA: {report.ai_assessment.classification} (Score heuristico: {report.ai_assessment.heuristic_score}/100)')
print('\nHallazgos:')
for f in report.findings:
    print(f'- [{f.severity.value.upper()}] Linea {f.line}: {f.title} ({f.rule}) via {f.source}')
