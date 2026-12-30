import React, { useCallback, useState } from 'react';
import { CodeEditor } from '../components/CodeEditor';
import { Terminal } from '../components/Terminal';
import { FileExplorer } from '../components/FileExplorer';
import { useWorkspaceStore } from '../store/workspaceStore';
import { executionService } from '../services/executionService';
import { useAuthStore } from '../store/authStore';
import { GoogleNavBar } from '../components/common/GoogleNavBar';
import { GoogleIcon } from '../components/common/GoogleIcon';

const LANGUAGES = [
  { value: 'cpp-basic', label: 'C++17 (g++ -O2)', ext: 'cpp', icon: '⚡' },
  { value: 'python-ds', label: 'Python 3.11 (K8s Engine)', ext: 'py', icon: '🐍' },
  { value: 'go-sys', label: 'Go 1.22 (K8s Engine)', ext: 'go', icon: '🐹' },
  { value: 'rust-sys', label: 'Rust 1.78 (Cargo)', ext: 'rs', icon: '🦀' },
  { value: 'node-js', label: 'Node.js 20 (V8)', ext: 'js', icon: '🟩' },
  { value: 'python-wasm', label: 'Python 3.11 (In-Browser WASM)', ext: 'py', icon: '🌐' },
];

export const Workspace: React.FC = () => {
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
  const [cursorPos, setCursorPos] = useState({ line: 1, col: 1 });
  const [panelHeight, setPanelHeight] = useState(256);
  const [isDraggingPanel, setIsDraggingPanel] = useState(false);
  const [executionPhase, setExecutionPhase] = useState<'idle' | 'queued' | 'compiling' | 'running' | 'completed' | 'error'>('idle');

  const handleMouseDownSplitter = useCallback((e: React.MouseEvent) => {
    e.preventDefault();
    setIsDraggingPanel(true);
    const startY = e.clientY;
    const startH = panelHeight;

    const onMouseMove = (moveEvent: MouseEvent) => {
      const delta = startY - moveEvent.clientY;
      const newH = Math.max(120, Math.min(window.innerHeight - 180, startH + delta));
      setPanelHeight(newH);
    };

    const onMouseUp = () => {
      setIsDraggingPanel(false);
      window.removeEventListener('mousemove', onMouseMove);
      window.removeEventListener('mouseup', onMouseUp);
    };

    window.addEventListener('mousemove', onMouseMove);
    window.addEventListener('mouseup', onMouseUp);
  }, [panelHeight]);

  const handleRunCode = useCallback(async () => {
    if (executionState === 'executing' || executionState === 'queued') return;

    clearTerminal();
    setExecutionState('queued');
    setExecutionPhase('queued');
    setExecutionError(null);
    setActiveBottomTab('terminal');

    appendTerminalOutput(`\x1b[36m[*] Initializing isolated execution container (${language})...\x1b[0m\r\n`);

    const cb = {
      onStatus: (msg: string) => {
        if (msg.toLowerCase().includes('compil')) setExecutionPhase('compiling');
        else if (msg.toLowerCase().includes('run')) setExecutionPhase('running');
        appendTerminalOutput(`\x1b[33m[status] ${msg}\x1b[0m\r\n`);
      },
      onStdout: (data: string) => {
        setExecutionPhase('running');
        appendTerminalOutput(data);
      },
      onStderr: (data: string) => appendTerminalOutput(`\x1b[31m${data}\x1b[0m\r\n`),
      onStateChange: (state: 'queued' | 'executing' | 'completed' | 'error') => {
        setExecutionState(state);
        if (state === 'executing') setExecutionPhase('running');
        if (state === 'completed') setExecutionPhase('completed');
        if (state === 'error') setExecutionPhase('error');
      },
      onDone: (exitCode: number) => {
        setExecutionPhase(exitCode === 0 ? 'completed' : 'error');
        appendTerminalOutput(`\r\n\x1b[32m[+] Process finished with exit code ${exitCode}\x1b[0m\r\n`);
      },
      onError: (msg: string) => {
        setExecutionPhase('error');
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
      
      {/* ── Google Classroom Universal Header ── */}
      <GoogleNavBar
        breadcrumbs={[
          { label: 'Classes', href: '/' },
          { label: 'Academic Dev Workspace' },
          { label: activeFile ? activeFile.name : 'solution.cpp' },
        ]}
      />

      {/* ── Secondary Workspace & Academic Assignment Bar (Compact 32px) ── */}
      <div className="h-8 bg-slate-900 border-b border-slate-800 px-3 flex items-center justify-between text-[11px] shrink-0 select-none">
        {/* Left: Assignment Context & Status */}
        <div className="flex items-center gap-2.5">
          <div className="flex items-center gap-1.5">
            <span className="w-1.5 h-1.5 rounded-full bg-blue-400"></span>
            <span className="font-semibold text-slate-100">Lab 04: Raft Consensus</span>
            <span className="text-[10px] text-slate-400 font-mono hidden sm:inline">(Due 11:59 PM)</span>
          </div>

          <div className="h-3 w-[1px] bg-slate-800"></div>

          <div className="hidden md:flex items-center gap-1.5 text-slate-400 font-mono text-[10px]">
            <span>Active:</span>
            <span className="text-blue-300 font-semibold">{activeFile ? activeFile.name : 'solution.cpp'}</span>
          </div>
        </div>

        {/* Right: Runtime Environment Selector, Run Code & Academic Turn-In */}
        <div className="flex items-center gap-2">
          {/* Execution Environment Selector */}
          <select
            value={language}
            onChange={(e) => {
              const newLang = e.target.value;
              setLanguage(newLang);
              let sampleCode = code;
              let sampleFilename = 'main.py';
              if (newLang === 'cpp-basic') {
                sampleCode = '#include <iostream>\n\nint main() {\n    std::cout << "Academic Sandbox: C++17 Execution Verified [42]" << std::endl;\n    return 0;\n}\n';
                sampleFilename = 'main.cpp';
              } else if (newLang === 'python-ds' || newLang === 'python-wasm') {
                sampleCode = '# Python Academic Execution\nprint("Academic Sandbox: Python Execution Verified [42]")\n';
                sampleFilename = 'main.py';
              } else if (newLang === 'node-js') {
                sampleCode = '// Node.js V8 Runtime\nconsole.log("Academic Sandbox: Node.js Execution Verified [42]");\n';
                sampleFilename = 'main.js';
              } else if (newLang === 'go-sys') {
                sampleCode = 'package main\n\nimport "fmt"\n\nfunc main() {\n    fmt.Println("Academic Sandbox: Go Execution Verified [42]")\n}\n';
                sampleFilename = 'main.go';
              } else if (newLang === 'rust-sys') {
                sampleCode = 'fn main() {\n    println!("Academic Sandbox: Rust Execution Verified [42]");\n}\n';
                sampleFilename = 'main.rs';
              }
              setCode(sampleCode);
              if (activeFileId) {
                renameFile(activeFileId, sampleFilename);
              }
            }}
            className="bg-slate-950 border border-slate-700 text-slate-200 rounded px-2 py-0.5 text-[11px] outline-none cursor-pointer hover:border-blue-500 transition-colors"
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
              className="bg-rose-700 hover:bg-rose-600 text-white px-2.5 py-0.5 rounded flex items-center gap-1 font-semibold text-[11px] transition-all"
            >
              <span>⏹</span> Stop
            </button>
          ) : (
            <button
              onClick={handleRunCode}
              className="bg-blue-700 hover:bg-blue-600 text-white px-2.5 py-0.5 rounded flex items-center gap-1 font-semibold text-[11px] shadow-sm transition-all"
            >
              <span>▶</span> Run Code
            </button>
          )}

          {/* Academic "Turn In" (Submit Assignment) Button */}
          <button
            onClick={() => {
              alert('Assignment solution turned in successfully to Google Classroom autograder queue!');
            }}
            className="bg-slate-800 hover:bg-slate-700 border border-slate-700 text-slate-200 px-2.5 py-0.5 rounded font-semibold text-[11px] transition-all flex items-center gap-1"
            title="Turn In solution to instructor for grading"
          >
            <GoogleIcon name="clipboard-check" className="w-3 h-3 text-blue-400" />
            <span>Turn In</span>
          </button>
        </div>
      </div>

      {/* ── Main Workspace Body (Activity Bar + Sidebar + Editor + Panel) ── */}
      <div className="flex flex-1 overflow-hidden">
        
        {/* 1. Left Vertical Activity Bar (Compact 36px) */}
        <div className="w-9 bg-slate-950 border-r border-slate-800 flex flex-col justify-between items-center py-1.5 shrink-0">
          <div className="flex flex-col items-center gap-2.5 w-full">
            {/* Explorer icon */}
            <button
              onClick={() => setActiveActivityTab('explorer')}
              className={`w-7 h-7 flex items-center justify-center rounded transition-colors ${
                activeActivityTab === 'explorer' ? 'text-white border-l-2 border-blue-500 bg-slate-800' : 'text-slate-500 hover:text-slate-300'
              }`}
              title="Explorer"
            >
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.75" d="M8 7v8a2 2 0 002 2h6M8 7V5a2 2 0 012-2h4.586a1 1 0 01.707.293l4.414 4.414a1 1 0 01.293.707V15a2 2 0 01-2 2h-2M8 7H6a2 2 0 00-2 2v10a2 2 0 002 2h8a2 2 0 002-2v-2" />
              </svg>
            </button>

            {/* Search icon */}
            <button
              onClick={() => setActiveActivityTab('search')}
              className={`w-7 h-7 flex items-center justify-center rounded transition-colors ${
                activeActivityTab === 'search' ? 'text-white border-l-2 border-blue-500 bg-slate-800' : 'text-slate-500 hover:text-slate-300'
              }`}
              title="Search"
            >
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.75" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
            </button>

            {/* Source Control Git icon */}
            <button
              onClick={() => setActiveActivityTab('git')}
              className={`w-7 h-7 flex items-center justify-center rounded transition-colors ${
                activeActivityTab === 'git' ? 'text-white border-l-2 border-blue-500 bg-slate-800' : 'text-slate-500 hover:text-slate-300'
              }`}
              title="Source Control"
            >
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.75" d="M10 20l4-16m4 4l4 4-4 4M6 16l-4-4 4-4" />
              </svg>
            </button>
          </div>

          <div className="flex flex-col items-center gap-2">
            <div className="w-5 h-5 rounded-full bg-blue-700 text-white flex items-center justify-center font-bold text-[9px]">
              {user?.displayName?.charAt(0) || 'U'}
            </div>
          </div>
        </div>

        {/* 2. Side Bar: EXPLORER (Compact 200px) */}
        <div className="w-52 bg-slate-900 border-r border-slate-800 flex flex-col shrink-0">
          <div className="px-3 py-1.5 flex items-center justify-between text-[10px] font-bold tracking-wider uppercase text-slate-400 border-b border-slate-800">
            <span>Explorer</span>
            <div className="flex items-center gap-1.5 text-slate-500">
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
          <div className="border-t border-slate-800 p-2 text-[10px] text-slate-500 space-y-0.5">
            <div className="font-semibold text-slate-300 flex items-center justify-between">
              <span>SANDBOX ENGINE</span>
              <span className="text-blue-400 font-mono">{currentLangObj.ext.toUpperCase()}</span>
            </div>
            <div className="text-[9px] text-slate-500">
              Zero-Trust Isolated Container
            </div>
          </div>
        </div>

        {/* 3. Central Editor & Bottom Panel */}
        <div className="flex-1 flex flex-col min-w-0 bg-slate-950">
          
          {/* Monaco Top Tabs (Compact 28px) */}
          <div className="h-7 bg-slate-900 flex items-center border-b border-slate-800 overflow-x-auto shrink-0">
            {files.map((f) => {
              const isActive = f.id === activeFileId;
              return (
                <div
                  key={f.id}
                  onClick={() => setActiveFileId(f.id)}
                  className={`group h-full px-2.5 flex items-center gap-1.5 text-[11px] border-r border-slate-800 cursor-pointer transition-colors ${
                    isActive
                      ? 'bg-slate-950 text-slate-100 border-t-2 border-t-blue-500'
                      : 'bg-slate-900 text-slate-400 hover:bg-slate-850 hover:text-slate-200'
                  }`}
                >
                  <span className="text-[10px]">
                    {f.name.endsWith('.py') ? '🐍' : f.name.endsWith('.cpp') ? '⚡' : f.name.endsWith('.go') ? '🐹' : f.name.endsWith('.rs') ? '🦀' : '📄'}
                  </span>
                  <span>{f.name}</span>
                  {files.length > 1 && (
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        removeFile(f.id);
                      }}
                      className="ml-1 opacity-0 group-hover:opacity-100 hover:bg-slate-800 rounded p-0.5 text-[9px] text-slate-400 hover:text-white transition-opacity"
                      title="Close file"
                    >
                      ✕
                    </button>
                  )}
                </div>
              );
            })}
            <button
              onClick={() => {
                const name = `script_${files.length + 1}.py`;
                addFile({
                  id: `file_${Date.now()}`,
                  name,
                  content: '# New file\n',
                  language: 'python-ds',
                });
              }}
              className="px-2.5 h-full text-xs text-[#969696] hover:text-white hover:bg-[#323233] transition-colors"
              title="New File Tab"
            >
              +
            </button>
          </div>

          {/* Monaco Editor Container */}
          <div className="flex-1 min-h-0 relative">
            <CodeEditor
              language={language}
              value={code}
              onChange={handleEditorChange}
              onCursorChange={setCursorPos}
            />
          </div>

          {/* 4. Draggable Splitter Handle */}
          <div
            onMouseDown={handleMouseDownSplitter}
            className={`h-1.5 bg-[#252526] hover:bg-[#007acc] cursor-row-resize transition-colors ${
              isDraggingPanel ? 'bg-[#007acc]' : ''
            }`}
            title="Drag to resize panel"
          />

          {/* 4. Bottom Panel: Terminal & I/O */}
          <div
            style={{ height: `${panelHeight}px` }}
            className="border-t border-[#252526] bg-[#1e1e1e] flex flex-col shrink-0"
          >
            
            {/* Panel Tabs Header with Execution Badges (Compact 28px) */}
            <div className="h-7 bg-slate-900 border-b border-slate-800 px-3 flex items-center justify-between text-[11px] text-slate-400">
              <div className="flex items-center gap-3">
                <button
                  onClick={() => setActiveBottomTab('terminal')}
                  className={`py-0.5 uppercase font-semibold text-[10px] tracking-wider transition-colors border-b-2 ${
                    activeBottomTab === 'terminal'
                      ? 'text-slate-100 border-blue-500'
                      : 'border-transparent hover:text-slate-200'
                  }`}
                >
                  Terminal
                </button>
                <button
                  onClick={() => setActiveBottomTab('stdin')}
                  className={`py-0.5 uppercase font-semibold text-[10px] tracking-wider transition-colors border-b-2 ${
                    activeBottomTab === 'stdin'
                      ? 'text-slate-100 border-blue-500'
                      : 'border-transparent hover:text-slate-200'
                  }`}
                >
                  Standard Input (Stdin)
                </button>
                <button
                  onClick={() => setActiveBottomTab('problems')}
                  className={`py-0.5 uppercase font-semibold text-[10px] tracking-wider transition-colors border-b-2 ${
                    activeBottomTab === 'problems'
                      ? 'text-slate-100 border-blue-500'
                      : 'border-transparent hover:text-slate-200'
                  }`}
                >
                  Problems (0)
                </button>
                <button
                  onClick={() => setActiveBottomTab('output')}
                  className={`py-0.5 uppercase font-semibold text-[10px] tracking-wider transition-colors border-b-2 ${
                    activeBottomTab === 'output'
                      ? 'text-slate-100 border-blue-500'
                      : 'border-transparent hover:text-slate-200'
                  }`}
                >
                  Diagnostics
                </button>
              </div>

              <div className="flex items-center gap-2">
                {/* Visual Execution Phase Badges */}
                {executionPhase !== 'idle' && (
                  <div className="flex items-center gap-1.5 px-2 py-0.5 rounded bg-[#1e1e1e] border border-gray-700 text-[10px] font-mono">
                    <span className={executionPhase === 'queued' ? 'text-amber-400 font-bold' : 'text-gray-500'}>Queued</span>
                    <span className="text-gray-600">→</span>
                    <span className={executionPhase === 'compiling' ? 'text-blue-400 font-bold animate-pulse' : 'text-gray-500'}>Compiling</span>
                    <span className="text-gray-600">→</span>
                    <span className={executionPhase === 'running' ? 'text-purple-400 font-bold animate-pulse' : 'text-gray-500'}>Running</span>
                    <span className="text-gray-600">→</span>
                    <span className={executionPhase === 'completed' ? 'text-emerald-400 font-bold' : executionPhase === 'error' ? 'text-red-400 font-bold' : 'text-gray-500'}>
                      {executionPhase === 'completed' ? 'Exit Code 0' : executionPhase === 'error' ? 'Error' : 'Done'}
                    </span>
                  </div>
                )}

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

      {/* ── Status Bar (Compact 20px) ── */}
      <footer className="h-5 bg-slate-900 border-t border-slate-800 text-slate-300 px-3 flex items-center justify-between text-[10px] shrink-0 font-mono">
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-1 cursor-pointer hover:text-white">
            <span>⎇</span>
            <span>main*</span>
          </div>
          <div className="flex items-center gap-1 cursor-pointer hover:text-white">
            <span>⊗ 0</span>
            <span>⚠ 0</span>
          </div>
          <div className="flex items-center gap-1.5 text-emerald-400">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-400"></span>
            <span>K8s Sandbox: Active</span>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <span>Ln {cursorPos.line}, Col {cursorPos.col}</span>
          <span>Spaces: 4</span>
          <span>UTF-8</span>
          <span className="text-blue-400 font-semibold">{currentLangObj.label}</span>
        </div>
      </footer>

    </div>
  );
};
