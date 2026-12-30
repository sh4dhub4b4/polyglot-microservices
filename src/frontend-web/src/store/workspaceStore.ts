import { create } from 'zustand';
import { persist } from 'zustand/middleware';

export interface FileNode {
  id: string;
  name: string;
  content: string;
  language: string;
}

export type ExecutionState = 'idle' | 'queued' | 'executing' | 'completed' | 'error';

interface WorkspaceState {
  code: string;
  language: string;
  terminalOutput: string[];
  stdin: string;
  executionState: ExecutionState;
  executionError: string | null;
  files: FileNode[];
  activeFileId: string | null;

  setCode: (code: string) => void;
  setLanguage: (lang: string) => void;
  setStdin: (stdin: string) => void;
  appendTerminalOutput: (output: string) => void;
  clearTerminal: () => void;
  setExecutionState: (state: ExecutionState) => void;
  setExecutionError: (error: string | null) => void;
  setFiles: (files: FileNode[]) => void;
  setActiveFileId: (id: string | null) => void;
  addFile: (file: FileNode) => void;
  removeFile: (id: string) => void;
  updateFileContent: (id: string, content: string) => void;
  renameFile: (id: string, name: string) => void;
}

const detectLangFromFilename = (filename: string): string => {
  if (filename.endsWith('.cpp') || filename.endsWith('.cc') || filename.endsWith('.cxx')) return 'cpp-basic';
  if (filename.endsWith('.py')) return 'python-ds';
  if (filename.endsWith('.go')) return 'go-sys';
  if (filename.endsWith('.rs')) return 'rust-sys';
  if (filename.endsWith('.js') || filename.endsWith('.ts')) return 'node-js';
  return 'python-ds';
};

export const useWorkspaceStore = create<WorkspaceState>()(
  persist(
    (set) => ({
      code: '# Write your code here\nprint("Hello from Ace 2.0 Dev Workspace!")\n',
      language: 'python-ds',
      terminalOutput: [],
      stdin: '',
      executionState: 'idle',
      executionError: null,
      files: [
        {
          id: 'main',
          name: 'main.py',
          content: '# Write your code here\nprint("Hello from Ace 2.0 Dev Workspace!")\n',
          language: 'python-ds',
        },
      ],
      activeFileId: 'main',

      setCode: (code) => set((state) => ({
        code,
        files: state.activeFileId
          ? state.files.map((f) => f.id === state.activeFileId ? { ...f, content: code } : f)
          : state.files,
      })),
      setLanguage: (language) => set((state) => ({
        language,
        files: state.activeFileId
          ? state.files.map((f) => f.id === state.activeFileId ? { ...f, language } : f)
          : state.files,
      })),
      setStdin: (stdin) => set({ stdin }),
      appendTerminalOutput: (output) => set((state) => ({ terminalOutput: [...state.terminalOutput, output] })),
      clearTerminal: () => set({ terminalOutput: [] }),
      setExecutionState: (executionState) => set({ executionState }),
      setExecutionError: (executionError) => set({ executionError }),
      setFiles: (files) => set({ files }),
      setActiveFileId: (activeFileId) => set((state) => {
        const file = state.files.find((f) => f.id === activeFileId);
        return {
          activeFileId,
          code: file ? file.content : state.code,
          language: file ? file.language : state.language,
        };
      }),
      addFile: (file) => set((state) => {
        const inferredLang = file.language || detectLangFromFilename(file.name);
        const enriched = { ...file, language: inferredLang };
        return {
          files: [...state.files, enriched],
          activeFileId: enriched.id,
          code: enriched.content,
          language: enriched.language,
        };
      }),
      removeFile: (id) => set((state) => {
        const remaining = state.files.filter((f) => f.id !== id);
        if (remaining.length === 0) {
          const fallback: FileNode = {
            id: 'main',
            name: 'main.py',
            content: '# Default file\n',
            language: 'python-ds',
          };
          return {
            files: [fallback],
            activeFileId: fallback.id,
            code: fallback.content,
            language: fallback.language,
          };
        }
        const wasActive = state.activeFileId === id;
        const nextActive = wasActive ? remaining[0] : state.files.find((f) => f.id === state.activeFileId) || remaining[0];
        return {
          files: remaining,
          activeFileId: nextActive.id,
          code: nextActive.content,
          language: nextActive.language,
        };
      }),
      updateFileContent: (id, content) => set((state) => ({
        files: state.files.map((f) => f.id === id ? { ...f, content } : f),
        code: state.activeFileId === id ? content : state.code,
      })),
      renameFile: (id, name) => set((state) => {
        const updatedLang = detectLangFromFilename(name);
        return {
          files: state.files.map((f) => f.id === id ? { ...f, name, language: updatedLang } : f),
          language: state.activeFileId === id ? updatedLang : state.language,
        };
      }),
    }),
    {
      name: 'ace_workspace_files_v1',
      partialize: (state) => ({
        files: state.files,
        activeFileId: state.activeFileId,
        code: state.code,
        language: state.language,
      }),
    }
  )
);
