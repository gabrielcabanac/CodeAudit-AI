import React, { useState } from 'react';
import Editor from '@monaco-editor/react';
import { Play, Trash2, Upload, FileCode, FolderArchive, Sparkles } from 'lucide-react';
import { apiService } from '../services/api';
import { AuditReport } from '../types';

interface CodeInputSectionProps {
  onAnalysisComplete: (report: AuditReport) => void;
  isLoading: boolean;
  setIsLoading: (val: boolean) => void;
}

export const CodeInputSection: React.FC<CodeInputSectionProps> = ({
  onAnalysisComplete,
  isLoading,
  setIsLoading,
}) => {
  const [mode, setMode] = useState<'editor' | 'files' | 'zip'>('editor');
  const [code, setCode] = useState<string>(`# CodeAudit AI - Ingresa o pega tu código aquí
def procesar_datos(lista):
    total = 0
    for elemento in lista:
        total += elemento
    return total
`);
  const [language, setLanguage] = useState<string>('python');
  const [selectedFiles, setSelectedFiles] = useState<File[]>([]);
  const [zipFile, setZipFile] = useState<File | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const handleAnalyze = async () => {
    setErrorMessage(null);
    setIsLoading(true);

    try {
      if (mode === 'editor') {
        const report = await apiService.analyzeCode(code, language, `code.${language === 'python' ? 'py' : 'js'}`);
        onAnalysisComplete(report);
      } else if (mode === 'files') {
        if (selectedFiles.length === 0) {
          throw new Error('Selecciona al menos un archivo para auditar.');
        }
        const report = await apiService.analyzeFiles(selectedFiles);
        onAnalysisComplete(report);
      } else if (mode === 'zip') {
        if (!zipFile) {
          throw new Error('Carga un archivo ZIP del proyecto.');
        }
        const report = await apiService.analyzeProjectZip(zipFile);
        onAnalysisComplete(report);
      }
    } catch (err: any) {
      setErrorMessage(err.message || 'Ocurrió un error inesperado al procesar.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      setSelectedFiles(Array.from(e.target.files));
    }
  };

  const handleZipChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setZipFile(e.target.files[0]);
    }
  };

  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
      {/* Header Tabs */}
      <div className="flex border-b border-slate-200 bg-slate-50/80 px-4 pt-3 gap-2">
        <button
          onClick={() => setMode('editor')}
          className={`flex items-center space-x-2 px-4 py-2.5 rounded-t-lg font-medium text-sm transition-colors ${
            mode === 'editor'
              ? 'bg-white border-t-2 border-t-[#14B8A6] text-slate-800 shadow-sm'
              : 'text-slate-500 hover:text-slate-700'
          }`}
        >
          <FileCode className="w-4 h-4 text-[#14B8A6]" />
          <span>Editor de Código</span>
        </button>

        <button
          onClick={() => setMode('files')}
          className={`flex items-center space-x-2 px-4 py-2.5 rounded-t-lg font-medium text-sm transition-colors ${
            mode === 'files'
              ? 'bg-white border-t-2 border-t-[#14B8A6] text-slate-800 shadow-sm'
              : 'text-slate-500 hover:text-slate-700'
          }`}
        >
          <Upload className="w-4 h-4 text-[#1E3A5F]" />
          <span>Archivos Individuales</span>
        </button>

        <button
          onClick={() => setMode('zip')}
          className={`flex items-center space-x-2 px-4 py-2.5 rounded-t-lg font-medium text-sm transition-colors ${
            mode === 'zip'
              ? 'bg-white border-t-2 border-t-[#14B8A6] text-slate-800 shadow-sm'
              : 'text-slate-500 hover:text-slate-700'
          }`}
        >
          <FolderArchive className="w-4 h-4 text-purple-600" />
          <span>Proyecto Completo (ZIP)</span>
        </button>
      </div>

      {/* Content depending on mode */}
      <div className="p-6">
        {errorMessage && (
          <div className="mb-4 p-3 bg-red-50 border border-red-200 text-red-700 rounded-lg text-sm flex items-center justify-between">
            <span>{errorMessage}</span>
            <button onClick={() => setErrorMessage(null)} className="text-red-500 font-bold">&times;</button>
          </div>
        )}

        {mode === 'editor' && (
          <div>
            <div className="flex justify-between items-center mb-3">
              <div className="flex items-center space-x-3">
                <label className="text-xs font-semibold text-slate-600 uppercase tracking-wider">Lenguaje:</label>
                <select
                  value={language}
                  onChange={(e) => setLanguage(e.target.value)}
                  className="bg-white border border-slate-300 text-slate-700 text-xs rounded-md px-3 py-1.5 focus:outline-none focus:ring-2 focus:ring-[#14B8A6]"
                >
                  <option value="python">Python (.py) - Soporte Completo</option>
                  <option value="javascript">JavaScript (.js / .jsx)</option>
                  <option value="typescript">TypeScript (.ts / .tsx)</option>
                </select>
              </div>

              <button
                onClick={() => setCode('')}
                className="flex items-center space-x-1 text-xs text-slate-500 hover:text-red-600 transition-colors"
              >
                <Trash2 className="w-3.5 h-3.5" />
                <span>Limpiar editor</span>
              </button>
            </div>

            <div className="h-80 border border-slate-300 rounded-lg overflow-hidden shadow-inner">
              <Editor
                height="100%"
                language={language}
                value={code}
                theme="vs-dark"
                onChange={(val) => setCode(val || '')}
                options={{
                  fontSize: 13,
                  minimap: { enabled: false },
                  scrollBeyondLastLine: false,
                  lineNumbers: 'on',
                  automaticLayout: true,
                }}
              />
            </div>
          </div>
        )}

        {mode === 'files' && (
          <div className="border-2 border-dashed border-slate-300 rounded-xl p-8 text-center bg-slate-50">
            <Upload className="w-12 h-12 text-slate-400 mx-auto mb-3" />
            <h3 className="font-semibold text-slate-800 mb-1">Cargar Archivos Fuente</h3>
            <p className="text-xs text-slate-500 mb-4">Soporta Python (.py), JavaScript (.js/.jsx) y TypeScript (.ts/.tsx)</p>
            
            <input
              type="file"
              multiple
              onChange={handleFileChange}
              id="file-upload"
              className="hidden"
            />
            <label
              htmlFor="file-upload"
              className="inline-flex items-center px-4 py-2 bg-[#1E3A5F] text-white text-xs font-medium rounded-lg cursor-pointer hover:bg-slate-800 transition"
            >
              Seleccionar Archivos
            </label>

            {selectedFiles.length > 0 && (
              <div className="mt-4 max-w-md mx-auto text-left bg-white p-3 rounded-lg border border-slate-200">
                <span className="text-xs font-bold text-slate-700 block mb-2">{selectedFiles.length} archivo(s) listos:</span>
                <ul className="text-xs text-slate-600 space-y-1">
                  {selectedFiles.map((f, i) => (
                    <li key={i} className="flex justify-between">
                      <span className="font-mono">{f.name}</span>
                      <span className="text-slate-400">{(f.size / 1024).toFixed(1)} KB</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}

        {mode === 'zip' && (
          <div className="border-2 border-dashed border-purple-200 rounded-xl p-8 text-center bg-purple-50/30">
            <FolderArchive className="w-12 h-12 text-purple-500 mx-auto mb-3" />
            <h3 className="font-semibold text-slate-800 mb-1">Auditar Proyecto en Archivo ZIP</h3>
            <p className="text-xs text-slate-500 mb-4 max-w-md mx-auto">
              Excluye automáticamente node_modules, .git, venv, archivos binarios y secretos. Extrae de forma segura para prevenir Zip Slip.
            </p>
            
            <input
              type="file"
              accept=".zip"
              onChange={handleZipChange}
              id="zip-upload"
              className="hidden"
            />
            <label
              htmlFor="zip-upload"
              className="inline-flex items-center px-4 py-2 bg-purple-600 text-white text-xs font-medium rounded-lg cursor-pointer hover:bg-purple-700 transition"
            >
              Seleccionar Archivo .ZIP
            </label>

            {zipFile && (
              <div className="mt-4 text-xs text-purple-900 bg-purple-100/60 inline-block px-3 py-1.5 rounded-full font-mono">
                {zipFile.name} ({(zipFile.size / (1024 * 1024)).toFixed(2)} MB)
              </div>
            )}
          </div>
        )}

        {/* Action Button */}
        <div className="mt-6 flex justify-end">
          <button
            onClick={handleAnalyze}
            disabled={isLoading}
            className={`flex items-center space-x-2 px-6 py-2.5 rounded-lg text-sm font-semibold text-white shadow-md transition-all ${
              isLoading
                ? 'bg-slate-400 cursor-not-allowed'
                : 'bg-gradient-to-r from-[#1E3A5F] to-[#14B8A6] hover:opacity-95 cursor-pointer'
            }`}
          >
            {isLoading ? (
              <>
                <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                <span>Analizando con AST y Linters...</span>
              </>
            ) : (
              <>
                <Play className="w-4 h-4 fill-white" />
                <span>Iniciar Auditoría de Código</span>
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
};
