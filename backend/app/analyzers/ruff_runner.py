import json
import subprocess
import tempfile
import os
import sys
from typing import List
from app.models.schemas import Finding, Category, Severity, Certainty

class RuffAnalyzer:
    """
    Wrapper seguro para el linter de alto rendimiento Ruff.
    Ejecuta el análisis invocando subprocess con listas de argumentos controladas (sin shell=True).
    """
    def __init__(self):
        self.available = self._check_availability()

    def _check_availability(self) -> bool:
        try:
            res = subprocess.run([sys.executable, "-m", "ruff", "--version"], capture_output=True, text=True, timeout=5)
            return res.returncode == 0
        except Exception:
            return False

    def analyze(self, code: str, filename: str = "snippet.py") -> List[Finding]:
        if not self.available:
            return []

        findings: List[Finding] = []
        
        # Escribir temporalmente en un archivo seguro
        with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False, encoding="utf-8") as tmp:
            tmp.write(code)
            tmp_path = tmp.name

        try:
            # Ejecutar ruff check con salida JSON
            # Activamos reglas E (errores pycodestyle), F (Pyflakes), B (flake8-bugbear), S (flake8-bandit para seguridad)
            cmd = [
                sys.executable, "-m", "ruff", "check",
                tmp_path,
                "--select=E,F,B,S,W,C90,SIM",
                "--output-format=json"
            ]
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            # Ruff devuelve código 1 si encuentra problemas de lint
            if res.stdout.strip():
                try:
                    ruff_issues = json.loads(res.stdout)
                    lines = code.splitlines()
                    for item in ruff_issues:
                        code_rule = item.get("code", "")
                        raw_message = item.get("message", "")
                        message = self._translate_message(code_rule, raw_message)
                        loc = item.get("location", {})
                        lineno = loc.get("row", 1)
                        col = loc.get("column", 1)

                        # Mapear severidad y categoría según prefijo de regla
                        category = Category.BAD_PRACTICE
                        severity = Severity.MEDIUM
                        certainty = Certainty.CONFIRMED

                        if code_rule.startswith("F8") or code_rule.startswith("E9"):
                            category = Category.ERROR
                            severity = Severity.HIGH
                        elif code_rule.startswith("S"):  # Bandit Security
                            category = Category.SECURITY
                            severity = Severity.HIGH if code_rule in ["S102", "S608", "S105", "S106"] else Severity.MEDIUM
                        elif code_rule.startswith("B"):  # Bugbear
                            category = Category.BAD_PRACTICE
                            severity = Severity.MEDIUM
                        elif code_rule.startswith("F4"): # Unused import
                            category = Category.BAD_PRACTICE
                            severity = Severity.LOW

                        # Si es sólo espacio en blanco en línea vacía (W293), severidad informativa/baja
                        if code_rule == "W293":
                            severity = Severity.INFO

                        # Extract original code
                        original_code = None
                        if 1 <= lineno <= len(lines):
                            original_code = lines[lineno - 1]

                        findings.append(Finding(
                            id=f"RUFF-{code_rule}-{lineno}-{col}",
                            category=category,
                            severity=severity,
                            certainty=certainty,
                            file=filename,
                            line=lineno,
                            column=col,
                            rule=code_rule,
                            title=self._translate_title(code_rule),
                            description=message,
                            consequence=self._infer_consequence(code_rule, message),
                            recommendation=self._infer_recommendation(code_rule, item.get("fix")),
                            source="Ruff Linter",
                            original_code=original_code
                        ))
                except json.JSONDecodeError:
                    pass

        except Exception as ex:
            # Fallback seguro sin interrumpir la ejecución
            pass
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

        return findings

    def _translate_title(self, rule: str) -> str:
        translations = {
            "F401": "Importación no utilizada",
            "F841": "Variable local asignada pero no utilizada",
            "F821": "Variable o símbolo no definido",
            "S105": "Posible contraseña incrustada en el código",
            "S106": "Posible contraseña en llamada a función",
            "S102": "Uso inseguro de exec()",
            "S307": "Uso inseguro de eval()",
            "S608": "Posible inyección SQL",
            "W293": "Línea en blanco con espacios innecesarios",
            "W291": "Espacios en blanco al final de la línea",
            "E501": "Línea excede el límite de longitud"
        }
        return translations.get(rule, f"Regla Ruff {rule}")

    def _translate_message(self, rule: str, msg: str) -> str:
        if rule == "F401":
            # ej: `typing.Optional` imported but unused
            import_name = msg.split()[0] if msg else "Módulo"
            return f"El elemento {import_name} fue importado pero nunca se utiliza en el archivo."
        if rule == "F841":
            var_name = msg.split()[2] if len(msg.split()) > 2 else "La variable"
            return f"La variable local {var_name} fue asignada pero nunca se lee ni utiliza."
        if rule == "S105":
            return "Se detectó una posible contraseña asignada como valor literal en una constante."
        if rule == "S307":
            return "El uso de la función estándar eval() representa un riesgo crítico de seguridad."
        if rule == "W293":
            return "La línea está en blanco pero contiene caracteres de espacio en blanco innecesarios."
        if rule == "W291":
            return "Espacios en blanco al final de la línea que afectan el estilo PEP 8."
        if rule == "F821":
            return "Se hace referencia a un nombre o variable que no existe en el ámbito."
        return msg

    def _infer_consequence(self, rule: str, msg: str) -> str:
        if rule.startswith("F821"):
            return "Provoca NameError en tiempo de ejecución al acceder a un nombre inexistente."
        if rule.startswith("F401"):
            return "Sobrecarga innecesariamente el espacio de nombres y consume memoria adicional."
        if rule.startswith("S102"):
            return "El uso de exec() permite ejecución arbitraria de código no confiable."
        if rule.startswith("S105") or rule.startswith("S106"):
            return "Exposición involuntaria de secretos o credenciales en el repositorio de código."
        if rule.startswith("S608"):
            return "Vulnerabilidad a inyección SQL (SQLi) por concatenación directa de parámetros."
        return "Afecta la calidad, legibilidad o mantenibilidad del código."

    def _infer_recommendation(self, rule: str, fix: any) -> str:
        if fix and isinstance(fix, dict) and fix.get("message"):
            return fix.get("message")
        if rule.startswith("F401"):
            return "Eliminar la importación no utilizada o usar el símbolo en el módulo."
        if rule.startswith("S105"):
            return "Mover la credencial a una variable de entorno segura o gestor de secretos."
        if rule.startswith("S608"):
            return "Utilizar consultas parametrizadas u ORM seguro en lugar de formateo de cadenas."
        return "Revisar y refactorizar el fragmento siguiendo las directrices del estándar PEP 8."
