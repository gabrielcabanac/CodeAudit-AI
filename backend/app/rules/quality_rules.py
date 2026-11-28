import re
import ast
from typing import List, Dict, Any
from app.models.schemas import Finding, Category, Severity, Certainty

class CodeQualityRulesEngine:
    """
    Motor propio de reglas de calidad, seguridad, legibilidad y mantenibilidad.
    Analiza tanto patrones estructurales en AST como patrones léxicos para Python, JS y TS.
    """
    def __init__(self):
        pass

    def analyze_python(self, code: str, filename: str) -> List[Finding]:
        findings: List[Finding] = []
        lines = code.splitlines()

        # 1. Reglas de Seguridad (Regex de secretos y patrones críticos)
        findings.extend(self._check_security_patterns(lines, filename))

        # 2. Análisis estructural de complejidad y anidamiento (AST)
        try:
            tree = ast.parse(code, filename=filename)
            findings.extend(self._check_ast_quality(tree, lines, filename))
        except Exception:
            pass

        # 3. Detección de duplicación de líneas
        findings.extend(self._check_duplication(lines, filename))

        return findings

    def analyze_generic(self, code: str, filename: str, language: str) -> List[Finding]:
        """Analizador léxico de reglas de calidad para JS/TS y otros lenguajes"""
        findings: List[Finding] = []
        lines = code.splitlines()
        findings.extend(self._check_security_patterns(lines, filename))
        findings.extend(self._check_js_ts_patterns(lines, filename, language))
        findings.extend(self._check_duplication(lines, filename))
        return findings

    def _check_security_patterns(self, lines: List[str], filename: str) -> List[Finding]:
        findings = []
        # Patrones de secretos/credenciales
        secret_patterns = [
            (r'(?i)(api[_-]?key|secret|password|token|auth_token|secret_key)\s*=\s*["\']([a-zA-Z0-9_\-\.]{8,})["\']', "SEC-001", "Credencial o API Key incrustada"),
            (r'(?i)eval\s*\((.*)\)', "SEC-002", "Uso inseguro de eval()"),
            (r'(?i)(SELECT|INSERT|UPDATE|DELETE)\s+.*(\+|%|\.format|f[\"\']).*', "SEC-003", "Construcción insegura de consulta SQL")
        ]

        for idx, line in enumerate(lines, 1):
            for pattern, rule_id, title in secret_patterns:
                match = re.search(pattern, line)
                if match:
                    # Enmascarar secretos si se detectan
                    masked_line = line
                    if rule_id == "SEC-001":
                        val = match.group(2)
                        masked_val = val[:2] + "*" * (len(val) - 4) + val[-2:] if len(val) > 4 else "****"
                        masked_line = line.replace(val, masked_val)

                    desc = "Se detectó un patrón sensible en el código fuente."
                    consequence = "Riesgo crítico de seguridad."
                    recommendation = "Revisar y corregir."
                    
                    if rule_id == "SEC-001":
                        desc = "Se detectó lo que parece ser una contraseña o clave API asignada directamente en el código."
                        consequence = "Cualquier persona con acceso al código o historial git obtendrá acceso a los recursos autenticados."
                        recommendation = "Extraer el valor a una variable de entorno o servicio de gestión de secretos (Key Vault, .env fuera del repo)."
                    elif rule_id == "SEC-002":
                        desc = "Se utiliza la función eval(), que ejecuta cualquier expresión de cadena en el contexto actual."
                        consequence = "Permite ejecución remota de código (RCE) si la entrada es manipulada o proviene de un usuario."
                        recommendation = "Reemplazar eval con analizadores específicos como ast.literal_eval() o lógica condicional estricta."
                    elif rule_id == "SEC-003":
                        desc = "La consulta SQL se concatena directamente con variables o cadenas dinámicas."
                        consequence = "Vulnerabilidad a inyección SQL (SQL Injection), permitiendo extracción o borrado de la base de datos."
                        recommendation = "Utilizar consultas preparadas con parámetros vinculados (prepared statements) o un ORM seguro."

                    findings.append(Finding(
                        id=f"{rule_id}-{idx}",
                        category=Category.SECURITY,
                        severity=Severity.HIGH if rule_id in ["SEC-001", "SEC-002", "SEC-003"] else Severity.MEDIUM,
                        certainty=Certainty.POTENTIAL if rule_id == "SEC-003" else Certainty.CONFIRMED,
                        file=filename,
                        line=idx,
                        column=match.start() + 1,
                        rule=rule_id,
                        title=title,
                        description=desc,
                        consequence=consequence,
                        recommendation=recommendation,
                        source="CodeAudit Security Engine",
                        original_code=masked_line.strip()
                    ))
        return findings

    def _check_ast_quality(self, tree: ast.AST, lines: List[str], filename: str) -> List[Finding]:
        findings = []

        class QualityVisitor(ast.NodeVisitor):
            def __init__(self):
                self.results = []

            def visit_FunctionDef(self, node: ast.FunctionDef):
                # 1. Función demasiado larga (> 35 líneas)
                func_length = (node.end_lineno or node.lineno) - node.lineno
                if func_length > 35:
                    self.results.append(Finding(
                        id=f"BP-LEN-{node.lineno}",
                        category=Category.MAINTAINABILITY,
                        severity=Severity.MEDIUM,
                        certainty=Certainty.CONFIRMED,
                        file=filename,
                        line=node.lineno,
                        column=node.col_offset + 1,
                        rule="FUNC_TOO_LONG",
                        title=f"Función '{node.name}' excesivamente extensa",
                        description=f"La función contiene {func_length} líneas, superando el límite recomendado de 35.",
                        consequence="Dificulta la legibilidad, comprensión y pruebas unitarias aisladas de la función.",
                        recommendation="Dividir la función en submódulos o métodos auxiliares con responsabilidades únicas (SRP).",
                        source="CodeAudit Quality Engine",
                        original_code=f"def {node.name}(...): ({func_length} líneas)"
                    ))

                # 2. Complejidad ciclomática aproximada (ramas if, for, while, try, bool_op)
                complexity = 1
                for child in ast.walk(node):
                    if isinstance(child, (ast.If, ast.For, ast.While, ast.ExceptHandler, ast.With)):
                        complexity += 1
                    elif isinstance(child, ast.BoolOp):
                        complexity += len(child.values) - 1

                if complexity > 7:
                    self.results.append(Finding(
                        id=f"BP-COMPLEX-{node.lineno}",
                        category=Category.MAINTAINABILITY,
                        severity=Severity.HIGH if complexity > 12 else Severity.MEDIUM,
                        certainty=Certainty.CONFIRMED,
                        file=filename,
                        line=node.lineno,
                        column=node.col_offset + 1,
                        rule="HIGH_COMPLEXITY",
                        title=f"Alta complejidad ciclomática en '{node.name}' (CC = {complexity})",
                        description=f"La función presenta {complexity} caminos de ejecución independientes.",
                        consequence="Multiplica exponencialmente los casos de prueba necesarios e incrementa la tasa de errores no previstos.",
                        recommendation="Aplicar refactorización por extracción de métodos o polimorfismo para simplificar la lógica condicional.",
                        source="CodeAudit Quality Engine",
                        original_code=f"def {node.name}(...): CC={complexity}"
                    ))

                # 3. Anidamiento excesivo
                max_depth = self._calculate_max_depth(node)
                if max_depth > 3:
                    self.results.append(Finding(
                        id=f"BP-NEST-{node.lineno}",
                        category=Category.READABILITY,
                        severity=Severity.MEDIUM,
                        certainty=Certainty.CONFIRMED,
                        file=filename,
                        line=node.lineno,
                        column=node.col_offset + 1,
                        rule="DEEP_NESTING",
                        title=f"Anidamiento excesivo en '{node.name}' ({max_depth} niveles)",
                        description=f"Se identificaron estructuras condicionales o de bucle anidadas hasta una profundidad de {max_depth}.",
                        consequence="Código difícil de seguir mentalmente ('código flecha' o Arrow Anti-pattern).",
                        recommendation="Utilizar cláusulas de guarda ('guard clauses') y retornos tempranos para aplanar el flujo.",
                        source="CodeAudit Quality Engine",
                        original_code=f"def {node.name}(...): Anidamiento max={max_depth}"
                    ))

                self.generic_visit(node)

            def _calculate_max_depth(self, node: ast.AST, current_depth: int = 0) -> int:
                max_d = current_depth
                for child in ast.iter_child_nodes(node):
                    if isinstance(child, (ast.If, ast.For, ast.While, ast.Try)):
                        d = self._calculate_max_depth(child, current_depth + 1)
                        if d > max_d:
                            max_d = d
                    else:
                        d = self._calculate_max_depth(child, current_depth)
                        if d > max_d:
                            max_d = d
                return max_d

        visitor = QualityVisitor()
        visitor.visit(tree)
        findings.extend(visitor.results)
        return findings

    def _check_duplication(self, lines: List[str], filename: str) -> List[Finding]:
        findings = []
        # Normalizar líneas quitando espacios y comentarios
        clean_lines = [(idx + 1, l.strip()) for idx, l in enumerate(lines) if len(l.strip()) > 15 and not l.strip().startswith(("#", "//", "/*"))]
        
        # Bloques de 3 líneas consecutivas duplicadas
        seen_blocks: Dict[str, int] = {}
        for i in range(len(clean_lines) - 2):
            block = "\n".join([clean_lines[i][1], clean_lines[i+1][1], clean_lines[i+2][1]])
            lineno = clean_lines[i][0]
            if block in seen_blocks:
                orig_line = seen_blocks[block]
                findings.append(Finding(
                    id=f"BP-DUP-{lineno}",
                    category=Category.MAINTAINABILITY,
                    severity=Severity.LOW,
                    certainty=Certainty.POTENTIAL,
                    file=filename,
                    line=lineno,
                    column=1,
                    rule="CODE_DUPLICATION",
                    title="Posible bloque de código duplicado",
                    description=f"Se detectó un bloque de instrucciones idéntico o muy similar al que aparece en la línea {orig_line}.",
                    consequence="Viola el principio DRY (Don't Repeat Yourself). Cambios futuros en la lógica requerirán correcciones manuales en múltiples lugares.",
                    recommendation="Extraer la secuencia común a una función reutilizable o componente modular.",
                    source="CodeAudit Quality Engine",
                    original_code=clean_lines[i][1]
                ))
                break  # Solo reportar una vez por archivo para no saturar
            else:
                seen_blocks[block] = lineno
        return findings

    def _check_js_ts_patterns(self, lines: List[str], filename: str, language: str) -> List[Finding]:
        findings = []
        for idx, line in enumerate(lines, 1):
            # console.log olvidado
            if "console.log(" in line:
                findings.append(Finding(
                    id=f"BP-JS-LOG-{idx}",
                    category=Category.BAD_PRACTICE,
                    severity=Severity.INFO,
                    certainty=Certainty.CONFIRMED,
                    file=filename,
                    line=idx,
                    column=line.find("console.log") + 1,
                    rule="NO_CONSOLE",
                    title="Uso de console.log en código de producción",
                    description="Se detectó una llamada a console.log.",
                    consequence="Puede degradar el rendimiento y exponer datos de depuración en la consola del navegador.",
                    recommendation="Remover console.log o reemplazar con un logger configurable.",
                    source="CodeAudit JS Analyzer",
                    original_code=line.strip()
                ))
            # == en lugar de ===
            if re.search(r'[^=!]==[^=]', line):
                findings.append(Finding(
                    id=f"BP-JS-EQ-{idx}",
                    category=Category.BAD_PRACTICE,
                    severity=Severity.LOW,
                    certainty=Certainty.CONFIRMED,
                    file=filename,
                    line=idx,
                    column=1,
                    rule="EQEQEQ",
                    title="Uso de igualdad no estricta (==)",
                    description="Se utiliza el operador '==' en lugar del operador de igualdad estricta '==='.",
                    consequence="Puede provocar coerción de tipos inesperada y bugs sutiles en tiempo de ejecución.",
                    recommendation="Utilizar '===' y '!==' para comparaciones estrictas sin conversión automática de tipos.",
                    source="CodeAudit JS Analyzer",
                    original_code=line.strip()
                ))
        return findings
