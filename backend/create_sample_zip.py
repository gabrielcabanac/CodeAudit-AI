import zipfile
import os

zip_path = r"C:\Proy CodeAudi\CodeAudit-AI\samples\full_project\sample_project.zip"

files = {
    "main.py": """from utils import calcular_total, procesar_pago

def run():
    print("Iniciando sistema de pagos...")
    total = calcular_total([100, 200, 300])
    resultado = procesar_pago("user_123", total)
    print("Pago completado:", resultado)

if __name__ == '__main__':
    run()
""",
    "utils.py": """# Módulo de utilitarios con algunas malas prácticas intencionales

def calcular_total(precios):
    # Bloque duplicado
    subtotal = 0
    for p in precios:
        subtotal += p
    
    # Error potencial: variable no definida si está vacío
    if len(precios) == 0:
        return error_var
        
    return subtotal

def procesar_pago(usuario, monto):
    # Riesgo de seguridad: credencial fija
    API_SECRET = "sk_live_1234567890abcdef"
    
    # Riesgo de seguridad: eval dinámico
    check = eval("monto > 0")
    
    return {"status": "ok", "monto": monto}
""",
    "config.js": """// Archivo de configuración en JavaScript
const API_URL = "http://localhost:8000";
console.log("Cargando config...");

function checkStatus(status) {
    if (status == 200) {
        return true;
    }
    return false;
}
"""
}

with zipfile.ZipFile(zip_path, "w") as zf:
    for filename, content in files.items():
        zf.writestr(filename, content)

print("ZIP sample created successfully at:", zip_path)
