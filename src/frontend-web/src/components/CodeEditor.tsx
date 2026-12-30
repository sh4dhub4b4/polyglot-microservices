import React from 'react';
import Editor from '@monaco-editor/react';

interface CodeEditorProps {
  language: string;
  value: string;
  onChange: (value: string | undefined) => void;
  onCursorChange?: (pos: { line: number; col: number }) => void;
}

const LANG_MAP: Record<string, string> = {
  'python-ds': 'python',
  'python-wasm': 'python',
  'cpp-basic': 'cpp',
  'go-sys': 'go',
  'node-js': 'javascript',
  'rust-sys': 'rust',
};

export const CodeEditor: React.FC<CodeEditorProps> = ({ language, value, onChange, onCursorChange }) => {
  const handleEditorDidMount = (editor: any) => {
    if (onCursorChange) {
      editor.onDidChangeCursorPosition((e: any) => {
        onCursorChange({
          line: e.position.lineNumber,
          col: e.position.column,
        });
      });
    }
  };

  return (
    <div className="w-full h-full border border-gray-700 rounded-md overflow-hidden">
      <Editor
        height="100%"
        language={LANG_MAP[language] || language}
        theme="vs-dark"
        value={value}
        onChange={onChange}
        onMount={handleEditorDidMount}
        options={{
          minimap: { enabled: false },
          fontSize: 14,
          wordWrap: 'on',
          scrollBeyondLastLine: false,
        }}
      />
    </div>
  );
};
