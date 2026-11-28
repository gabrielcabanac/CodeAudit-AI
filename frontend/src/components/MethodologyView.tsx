import React from 'react';
import { BookOpen, Layers, CheckCircle2, ShieldAlert, Cpu } from 'lucide-react';

export const MethodologyView: React.FC = () => {
  return (
    <div className="space-y-6 max-w-4xl mx-auto">
      <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
        <h2 className="text-xl font-bold text-slate-900 mb-2">Metodología de Auditoría de CodeAudit AI</h2>
        <p className="text-xs text-slate-600 leading-relaxed">
          Diseñado bajo los estándares del curso SI806U (Desarrollo Adaptativo e Integración de Software) en la Universidad Nacional de Ingeniería.
          Combina análisis estático determinista (AST + Linters) con evaluación heurística y modelos LLM desacoplados.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* AST */}
        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
          <div className="flex items-center space-x-2 text-[#1E3A5F] font-bold text-sm mb-2">
            <Cpu className="w-4 h-4 text-[#14B8A6]" />
            <span>1. Análisis Sintáctico (Python AST)</span>
          </div>
          <p className="text-xs text-slate-600 leading-relaxed">
            Parsea el código en un Árbol de Sintaxis Abstracta (Abstract Syntax Tree). Permite validar sintaxis real (SyntaxError),
            resolución de símbolos en la pila de ámbitos (NameError) y expresiones directas de división por cero.
          </p>
        </div>

        {/* Linters & Ruff */}
        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
          <div className="flex items-center space-x-2 text-[#1E3A5F] font-bold text-sm mb-2">
            <Layers className="w-4 h-4 text-orange-500" />
            <span>2. Linters Estáticos (Ruff)</span>
          </div>
          <p className="text-xs text-slate-600 leading-relaxed">
            Ejecuta de forma segura reglas estándar de calidad: Pyflakes (F), Bugbear (B), y Bandit (S).
            Identifica importaciones no utilizadas, argumentos inválidos y llamadas de riesgo.
          </p>
        </div>

        {/* Quality Rules */}
        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
          <div className="flex items-center space-x-2 text-[#1E3A5F] font-bold text-sm mb-2">
            <CheckCircle2 className="w-4 h-4 text-emerald-600" />
            <span>3. Complejidad Ciclomática y DRY</span>
          </div>
          <p className="text-xs text-slate-600 leading-relaxed">
            Calcula la métrica de McCabe de caminos de ejecución independientes en funciones, nivel de anidamiento máximo
            y similitud de bloques de instrucciones para alertar duplicación de código.
          </p>
        </div>

        {/* Security Engine */}
        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
          <div className="flex items-center space-x-2 text-[#1E3A5F] font-bold text-sm mb-2">
            <ShieldAlert className="w-4 h-4 text-red-600" />
            <span>4. Auditoría de Seguridad & Secretos</span>
          </div>
          <p className="text-xs text-slate-600 leading-relaxed">
            Audita patrones de credenciales o API Keys incrustadas (enmascarando su valor en UI y reportes),
            construcción vulnerable de consultas SQL y ejecuciones dinámicas con eval().
          </p>
        </div>
      </div>

      {/* Quality Formula */}
      <div className="bg-slate-900 text-white p-6 rounded-xl shadow-md">
        <h3 className="text-sm font-bold text-[#14B8A6] uppercase tracking-wider mb-2">
          Fórmula del Índice de Calidad (0 - 100)
        </h3>
        <code className="text-xs font-mono block bg-slate-950 p-3 rounded border border-slate-800 text-slate-300 mb-3">
          Índice = max(0, 100 - (Puntos_Penalización / (Líneas_Efectivas / 50)))
        </code>
        <ul className="text-xs text-slate-400 space-y-1 list-disc pl-4">
          <li><strong>Errores confirmados (Sintaxis/NameError):</strong> -15 puntos</li>
          <li><strong>Riesgos de seguridad (SQLi, eval, secretos):</strong> -12 puntos</li>
          <li><strong>Malas prácticas y complejidad alta:</strong> -2 a -5 puntos</li>
          <li><strong>Indicios de IA:</strong> NO penaliza la calidad técnica del código.</li>
        </ul>
      </div>
    </div>
  );
};
