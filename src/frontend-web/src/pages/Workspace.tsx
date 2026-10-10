import React, { useCallback, useState } from 'react';
import { CodeEditor } from '../components/CodeEditor';
import { Terminal } from '../components/Terminal';
import { FileExplorer } from '../components/FileExplorer';
import { useWorkspaceStore } from '../store/workspaceStore';
import { executionService } from '../services/executionService';
import { useAuthStore } from '../store/authStore';
import { useNavigate } from 'react-router-dom';

const LANGUAGES = [
  { value: 'cpp-basic', label: 'C++17 (g++ -O2)', ext: 'cpp', icon: '⚡' },
  { value: 'python-ds', label: 'Python 3.11 (K8s Engine)', ext: 'py', icon: '🐍' },
  { value: 'go-sys', label: 'Go 1.22 (K8s Engine)', ext: 'go', icon: '🐹' },
  { value: 'rust-sys', label: 'Rust 1.78 (Cargo)', ext: 'rs', icon: '🦀' },
  { value: 'node-js', label: 'Node.js 20 (V8)', ext: 'js', icon: '🟩' },
  { value: 'python-wasm', label: 'Python 3.11 (In-Browser WASM)', ext: 'py', icon: '🌐' },
];

export const Workspace: React.FC = () => {
  const navigate = useNavigate();
  const { user } = useAuthStore();
  const {
    code, setCode, language, setLanguage,
    stdin, setStdin,
    appendTerminalOutput, clearTerminal,
    executionState, setExecutionState, executionError, setExecutionError,
    activeFileId, files, addFile, removeFile, renameFile, setActiveFileId, updateFileContent,
  } = useWorkspaceStore();

  const [activeActivityTab, setActiveActivityTab] = useState<'explorer' | 'search' | 'git' | 'extensions' | 'settings'>('explorer');
  const [activeBottomTab, setActiveBottomTab] = useState<'terminal' | 'stdin' | 'output' | 'problems'>('terminal');
  const [cursorPos] = useState({ line: 1, col: 1 });
  const [showAppsMenu, setShowAppsMenu] = useState(false);

  const handleRunCode = useCallback(async () => {
    if (executionState === 'executing' || executionState === 'queued') return;

    clearTerminal();
    setExecutionState('queued');
    setExecutionError(null);
    setActiveBottomTab('terminal');

    appendTerminalOutput(`\x1b[36m[*] Initializing isolated execution container (${language})...\x1b[0m\r\n`);

    const cb = {
      onStatus: (msg: string) => appendTerminalOutput(`\x1b[33m[status] ${msg}\x1b[0m\r\n`),
      onStdout: (data: string) => appendTerminalOutput(data),
      onStderr: (data: string) => appendTerminalOutput(`\x1b[31m${data}\x1b[0m\r\n`),
      onStateChange: (state: 'queued' | 'executing' | 'completed' | 'error') => setExecutionState(state),
      onDone: (exitCode: number) => {
        appendTerminalOutput(`\r\n\x1b[32m[+] Process finished with exit code ${exitCode}\x1b[0m\r\n`);
      },
      onError: (msg: string) => {
        setExecutionError(msg);
        appendTerminalOutput(`\r\n\x1b[31m[-] Execution Error: ${msg}\x1b[0m\r\n`);
      },
    };

    if (language === 'python-wasm') {
      await executionService.runWasm(language, code, stdin, cb);
    } else {
      await executionService.runCode(code, language, stdin, cb);
    }
  }, [code, language, stdin, executionState, clearTerminal, setExecutionState, setExecutionError, appendTerminalOutput]);

  const handleCancel = useCallback(() => {
    executionService.cancel();
    setExecutionState('idle');
    appendTerminalOutput('\r\n\x1b[33m[!] Execution aborted by user.\x1b[0m\r\n');
  }, [setExecutionState, appendTerminalOutput]);

  const handleStdinInput = useCallback((data: string) => {
    executionService.sendStdin(data);
  }, []);

  const handleEditorChange = useCallback((val: string | undefined) => {
    const newCode = val || '';
    setCode(newCode);
    if (activeFileId) {
      updateFileContent(activeFileId, newCode);
    }
  }, [activeFileId, setCode, updateFileContent]);

  const isRunning = executionState === 'executing' || executionState === 'queued';
  const currentLangObj = LANGUAGES.find(l => l.value === language) || LANGUAGES[0];
  const activeFile = files.find(f => f.id === activeFileId);

  return (
    <div className="flex flex-col h-screen bg-[#1e1e1e] text-[#cccccc] font-sans select-none overflow-hidden">
      
      {/* ── VS Code Title Bar ── */}
      <div className="h-9 bg-[#323233] border-b border-[#252526] px-3 flex items-center justify-between text-xs text-[#969696] shrink-0">
        {/* Left Menubar */}
        <div className="flex items-center gap-3">
          <button
            onClick={() => navigate('/')}
            className="flex items-center gap-1.5 px-2 py-0.5 rounded hover:bg-[#3c3c3d] text-[#8ab4f8] font-semibold transition-colors"
            title="Return to Google Classroom Hub"
          >
            <span>🎓</span>
            <span>Classroom</span>
          </button>
          
          <button
            onClick={() => navigate('/arena')}
            className="flex items-center gap-1.5 px-2 py-0.5 rounded hover:bg-[#3c3c3d] text-[#c58af9] font-semibold transition-colors"
            title="Open CTF & CP Arena"
          >
            <span>🏆</span>
            <span>Arena</span>
          </button>

          <div className="h-3 w-[1px] bg-[#454545]"></div>

          <div className="hidden sm:flex items-center gap-2 text-[#cccccc]">
            <span className="hover:bg-[#3c3c3d] px-1.5 py-0.5 rounded cursor-pointer">File</span>
            <span className="hover:bg-[#3c3c3d] px-1.5 py-0.5 rounded cursor-pointer">Edit</span>
            <span className="hover:bg-[#3c3c3d] px-1.5 py-0.5 rounded cursor-pointer">Selection</span>
            <span className="hover:bg-[#3c3c3d] px-1.5 py-0.5 rounded cursor-pointer">View</span>
            <span className="hover:bg-[#3c3c3d] px-1.5 py-0.5 rounded cursor-pointer">Run</span>
            <span className="hover:bg-[#3c3c3d] px-1.5 py-0.5 rounded cursor-pointer">Terminal</span>
          </div>
        </div>

        {/* Center Title Display */}
        <div className="hidden md:flex items-center gap-2 text-[#969696]">
          <span>{activeFile ? activeFile.name : 'solution.cpp'}</span>
          <span>—</span>
          <span className="font-semibold text-[#cccccc]">Ace 2.0 Dev Code-Workspace (VS Code Engine)</span>
        </div>

        {/* Right Run & Control Tools */}
        <div className="flex items-center gap-2">
          {/* Execution Environment Selector */}
          <select
            value={language}
            onChange={(e) => setLanguage(e.target.value)}
            className="bg-[#252526] border border-[#3c3c3d] text-[#e8eaed] rounded px-2 py-0.5 text-xs outline-none cursor-pointer hover:border-[#007acc] transition-colors"
          >
            {LANGUAGES.map((l) => (
              <option key={l.value} value={l.value}>
                {l.icon} {l.label}
              </option>
            ))}
          </select>

          {/* Run / Stop Button */}
          {isRunning ? (
            <button
              onClick={handleCancel}
              className="bg-[#d73a49] hover:bg-[#cb2431] text-white px-3 py-0.5 rounded flex items-center gap-1 font-bold text-xs shadow transition-colors"
            >
              <span>⏹</span> Stop
            </button>
          ) : (
            <button
              onClick={handleRunCode}
              className="bg-[#0e639c] hover:bg-[#1177bb] text-white px-3 py-0.5 rounded flex items-center gap-1 font-bold text-xs shadow transition-colors"
            >
              <span>▶</span> Run Code
            </button>
          )}

          {/* Apps 9-dots matrix */}
          <div className="relative">
            <button
              onClick={() => setShowAppsMenu(!showAppsMenu)}
              className="p-1 rounded hover:bg-[#3c3c3d] text-[#969696] hover:text-white"
              title="Apps Launcher"
            >
              <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 24 24">
                <path d="M6 10c-1.1 0-2 .9-2 2s.9 2 2 2 2-.9 2-2-.9-2-2-2zm12 0c-1.1 0-2 .9-2 2s.9 2 2 2 2-.9 2-2-.9-2-2-2zm-6 0c-1.1 0-2 .9-2 2s.9 2 2 2 2-.9 2-2-.9-2-2-2zM6 4c-1.1 0-2 .9-2 2s.9 2 2 2 2-.9 2-2-.9-2-2-2zm12 0c-1.1 0-2 .9-2 2s.9 2 2 2 2-.9 2-2-.9-2-2-2zm-6 0c-1.1 0-2 .9-2 2s.9 2 2 2 2-.9 2-2-.9-2-2-2zm-6 12c-1.1 0-2 .9-2 2s.9 2 2 2 2-.9 2-2-.9-2-2-2zm12 0c-1.1 0-2 .9-2 2s.9 2 2 2 2-.9 2-2-.9-2-2-2zm-6 0c-1.1 0-2 .9-2 2s.9 2 2 2 2-.9 2-2-.9-2-2-2z"/>
              </svg>
            </button>
            {showAppsMenu && (
              <div className="absolute right-0 mt-1 w-56 bg-[#252526] border border-[#454545] rounded-lg p-2 shadow-2xl z-50">
                <div onClick={() => { setShowAppsMenu(false); navigate('/'); }} className="px-3 py-2 rounded hover:bg-[#3c3c3d] cursor-pointer text-xs flex items-center gap-2">
                  <span>🎓</span> Classroom Hub
                </div>
                <div onClick={() => { setShowAppsMenu(false); navigate('/arena'); }} className="px-3 py-2 rounded hover:bg-[#3c3c3d] cursor-pointer text-xs flex items-center gap-2">
                  <span>🏆</span> CTF / CP Arena
                </div>
                <div onClick={() => { setShowAppsMenu(false); navigate('/exams'); }} className="px-3 py-2 rounded hover:bg-[#3c3c3d] cursor-pointer text-xs flex items-center gap-2">
                  <span>⏱</span> Monitored Exams
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* ── Main Workspace Body (Activity Bar + Sidebar + Editor + Panel) ── */}
      <div className="flex flex-1 overflow-hidden">
        
        {/* 1. Left Vertical VS Code Activity Bar (48px) */}
        <div className="w-12 bg-[#333333] border-r border-[#252526] flex flex-col justify-between items-center py-2 shrink-0">
          <div className="flex flex-col items-center gap-4 w-full">
            {/* Explorer icon */}
            <button
              onClick={() => setActiveActivityTab('explorer')}
              className={`w-10 h-10 flex items-center justify-center rounded transition-colors relative ${
                activeActivityTab === 'explorer' ? 'text-white border-l-2 border-[#007acc] bg-[#252526]' : 'text-[#858585] hover:text-white'
              }`}
              title="Explorer (Ctrl+Shift+E)"
            >
              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.75" d="M8 7v8a2 2 0 002 2h6M8 7V5a2 2 0 012-2h4.586a1 1 0 01.707.293l4.414 4.414a1 1 0 01.293.707V15a2 2 0 01-2 2h-2M8 7H6a2 2 0 00-2 2v10a2 2 0 002 2h8a2 2 0 002-2v-2" />
              </svg>
            </button>

            {/* Search icon */}
            <button
              onClick={() => setActiveActivityTab('search')}
              className={`w-10 h-10 flex items-center justify-center rounded transition-colors ${
                activeActivityTab === 'search' ? 'text-white border-l-2 border-[#007acc] bg-[#252526]' : 'text-[#858585] hover:text-white'
              }`}
              title="Search (Ctrl+Shift+F)"
            >
              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.75" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
            </button>

            {/* Source Control Git icon */}
            <button
              onClick={() => setActiveActivityTab('git')}
              className={`w-10 h-10 flex items-center justify-center rounded transition-colors ${
                activeActivityTab === 'git' ? 'text-white border-l-2 border-[#007acc] bg-[#252526]' : 'text-[#858585] hover:text-white'
              }`}
              title="Source Control"
            >
              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.75" d="M10 20l4-16m4 4l4 4-4 4M6 16l-4-4 4-4" />
              </svg>
            </button>

            {/* Extensions icon */}
            <button
              onClick={() => setActiveActivityTab('extensions')}
              className={`w-10 h-10 flex items-center justify-center rounded transition-colors ${
                activeActivityTab === 'extensions' ? 'text-white border-l-2 border-[#007acc] bg-[#252526]' : 'text-[#858585] hover:text-white'
              }`}
              title="Extensions (Pyodide, GCC, RustAnalyzer)"
            >
              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.75" d="M4 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2V6zM14 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zM14 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z" />
              </svg>
            </button>
          </div>

          <div className="flex flex-col items-center gap-3">
            <button
              onClick={() => setActiveActivityTab('settings')}
              className="w-10 h-10 flex items-center justify-center text-[#858585] hover:text-white transition-colors"
              title="Settings"
            >
              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.75" d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.75" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
              </svg>
            </button>
            <div className="w-6 h-6 rounded-full bg-[#007acc] text-white flex items-center justify-center font-bold text-[10px]">
              {user?.displayName?.charAt(0) || 'U'}
            </div>
          </div>
        </div>

        {/* 2. Side Bar: EXPLORER (240px) */}
        <div className="w-60 bg-[#252526] border-r border-[#1e1e1e] flex flex-col shrink-0">
          <div className="px-4 py-2.5 flex items-center justify-between text-[11px] font-bold tracking-wider uppercase text-[#bbbbbb] border-b border-[#1e1e1e]">
            <span>Explorer: Workspace</span>
            <div className="flex items-center gap-1.5 text-[#858585]">
              <span className="hover:text-white cursor-pointer" title="New File">+</span>
              <span className="hover:text-white cursor-pointer" title="Refresh">↻</span>
            </div>
          </div>

          <div className="flex-1 overflow-y-auto">
            <FileExplorer
              files={files}
              activeFileId={activeFileId}
              onSelectFile={(id) => setActiveFileId(id)}
              onAddFile={(file) => addFile(file)}
              onRemoveFile={(id) => removeFile(id)}
              onRenameFile={(id, name) => renameFile(id, name)}
            />
          </div>

          {/* Outline / Dependencies Footer */}
          <div className="border-t border-[#1e1e1e] p-2 text-[11px] text-[#858585] space-y-1">
            <div className="font-semibold text-[#cccccc] flex items-center justify-between">
              <span>ACTIVE COMPILER</span>
              <span className="text-[#8ab4f8] font-mono">{currentLangObj.ext.toUpperCase()}</span>
            </div>
            <div className="text-[10px] text-gray-400">
              Host: Zero-Trust K8s Sandbox
            </div>
          </div>
        </div>

        {/* 3. Central Editor & Bottom Panel */}
        <div className="flex-1 flex flex-col min-w-0 bg-[#1e1e1e]">
          
          {/* Monaco Top Tabs */}
          <div className="h-9 bg-[#2d2d2d] flex items-center border-b border-[#252526] overflow-x-auto shrink-0">
            {files.map((f) => {
              const isActive = f.id === activeFileId;
              return (
                <div
                  key={f.id}
                  onClick={() => setActiveFileId(f.id)}
                  className={`h-full px-4 flex items-center gap-2 text-xs border-r border-[#252526] cursor-pointer transition-colors ${
                    isActive
                      ? 'bg-[#1e1e1e] text-white border-t-2 border-t-[#007acc]'
                      : 'bg-[#2d2d2d] text-[#969696] hover:bg-[#323233] hover:text-[#cccccc]'
                  }`}
                >
                  <span className="text-[11px] text-[#8ab4f8]">
                    {f.name.endsWith('.py') ? '🐍' : f.name.endsWith('.cpp') ? '⚡' : f.name.endsWith('.go') ? '🐹' : '📄'}
                  </span>
                  <span>{f.name}</span>
                </div>
              );
            })}
          </div>

          {/* Monaco Editor Container */}
          <div className="flex-1 min-h-0 relative">
            <CodeEditor
              language={language}
              value={code}
              onChange={handleEditorChange}
            />
          </div>

          {/* 4. Bottom Panel: Terminal & I/O */}
          <div className="h-64 border-t border-[#252526] bg-[#1e1e1e] flex flex-col shrink-0">
            
            {/* Panel Tabs Header */}
            <div className="h-8 bg-[#252526] border-b border-[#1e1e1e] px-3 flex items-center justify-between text-xs text-[#969696]">
              <div className="flex items-center gap-4">
                <button
                  onClick={() => setActiveBottomTab('terminal')}
                  className={`py-1 uppercase font-semibold text-[11px] tracking-wider transition-colors border-b-2 ${
                    activeBottomTab === 'terminal'
                      ? 'text-white border-[#007acc]'
                      : 'border-transparent hover:text-[#cccccc]'
                  }`}
                >
                  Terminal
                </button>
                <button
                  onClick={() => setActiveBottomTab('stdin')}
                  className={`py-1 uppercase font-semibold text-[11px] tracking-wider transition-colors border-b-2 ${
                    activeBottomTab === 'stdin'
                      ? 'text-white border-[#007acc]'
                      : 'border-transparent hover:text-[#cccccc]'
                  }`}
                >
                  Standard Input (Stdin)
                </button>
                <button
                  onClick={() => setActiveBottomTab('problems')}
                  className={`py-1 uppercase font-semibold text-[11px] tracking-wider transition-colors border-b-2 ${
                    activeBottomTab === 'problems'
                      ? 'text-white border-[#007acc]'
                      : 'border-transparent hover:text-[#cccccc]'
                  }`}
                >
                  Problems (0)
                </button>
                <button
                  onClick={() => setActiveBottomTab('output')}
                  className={`py-1 uppercase font-semibold text-[11px] tracking-wider transition-colors border-b-2 ${
                    activeBottomTab === 'output'
                      ? 'text-white border-[#007acc]'
                      : 'border-transparent hover:text-[#cccccc]'
                  }`}
                >
                  Execution Logs
                </button>
              </div>

              <div className="flex items-center gap-2">
                <button
                  onClick={clearTerminal}
                  className="px-2 py-0.5 rounded hover:bg-[#3c3c3d] text-[#969696] hover:text-white text-xs"
                  title="Clear Console"
                >
                  Clear
                </button>
              </div>
            </div>

            {/* Panel Content */}
            <div className="flex-1 min-h-0">
              {activeBottomTab === 'terminal' && (
                <div className="h-full w-full">
                  <Terminal onInput={handleStdinInput} />
                </div>
              )}

              {activeBottomTab === 'stdin' && (
                <div className="h-full flex flex-col p-2 bg-[#1e1e1e]">
                  <div className="text-[11px] text-[#969696] mb-1">
                    Feed inputs into standard input (`cin` / `sys.stdin.read` / `bufio.Reader`):
                  </div>
                  <textarea
                    value={stdin}
                    onChange={(e) => setStdin(e.target.value)}
                    placeholder="Enter test inputs here (e.g. integer lines or testcase blocks)..."
                    className="flex-1 bg-[#252526] text-[#e8eaed] p-2.5 rounded font-mono text-xs border border-[#3c3c3d] outline-none focus:border-[#007acc] resize-none"
                    disabled={isRunning}
                  />
                </div>
              )}

              {activeBottomTab === 'problems' && (
                <div className="p-4 text-xs text-[#969696] flex items-center gap-2">
                  {executionError ? (
                    <div className="text-red-400 font-mono">❌ {executionError}</div>
                  ) : (
                    <><span className="text-emerald-400">✓</span> No compilation errors or lint warnings detected.</>
                  )}
                </div>
              )}

              {activeBottomTab === 'output' && (
                <div className="p-3 font-mono text-xs text-[#cccccc] overflow-auto h-full space-y-1">
                  <div>[Kernel]: Isolated Pod Sandbox: Attached</div>
                  <div>[WASM Memory Budget]: 512 MB ArrayBuffer allocated</div>
                  <div>[Network Isolation]: Egress disabled (Zero-Trust)</div>
                </div>
              )}
            </div>
          </div>

        </div>

      </div>

      {/* ── VS Code Bottom Status Bar (22px) ── */}
      <footer className="h-6 bg-[#007acc] text-white px-3 flex items-center justify-between text-[11px] shrink-0 font-sans">
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-1 cursor-pointer hover:bg-white/10 px-1.5 py-0.5 rounded">
            <span>⎇</span>
            <span>main*</span>
          </div>
          <div className="flex items-center gap-1 cursor-pointer hover:bg-white/10 px-1.5 py-0.5 rounded">
            <span>⊗ 0</span>
            <span>⚠ 0</span>
          </div>
          <div className="flex items-center gap-1 cursor-pointer hover:bg-white/10 px-1.5 py-0.5 rounded">
            <span>⚡</span>
            <span>Ace Cloud Runtime: Connected</span>
          </div>
        </div>

        <div className="flex items-center gap-4">
          <span className="hover:bg-white/10 px-1.5 py-0.5 rounded cursor-pointer">
            Ln {cursorPos.line}, Col {cursorPos.col}
          </span>
          <span className="hover:bg-white/10 px-1.5 py-0.5 rounded cursor-pointer">
            Spaces: 4
          </span>
          <span className="hover:bg-white/10 px-1.5 py-0.5 rounded cursor-pointer">
            UTF-8
          </span>
          <span className="hover:bg-white/10 px-1.5 py-0.5 rounded cursor-pointer">
            {currentLangObj.label}
          </span>
        </div>
      </footer>

    </div>
  );
};
