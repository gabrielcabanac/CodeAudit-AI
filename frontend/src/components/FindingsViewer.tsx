import React, { useState } from 'react';
import { 
  AlertCircle, 
  AlertTriangle, 
  ShieldAlert, 
  Info, 
  Copy, 
  Check, 
  ChevronRight,
  Filter
} from 'lucide-react';
import { Finding, Severity, Category } from '../types';

interface FindingsViewerProps {
  findings: Finding[];
}

export const FindingsViewer: React.FC<FindingsViewerProps> = ({ findings }) => {
  const [selectedFinding, setSelectedFinding] = useState<Finding | null>(findings[0] || null);
  const [severityFilter, setSeverityFilter] = useState<string>('all');
  const [categoryFilter, setCategoryFilter] = useState<string>('all');
  const [copied, setCopied] = useState<boolean>(false);

  const filteredFindings = findings.filter(f => {
    if (severityFilter !== 'all' && f.severity !== severityFilter) return false;
    if (categoryFilter !== 'all' && f.category !== categoryFilter) return false;
    return true;
  });

  const handleCopyRecommendation = (text: string) => {
    navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const getSeverityBadge = (severity: Severity) => {
    const styles: Record<Severity, string> = {
      critical: 'bg-red-100 text-red-800 border-red-300',
      high: 'bg-orange-100 text-orange-800 border-orange-300',
      medium: 'bg-amber-100 text-amber-800 border-amber-300',
      low: 'bg-blue-100 text-blue-800 border-blue-300',
      info: 'bg-slate-100 text-slate-700 border-slate-300',
    };
    return (
      <span className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase border ${styles[severity] || styles.info}`}>
        {severity}
      </span>
    );
  };

  return (
    <div className="space-y-4">
      {/* Filters Bar */}
      <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center space-x-2 text-xs font-semibold text-slate-600">
          <Filter className="w-4 h-4 text-slate-400" />
          <span>Filtros:</span>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <select
            value={severityFilter}
            onChange={(e) => setSeverityFilter(e.target.value)}
            className="text-xs bg-slate-50 border border-slate-300 rounded-md px-3 py-1.5 text-slate-700"
          >
            <option value="all">Todas las Severidades</option>
            <option value="critical">Crítica</option>
            <option value="high">Alta</option>
            <option value="medium">Media</option>
            <option value="low">Baja</option>
            <option value="info">Info</option>
          </select>

          <select
            value={categoryFilter}
            onChange={(e) => setCategoryFilter(e.target.value)}
            className="text-xs bg-slate-50 border border-slate-300 rounded-md px-3 py-1.5 text-slate-700"
          >
            <option value="all">Todas las Categorías</option>
            <option value="error">Errores</option>
            <option value="security">Seguridad</option>
            <option value="bad_practice">Malas Prácticas</option>
            <option value="maintainability">Mantenibilidad</option>
            <option value="readability">Legibilidad</option>
          </select>

          <span className="text-xs text-slate-400">
            {filteredFindings.length} de {findings.length} hallazgo(s)
          </span>
        </div>
      </div>

      {/* Main Grid: Table (left) & Detail (right) */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Table View */}
        <div className="lg:col-span-7 bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
          <div className="overflow-x-auto max-h-[600px] overflow-y-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 text-slate-600 border-b border-slate-200 uppercase font-semibold sticky top-0">
                <tr>
                  <th className="px-4 py-3">Ubicación</th>
                  <th className="px-3 py-3">Severidad</th>
                  <th className="px-3 py-3">Regla</th>
                  <th className="px-4 py-3">Descripción</th>
                  <th className="px-3 py-3"></th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {filteredFindings.length === 0 ? (
                  <tr>
                    <td colSpan={5} className="px-4 py-8 text-center text-slate-400">
                      No se encontraron hallazgos con los filtros seleccionados.
                    </td>
                  </tr>
                ) : (
                  filteredFindings.map((f) => {
                    const isSelected = selectedFinding?.id === f.id;
                    return (
                      <tr
                        key={f.id}
                        onClick={() => setSelectedFinding(f)}
                        className={`cursor-pointer transition-colors ${
                          isSelected ? 'bg-slate-100 font-medium' : 'hover:bg-slate-50/70'
                        }`}
                      >
                        <td className="px-4 py-3 font-mono text-[11px] text-slate-600">
                          {f.file}:{f.line || '-'}
                        </td>
                        <td className="px-3 py-3">{getSeverityBadge(f.severity)}</td>
                        <td className="px-3 py-3 font-mono text-[11px] text-slate-500">{f.rule}</td>
                        <td className="px-4 py-3 text-slate-800 line-clamp-1">{f.title}</td>
                        <td className="px-3 py-3 text-right">
                          <ChevronRight className={`w-4 h-4 text-slate-400 ${isSelected ? 'text-[#14B8A6]' : ''}`} />
                        </td>
                      </tr>
                    );
                  })
                )}
              </tbody>
            </table>
          </div>
        </div>

        {/* Detail Panel */}
        <div className="lg:col-span-5 bg-white rounded-xl border border-slate-200 shadow-sm p-6 flex flex-col justify-between">
          {selectedFinding ? (
            <div className="space-y-4">
              <div>
                <div className="flex items-center space-x-2 mb-1">
                  {getSeverityBadge(selectedFinding.severity)}
                  <span className="text-xs bg-slate-100 text-slate-600 px-2 py-0.5 rounded font-mono">
                    {selectedFinding.rule}
                  </span>
                  <span className="text-xs text-slate-400">vía {selectedFinding.source}</span>
                </div>
                <h3 className="text-base font-bold text-slate-900 mt-2">{selectedFinding.title}</h3>
                <p className="text-xs font-mono text-slate-500 mt-0.5">
                  Archivo: {selectedFinding.file} {selectedFinding.line ? `| Línea ${selectedFinding.line}` : ''}
                </p>
              </div>

              {/* Code snippet if present */}
              {selectedFinding.original_code && (
                <div className="bg-slate-900 text-slate-200 p-3 rounded-lg text-xs font-mono overflow-x-auto border border-slate-800">
                  <span className="text-[10px] text-slate-500 uppercase block mb-1">Fragmento de Código Afectado:</span>
                  <code>{selectedFinding.original_code}</code>
                </div>
              )}

              {/* Technical Consequence */}
              <div className="bg-amber-50/60 border border-amber-200 rounded-lg p-3">
                <span className="text-[11px] font-bold text-amber-800 uppercase block mb-0.5">Consecuencia Técnica:</span>
                <p className="text-xs text-amber-900">{selectedFinding.consequence}</p>
              </div>

              {/* Recommendation */}
              <div className="bg-emerald-50/60 border border-emerald-200 rounded-lg p-3">
                <div className="flex justify-between items-center mb-1">
                  <span className="text-[11px] font-bold text-emerald-800 uppercase">Solución Recomendada:</span>
                  <button
                    onClick={() => handleCopyRecommendation(selectedFinding.recommendation)}
                    className="flex items-center space-x-1 text-[11px] text-emerald-700 hover:text-emerald-900 font-medium cursor-pointer"
                  >
                    {copied ? <Check className="w-3.5 h-3.5" /> : <Copy className="w-3.5 h-3.5" />}
                    <span>{copied ? 'Copiado' : 'Copiar'}</span>
                  </button>
                </div>
                <p className="text-xs text-emerald-950">{selectedFinding.recommendation}</p>
              </div>
            </div>
          ) : (
            <div className="text-center py-12 text-slate-400 text-xs">
              Selecciona un hallazgo de la tabla para ver su diagnóstico completo.
            </div>
          )}

          <div className="pt-4 border-t border-slate-100 text-[11px] text-slate-400 text-center">
            Los hallazgos son generados exclusivamente a partir de las herramientas activas.
          </div>
        </div>
      </div>
    </div>
  );
};
