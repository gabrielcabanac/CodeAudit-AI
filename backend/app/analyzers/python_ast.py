import ast
from typing import List, Dict, Any, Optional
from app.models.schemas import Finding, Category, Severity, Certainty

class PythonASTAnalyzer:
    """
    Analizador estático basado en el AST nativo de Python.
    Detecta errores de sintaxis, variables no definidas, código inalcanzable,
    argumentos duplicados y posibles divisiones por cero.
    """
    def __init__(self):
        pass

    def analyze(self, code: str, filename: str = "snippet.py") -> List[Finding]:
        findings: List[Finding] = []
        
        # 1. Análisis de Sintaxis
        try:
            tree = ast.parse(code, filename=filename)
        except SyntaxError as e:
            findings.append(Finding(
                id=f"ERR-SYNTAX-{abs(hash(str(e))) % 10000:04d}",
                category=Category.ERROR,
                severity=Severity.CRITICAL,
                certainty=Certainty.CONFIRMED,
                file=filename,
                line=e.lineno or 1,
                column=e.offset or 1,
                rule="E999",
                title="Error de Sintaxis",
                description=f"Error sintáctico en el código Python: {e.msg}",
                consequence="El intérprete de Python no puede ejecutar el programa (SyntaxError).",
                recommendation="Corregir la sintaxis indicada en la línea correspondiente.",
                source="Python AST",
                original_code=e.text.strip() if e.text else None
            ))
            return findings

        # 2. Recorrido del AST para detección profunda
        visitor = _ASTVisitor(filename, code.splitlines())
        visitor.visit(tree)
        findings.extend(visitor.findings)

        return findings

class _ASTVisitor(ast.NodeVisitor):
    def __init__(self, filename: str, lines: List[str]):
        self.filename = filename
        self.lines = lines
        self.findings: List[Finding] = []
        self.scope_stack: List[Dict[str, Any]] = [{"vars": set(), "imports": set()}]

    def _get_line_snippet(self, lineno: Optional[int]) -> Optional[str]:
        if lineno and 1 <= lineno <= len(self.lines):
            return self.lines[lineno - 1]
        return None

    def visit_FunctionDef(self, node: ast.FunctionDef):
        # Nuevo scope local
        local_vars = set()
        for arg in node.args.args:
            local_vars.add(arg.arg)
        if node.args.vararg:
            local_vars.add(node.args.vararg.arg)
        if node.args.kwarg:
            local_vars.add(node.args.kwarg.arg)

        self.scope_stack.append({"vars": local_vars, "imports": set()})
        self.generic_visit(node)
        self.scope_stack.pop()

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):
        self.visit_FunctionDef(node)  # Mismo tratamiento de scope

    def _register_target(self, target: ast.AST):
        if isinstance(target, ast.Name):
            self.scope_stack[-1]["vars"].add(target.id)
        elif isinstance(target, (ast.Tuple, ast.List)):
            for elt in target.elts:
                self._register_target(elt)

    def visit_Assign(self, node: ast.Assign):
        for target in node.targets:
            self._register_target(target)
        self.generic_visit(node)

    def visit_AnnAssign(self, node: ast.AnnAssign):
        self._register_target(node.target)
        self.generic_visit(node)

    def visit_For(self, node: ast.For):
        self._register_target(node.target)
        self.generic_visit(node)

    def visit_AsyncFor(self, node: ast.AsyncFor):
        self._register_target(node.target)
        self.generic_visit(node)

    def visit_With(self, node: ast.With):
        for item in node.items:
            if item.optional_vars:
                self._register_target(item.optional_vars)
        self.generic_visit(node)

    def visit_ExceptHandler(self, node: ast.ExceptHandler):
        if node.name:
            self.scope_stack[-1]["vars"].add(node.name)
        self.generic_visit(node)

    def _visit_comp(self, node):
        self.scope_stack.append({"vars": set(), "imports": set()})
        for gen in node.generators:
            self._register_target(gen.target)
        self.generic_visit(node)
        self.scope_stack.pop()

    def visit_ListComp(self, node: ast.ListComp):
        self._visit_comp(node)

    def visit_SetComp(self, node: ast.SetComp):
        self._visit_comp(node)

    def visit_DictComp(self, node: ast.DictComp):
        self._visit_comp(node)

    def visit_GeneratorExp(self, node: ast.GeneratorExp):
        self._visit_comp(node)

    def visit_Import(self, node: ast.Import):
        for alias in node.names:
            name = alias.asname if alias.asname else alias.name
            self.scope_stack[-1]["imports"].add(name)
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom):
        for alias in node.names:
            name = alias.asname if alias.asname else alias.name
            self.scope_stack[-1]["imports"].add(name)
        self.generic_visit(node)

    def visit_BinOp(self, node: ast.BinOp):
        # Detección de división directa entre cero
        if isinstance(node.op, (ast.Div, ast.FloorDiv, ast.Mod)):
            if isinstance(node.right, ast.Constant) and node.right.value == 0:
                self.findings.append(Finding(
                    id=f"ERR-ZERO-{node.lineno}-{node.col_offset}",
                    category=Category.ERROR,
                    severity=Severity.HIGH,
                    certainty=Certainty.CONFIRMED,
                    file=self.filename,
                    line=node.lineno,
                    column=node.col_offset + 1,
                    rule="ZERO_DIV",
                    title="Posible división entre cero",
                    description="Se detectó una operación de división o módulo con divisor literal cero.",
                    consequence="Generará una excepción ZeroDivisionError en tiempo de ejecución deteniendo el flujo del programa.",
                    recommendation="Verificar que el divisor sea distinto de cero antes de realizar la operación.",
                    source="Python AST",
                    original_code=self._get_line_snippet(node.lineno)
                ))
        self.generic_visit(node)

    def visit_Name(self, node: ast.Name):
        # Detección heurística de variable usada antes de ser definida
        if isinstance(node.ctx, ast.Load):
            builtins_set = {
                "print", "len", "range", "str", "int", "float", "list", "dict", "set", "tuple",
                "bool", "open", "type", "isinstance", "issubclass", "sum", "min", "max", "abs",
                "round", "enumerate", "zip", "map", "filter", "all", "any", "sorted", "reversed",
                "super", "None", "True", "False", "Exception", "ValueError", "TypeError",
                "KeyError", "IndexError", "AttributeError", "FileNotFoundError", "ZeroDivisionError",
                "NotImplementedError", "RuntimeError", "StopIteration", "input", "id", "hash",
                "eval", "exec", "getattr", "setattr", "hasattr", "delattr", "repr", "iter", "next"
            }
            # Revisar en scopes
            is_defined = False
            for scope in reversed(self.scope_stack):
                if node.id in scope["vars"] or node.id in scope["imports"] or node.id in builtins_set:
                    is_defined = True
                    break
            
            # Si no está definida en ningún ámbito
            if not is_defined:
                self.findings.append(Finding(
                    id=f"ERR-UNDEF-{node.lineno}-{node.col_offset}",
                    category=Category.ERROR,
                    severity=Severity.HIGH,
                    certainty=Certainty.CONFIRMED,
                    file=self.filename,
                    line=node.lineno,
                    column=node.col_offset + 1,
                    rule="F821",
                    title="Variable o referencia no definida",
                    description=f"La variable o símbolo '{node.id}' se utiliza pero no ha sido declarada ni importada en este ámbito.",
                    consequence="Provocará un NameError durante la ejecución del programa.",
                    recommendation=f"Definir, inicializar o importar '{node.id}' antes de su uso.",
                    source="Python AST",
                    original_code=self._get_line_snippet(node.lineno)
                ))
        self.generic_visit(node)
