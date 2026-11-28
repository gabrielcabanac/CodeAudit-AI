import React from 'react';
import { 
  Home, 
  Code, 
  Bot, 
  AlertTriangle, 
  CheckCircle2, 
  ShieldAlert, 
  FileText, 
  BookOpen, 
  Settings,
  Flame
} from 'lucide-react';

interface SidebarProps {
  currentTab: string;
  setCurrentTab: (tab: string) => void;
  health: any;
}

export const Sidebar: React.FC<SidebarProps> = ({ currentTab, setCurrentTab, health }) => {
  const menuItems = [
    { id: 'dashboard', label: 'Dashboard & Resultados', icon: Home },
    { id: 'editor', label: 'Auditar Código', icon: Code },
    { id: 'demo-lab', label: 'Laboratorio de Pruebas', icon: Flame },
    { id: 'findings', label: 'Visor de Hallazgos', icon: AlertTriangle },
    { id: 'methodology', label: 'Metodología', icon: BookOpen },
  ];

  return (
    <aside className="w-64 bg-[#0F172A] text-slate-300 flex flex-col justify-between shrink-0 h-screen sticky top-0 shadow-xl border-r border-slate-800">
      <div>
        {/* Brand / Logo */}
        <div className="p-6 flex items-center space-x-3 border-b border-slate-800">
          <div className="w-10 h-10 rounded-lg bg-gradient-to-tr from-[#1E3A5F] to-[#14B8A6] flex items-center justify-center text-white shadow-md">
            <svg className="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path strokeLinecap="round" strokeLinejoin="round" d="M10 20l4-16m4 4l4 4-4 4M6 16l-4-4 4-4" />
            </svg>
          </div>
          <div>
            <h1 className="font-bold text-white text-lg tracking-tight">CodeAudit AI</h1>
            <p className="text-xs text-[#14B8A6] font-medium">Auditoría Estática & IA</p>
          </div>
        </div>

        {/* Navigation */}
        <nav className="p-4 space-y-1">
          {menuItems.map((item) => {
            const Icon = item.icon;
            const isActive = currentTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setCurrentTab(item.id)}
                className={`w-full flex items-center space-x-3 px-4 py-3 rounded-lg text-sm font-medium transition-colors ${
                  isActive 
                    ? 'bg-[#1E3A5F] text-[#14B8A6] shadow-sm font-semibold' 
                    : 'text-slate-400 hover:bg-slate-800/60 hover:text-white'
                }`}
              >
                <Icon className={`w-5 h-5 ${isActive ? 'text-[#14B8A6]' : 'text-slate-400'}`} />
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>
      </div>

      {/* System Status Footprint */}
      <div className="p-4 border-t border-slate-800/80 bg-slate-900/50">
        <div className="text-xs font-semibold uppercase tracking-wider text-slate-500 mb-2">Estado del Sistema</div>
        <div className="space-y-2 text-xs">
          <div className="flex items-center justify-between">
            <span className="text-slate-400">Backend API</span>
            <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-[10px] font-medium ${
              health?.status === 'online' ? 'bg-emerald-950 text-emerald-400 border border-emerald-800' : 'bg-red-950 text-red-400'
            }`}>
              {health?.status === 'online' ? 'Conectado' : 'Desconectado'}
            </span>
          </div>

          <div className="flex items-center justify-between">
            <span className="text-slate-400">Motor Ruff</span>
            <span className="text-slate-200 font-mono text-[11px]">
              {health?.analyzers?.ruff ? 'Activo' : 'AST Nativo'}
            </span>
          </div>

          <div className="flex items-center justify-between">
            <span className="text-slate-400">Proveedor IA</span>
            <span className={`inline-flex items-center px-1.5 py-0.5 rounded text-[10px] ${
              health?.ai_provider?.configured ? 'bg-purple-950 text-purple-300' : 'bg-slate-800 text-slate-400'
            }`}>
              {health?.ai_provider?.configured ? 'Gemini Activo' : 'Modo Local'}
            </span>
          </div>
        </div>
        <div className="mt-3 pt-2 text-[10px] text-slate-500 text-center">
          UNI • SI806U • Ciclo 2026
        </div>
      </div>
    </aside>
  );
};
