import React, { useState, useEffect } from 'react';
import { Flame, Play, Bot, AlertCircle, Shield, CheckCircle2 } from 'lucide-react';
import { apiService } from '../services/api';
import { DemoCase, AuditReport } from '../types';

interface DemoLabProps {
  onSelectReport: (report: AuditReport) => void;
  setIsLoading: (val: boolean) => void;
}

export const DemoLab: React.FC<DemoLabProps> = ({ onSelectReport, setIsLoading }) => {
  const [demoCases, setDemoCases] = useState<DemoCase[]>([]);
  const [loadingCases, setLoadingCases] = useState<boolean>(true);
  const [activeCaseId, setActiveCaseId] = useState<string | null>(null);

  useEffect(() => {
    apiService.getDemoCases()
      .then(cases => setDemoCases(cases))
      .catch(err => console.error(err))
      .finally(() => setLoadingCases(false));
  }, []);

  const handleRunDemo = async (demo: DemoCase) => {
    setActiveCaseId(demo.id);
    setIsLoading(true);
    try {
      const report = await apiService.analyzeCode(demo.code, demo.language, `${demo.id}.py`);
      onSelectReport(report);
    } catch (err) {
      alert('Error al ejecutar caso: ' + err);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gradient-to-r from-[#1E3A5F] to-[#0F172A] text-white p-6 rounded-xl shadow-sm">
        <div className="flex items-center space-x-3 mb-2">
          <div className="p-2 bg-amber-500/20 text-amber-400 rounded-lg">
            <Flame className="w-6 h-6" />
          </div>
          <div>
            <h2 className="text-xl font-bold">Laboratorio de Pruebas & Demostración</h2>
            <p className="text-xs text-slate-300">
              Casos preconfigurados con código real para verificar en vivo los tres requerimientos del curso SI806U.
            </p>
          </div>
        </div>
      </div>

      {/* Cards List */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {demoCases.map((c) => (
          <div key={c.id} className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm flex flex-col justify-between hover:border-[#14B8A6] transition">
            <div>
              <div className="flex justify-between items-start mb-2">
                <h3 className="font-bold text-slate-900 text-sm">{c.title}</h3>
                <span className="text-[10px] uppercase font-mono px-2 py-0.5 bg-slate-100 text-slate-600 rounded">
                  {c.language}
                </span>
              </div>
              <p className="text-xs text-slate-600 mb-3">{c.description}</p>
              
              <div className="bg-slate-50 border border-slate-200 rounded p-2.5 mb-4">
                <span className="text-[10px] font-bold uppercase text-slate-500 block mb-0.5">Resultado Esperado:</span>
                <span className="text-xs text-slate-700 font-medium">{c.expected_outcome}</span>
              </div>
            </div>

            <button
              onClick={() => handleRunDemo(c)}
              className="w-full flex items-center justify-center space-x-2 px-4 py-2 bg-[#1E3A5F] text-white text-xs font-semibold rounded-lg hover:bg-slate-800 transition cursor-pointer"
            >
              <Play className="w-3.5 h-3.5 fill-white" />
              <span>Ejecutar Análisis Real de este Caso</span>
            </button>
          </div>
        ))}
      </div>
    </div>
  );
};
