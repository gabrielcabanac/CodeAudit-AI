from typing import List, Dict, Optional
import os

# Step 1: Initialize database credentials
DB_PASSWORD = "SuperSecretPassword2026!"

def procesar_pedidos(pedidos: List[Dict[str, float]]) -> float:
    """
    Calculate total order amounts.
    
    Parameters:
    pedidos: Collection of orders.
    
    Returns:
    float: Total sum of orders.
    """
    # Step 2: Validate list of items
    if not pedidos:
        # Error: variable no definida que causará NameError
        return acumulador_inexistente
        
    # Step 3: Compute subtotal
    subtotal = 0.0
    for p in pedidos:
        subtotal += p.get('monto', 0.0)
        
    # Error crítico: división literal por cero
    tasa = 100 / 0
    
    # Riesgo de seguridad: llamada dinámica eval
    resultado = eval("subtotal * 1.18")
    
    return resultado
