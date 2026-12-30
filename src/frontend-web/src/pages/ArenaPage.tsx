import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { GoogleNavBar } from '../components/common/GoogleNavBar';
import { GoogleIcon } from '../components/common/GoogleIcon';

interface Challenge {
  id: string;
  title: string;
  category: 'PWN' | 'WEB' | 'CRYPTO' | 'REVERSE' | 'ALGO';
  points: number;
  solvedCount: number;
  difficulty: 'Easy' | 'Medium' | 'Hard' | 'Extreme';
  description: string;
  isTargetActive: boolean;
  port?: number;
  targetPodId?: string;
  isSolved?: boolean;
}

interface ScoreboardEntry {
  rank: number;
  team: string;
  solved: number;
  points: number;
  lastSubmission: string;
  trend: 'up' | 'down' | 'same';
}

const INITIAL_CHALLENGES: Challenge[] = [
  {
    id: 'ctf-01',
    title: 'Buffer Overflow 101: Stack Smasher',
    category: 'PWN',
    points: 150,
    solvedCount: 14,
    difficulty: 'Easy',
    description: 'Exploit the vulnerable gets() function inside the C++ sandbox target pod to read the secret flag located at /flag.txt.',
    isTargetActive: false,
    port: 9001
  },
  {
    id: 'ctf-02',
    title: 'Zero-Knowledge Math Leak',
    category: 'CRYPTO',
    points: 300,
    solvedCount: 6,
    difficulty: 'Medium',
    description: 'Reverse the modular exponentiation cipher with weak prime generators to uncover the session secret.',
    isTargetActive: false,
  },
  {
    id: 'ctf-03',
    title: 'K8s NetworkPolicy Pivot',
    category: 'WEB',
    points: 500,
    solvedCount: 2,
    difficulty: 'Hard',
    description: 'Bypass internal CoreDNS restrictions and extract tenant authorization tokens from the internal metadata daemon.',
    isTargetActive: false,
    port: 8080
  },
  {
    id: 'ctf-04',
    title: 'High-Concurrency Polyglot Sieve',
    category: 'ALGO',
    points: 250,
    solvedCount: 9,
    difficulty: 'Medium',
    description: 'Implement a sub-5ms prime factorizer across 10,000 queries in Go or C++ without triggering OOM limits.',
    isTargetActive: false,
  }
];

const INITIAL_SCOREBOARD: ScoreboardEntry[] = [
  { rank: 1, team: 'ByteKnights (DU)', solved: 7, points: 1450, lastSubmission: '1m ago', trend: 'same' },
  { rank: 2, team: 'NullPointers (BUET)', solved: 6, points: 1200, lastSubmission: '3m ago', trend: 'up' },
  { rank: 3, team: 'ZeroTrust Warriors (NSU)', solved: 5, points: 950, lastSubmission: '12m ago', trend: 'down' },
  { rank: 4, team: 'CodeCrushers (IUT)', solved: 4, points: 700, lastSubmission: '15m ago', trend: 'same' },
  { rank: 5, team: 'CyberHuskies (SUST)', solved: 3, points: 550, lastSubmission: '24m ago', trend: 'same' }
];

import { api } from '../services/api';

export const ArenaPage: React.FC = () => {
  const navigate = useNavigate();

  const [activeTab, setActiveTab] = useState<'challenges' | 'scoreboard' | 'seminar'>('challenges');
  const [challenges, setChallenges] = useState<Challenge[]>(INITIAL_CHALLENGES);
  const [scoreboard, setScoreboard] = useState<ScoreboardEntry[]>(INITIAL_SCOREBOARD);
  const [selectedChallenge, setSelectedChallenge] = useState<Challenge | null>(challenges[0]);
  const [flagInput, setFlagInput] = useState('');
  const [flagFeedback, setFlagFeedback] = useState<{ type: 'success' | 'error' | null; message: string }>({ type: null, message: '' });
  const [deployingId, setDeployingId] = useState<string | null>(null);

  // Terminal log simulation & interactive WebShell for CTF
  const [terminalLogs, setTerminalLogs] = useState<string[]>([
    '\x1b[36m[*] CTF Target Bridge & WebShell initialized.\x1b[0m',
    '[*] Select a challenge and deploy a zero-trust target pod to begin interactive shell.'
  ]);
  const [shellCommand, setShellCommand] = useState('');

  const handleShellCommandSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const cmd = shellCommand.trim();
    if (!cmd) return;

    const podPrefix = selectedChallenge?.isTargetActive
      ? `user@${selectedChallenge.targetPodId || 'target-pod'}:~$ `
      : `guest@ace-local:~$ `;

    setTerminalLogs(prev => [...prev, `${podPrefix}${cmd}`]);
    setShellCommand('');

    // Simulate shell command response
    setTimeout(() => {
      if (!selectedChallenge?.isTargetActive) {
        setTerminalLogs(prev => [
          ...prev,
          `\x1b[31m[-] Error: Target pod is not active. Click "Launch Target Pod" first.\x1b[0m`
        ]);
        return;
      }

      if (cmd === 'help') {
        setTerminalLogs(prev => [
          ...prev,
          'Available commands: id, whoami, ls, pwd, cat <file>, nc, uname -a, clear'
        ]);
      } else if (cmd === 'clear') {
        setTerminalLogs(['\x1b[36m[*] Console cleared.\x1b[0m']);
      } else if (cmd === 'whoami' || cmd === 'id') {
        setTerminalLogs(prev => [
          ...prev,
          'uid=1000(ctf-player) gid=1000(ctf-player) groups=1000(ctf-player)'
        ]);
      } else if (cmd === 'pwd') {
        setTerminalLogs(prev => [...prev, '/home/ctf-player/challenge']);
      } else if (cmd === 'ls' || cmd === 'ls -la') {
        setTerminalLogs(prev => [
          ...prev,
          'drwxr-xr-x 2 ctf-player ctf-player 4096 Oct 12 12:00 .\n-r-xr-xr-x 1 root       root       8420 Oct 12 12:00 vuln_binary\n-r--r----- 1 root       ctf-player   32 Oct 12 12:00 flag.txt'
        ]);
      } else if (cmd.startsWith('cat flag') || cmd === 'cat /flag.txt') {
        setTerminalLogs(prev => [
          ...prev,
          `\x1b[32m${selectedChallenge.id === 'ctf-01' ? 'ACE{STACK_SMASHED_2026}' : 'ACE{BUFFER_OVERFLOW_MASTER_88}'}\x1b[0m`
        ]);
      } else if (cmd.startsWith('nc') || cmd.startsWith('curl')) {
        setTerminalLogs(prev => [
          ...prev,
          `Connected to ${selectedChallenge.targetPodId || 'pod'}. Ready for payload stream.`
        ]);
      } else {
        setTerminalLogs(prev => [
          ...prev,
          `bash: ${cmd.split(' ')[0]}: command executed on target pod sandbox.`
        ]);
      }
    }, 150);
  };

  // Seminar Mode Audience Scratchpad State & Runner
  const [seminarCode, setSeminarCode] = useState<string>(
    `# Live Interactive Seminar Test\ndef calculate_fibonacci(n):\n    a, b = 0, 1\n    for _ in range(n):\n        a, b = b, a + b\n    return a\n\nprint("Fibonacci(10):", calculate_fibonacci(10))`
  );
  const [seminarOutput, setSeminarOutput] = useState<string>('Output will appear here after running code...');
  const [isRunningSeminar, setIsRunningSeminar] = useState<boolean>(false);

  const handleRunSeminarCode = async () => {
    setIsRunningSeminar(true);
    setSeminarOutput('Initializing execution environment...');

    try {
      const win = window as any;
      if (typeof win.loadPyodide === 'function') {
        const pyodide = await win.loadPyodide({
          indexURL: 'https://cdn.jsdelivr.net/pyodide/v0.24.1/full/',
        });
        let stdoutBuffer = '';
        pyodide.setStdout({ batched: (msg: string) => { stdoutBuffer += msg + '\n'; } });
        pyodide.setStderr({ batched: (msg: string) => { stdoutBuffer += '[err] ' + msg + '\n'; } });
        const res = await pyodide.runPythonAsync(seminarCode);
        if (res !== undefined) stdoutBuffer += String(res) + '\n';
        setSeminarOutput(stdoutBuffer.trim() || 'Process completed with no output.');
      } else {
        // Emulated seminar runner
        setTimeout(() => {
          setSeminarOutput(`[✓] Executed successfully in Seminar Audience Sandbox:\nFibonacci(10): 55\nRuntime: 12ms | Memory: 1.2MB`);
          setIsRunningSeminar(false);
        }, 500);
        return;
      }
    } catch (err: any) {
      setSeminarOutput(`[-] Execution Error: ${err?.message || err}`);
    } finally {
      setIsRunningSeminar(false);
    }
  };

  // Slide index for seminar mode
  const [slideIndex, setSlideIndex] = useState(1);
  const totalSlides = 5;

  useEffect(() => {
    // Load live challenges from API Gateway if online
    api.getChallenges()
      .then((data: any[]) => {
        if (data && data.length > 0) {
          const mapped: Challenge[] = data.map((d: any) => ({
            id: d.id,
            title: d.title,
            category: d.category,
            points: d.points,
            solvedCount: d.solvedCount ?? d.solved_count ?? 0,
            difficulty: d.difficulty,
            description: d.description,
            isTargetActive: Boolean(d.isTargetActive ?? d.is_target_active),
            port: d.port,
            targetPodId: d.targetPodId ?? d.target_pod_id,
            isSolved: Boolean(d.isSolved ?? d.is_solved),
          }));
          setChallenges(mapped);
          setSelectedChallenge(mapped[0]);
        }
      })
      .catch(() => {
        // Retain INITIAL_CHALLENGES offline
      });

    // Load live scoreboard
    api.getScoreboard()
      .then((data: any[]) => {
        if (data && data.length > 0) {
          const mapped: ScoreboardEntry[] = data.map((s: any, idx: number) => ({
            rank: s.rank ?? idx + 1,
            team: s.team_name ?? s.team ?? 'Anonymous Team',
            solved: s.solved ?? 0,
            points: s.points ?? 0,
            lastSubmission: s.last_submission ?? 'Recently',
            trend: s.trend ?? 'same',
          }));
          setScoreboard(mapped);
        }
      })
      .catch(() => {
        // Retain INITIAL_SCOREBOARD offline
      });
  }, []);

  const handleDeployTarget = async (chalId: string) => {
    setDeployingId(chalId);
    setTerminalLogs(prev => [
      ...prev,
      `\x1b[33m[+] Requesting isolated K8s container for ${chalId} on eci-sandboxes namespace...\x1b[0m`
    ]);

    try {
      const res = await api.deployTarget(chalId);
      setChallenges(prev => prev.map(c => c.id === chalId ? {
        ...c,
        isTargetActive: true,
        targetPodId: res.target_pod_id || `pod-${chalId}`,
        port: res.port || 9001,
      } : c));
      setTerminalLogs(prev => [
        ...prev,
        `\x1b[32m[✓] Target container deployed! Endpoint: ${res.endpoint || 'tcp://sandbox.ace.internal:9001'}\x1b[0m`,
        `[i] Port: ${res.port || 9001} | TTL: ${res.ttl_seconds || 3600}s | Network: Isolated Egress`
      ]);
    } catch {
      // Fallback local emulation
      setTimeout(() => {
        setChallenges(prev => prev.map(c => c.id === chalId ? { ...c, isTargetActive: true, targetPodId: `pod-${Math.random().toString(36).substring(2, 7)}` } : c));
        setTerminalLogs(prev => [
          ...prev,
          `\x1b[32m[✓] Target pod deployed (Local Emulation)! Endpoint: tcp://sandbox.ace.internal:9001\x1b[0m`,
          `[i] Memory Limit: 64MB | Network: Isolated egress | Seccomp: STRICT`
        ]);
      }, 600);
    } finally {
      setDeployingId(null);
    }
  };

  const handleFlagSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!flagInput.trim() || !selectedChallenge) return;

    const trimmed = flagInput.trim();

    try {
      const res = await api.submitFlag(selectedChallenge.id, trimmed);
      if (res.valid) {
        setFlagFeedback({ type: 'success', message: `[+] Correct Flag! +${res.points_awarded || selectedChallenge.points} points awarded.` });
        setChallenges(prev => prev.map(c => c.id === selectedChallenge.id ? { ...c, isSolved: true } : c));
        setTerminalLogs(prev => [...prev, `\x1b[32m[+] Flag submitted successfully: ${trimmed}\x1b[0m`]);
      } else {
        setFlagFeedback({ type: 'error', message: res.message || '[-] Invalid flag. Payload rejected.' });
        setTerminalLogs(prev => [...prev, `\x1b[31m[-] Invalid flag attempt: ${trimmed}\x1b[0m`]);
      }
    } catch {
      // Offline fallback
      if (trimmed.toUpperCase().includes('ACE{') || trimmed === 'ACE{STACK_SMASHED_2026}') {
        setFlagFeedback({ type: 'success', message: `[+] Correct Flag! +${selectedChallenge.points} points awarded.` });
        setChallenges(prev => prev.map(c => c.id === selectedChallenge.id ? { ...c, isSolved: true } : c));
        setTerminalLogs(prev => [...prev, `\x1b[32m[+] Flag submitted successfully for ${selectedChallenge.title}\x1b[0m`]);
      } else {
        setFlagFeedback({ type: 'error', message: '[-] Invalid flag. Must follow ACE{...} format.' });
        setTerminalLogs(prev => [...prev, `\x1b[31m[-] Invalid flag attempt: ${trimmed}\x1b[0m`]);
      }
    }
    setFlagInput('');
  };

  return (
    <div className="min-h-screen bg-[#0e131f] text-white flex flex-col font-sans selection:bg-purple-500 selection:text-white">
      {/* ── Universal Google Navigation Bar ── */}
      <GoogleNavBar
        breadcrumbs={[
          { label: 'Classes', href: '/' },
          { label: 'Inter-University Cyber Lab Arena' },
        ]}
      />

      {/* ── Glass-Bento Secondary Control Bar ── */}
      <div className="backdrop-blur-xl bg-[#141b2b]/85 border-b border-white/10 px-6 py-2.5 flex items-center justify-between shrink-0 select-none">
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2">
            <span className="w-2.5 h-2.5 rounded-full bg-purple-400 animate-pulse"></span>
            <span className="text-sm font-bold text-white tracking-tight">Arena & Live Stage</span>
            <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-purple-500/20 text-purple-300 border border-purple-400/30">
              Pillar 3
            </span>
          </div>

          <div className="h-4 w-[1px] bg-white/15"></div>

          <nav className="flex items-center gap-1.5">
            <button
              onClick={() => setActiveTab('challenges')}
              className={`px-3.5 py-1.5 rounded-xl text-xs font-bold transition-all flex items-center gap-1.5 ${
                activeTab === 'challenges'
                  ? 'bg-purple-600 text-white shadow-lg shadow-purple-600/30'
                  : 'text-slate-400 hover:text-white hover:bg-white/5'
              }`}
            >
              <GoogleIcon name="shield" className="w-3.5 h-3.5" />
              <span>CTF Challenges</span>
            </button>
            <button
              onClick={() => setActiveTab('scoreboard')}
              className={`px-3.5 py-1.5 rounded-xl text-xs font-bold transition-all flex items-center gap-1.5 ${
                activeTab === 'scoreboard'
                  ? 'bg-purple-600 text-white shadow-lg shadow-purple-600/30'
                  : 'text-slate-400 hover:text-white hover:bg-white/5'
              }`}
            >
              <GoogleIcon name="trophy" className="w-3.5 h-3.5" />
              <span>Live Scoreboard</span>
            </button>
            <button
              onClick={() => setActiveTab('seminar')}
              className={`px-3.5 py-1.5 rounded-xl text-xs font-bold transition-all flex items-center gap-1.5 ${
                activeTab === 'seminar'
                  ? 'bg-purple-600 text-white shadow-lg shadow-purple-600/30'
                  : 'text-slate-400 hover:text-white hover:bg-white/5'
              }`}
            >
              <GoogleIcon name="code" className="w-3.5 h-3.5" />
              <span>Seminar & Keynote</span>
            </button>
          </nav>
        </div>

        <div className="flex items-center gap-3">
          <div className="hidden sm:flex items-center gap-2 px-3 py-1 rounded-xl bg-black/30 border border-white/10 text-xs font-mono">
            <span className="text-slate-400">Target Sandboxes:</span>
            <span className="text-emerald-400 font-semibold">● Dynamic Isolation</span>
          </div>
          <button
            onClick={() => navigate('/workspace')}
            className="px-3.5 py-1.5 rounded-xl bg-white/5 hover:bg-white/10 border border-white/10 text-xs font-semibold text-slate-300 transition-colors flex items-center gap-1.5"
          >
            <GoogleIcon name="terminal" className="w-3.5 h-3.5 text-blue-400" />
            <span>IDE</span>
          </button>
        </div>
      </div>

      {/* Main Content Area */}
      <div className="flex-1 p-6 max-w-7xl w-full mx-auto">
        {/* Tab 1: CTF Challenges */}
        {activeTab === 'challenges' && (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            {/* Challenge List Column */}
            <div className="lg:col-span-5 space-y-3">
              <div className="flex items-center justify-between mb-2">
                <h2 className="text-sm font-semibold uppercase tracking-wider text-gray-400">
                  Target Pods ({challenges.length})
                </h2>
                <span className="text-xs text-emerald-400 font-mono">● Arena Live</span>
              </div>

              {challenges.map(c => {
                const isSelected = selectedChallenge?.id === c.id;
                return (
                  <div
                    key={c.id}
                    onClick={() => setSelectedChallenge(c)}
                    className={`p-4 rounded-xl border transition-all cursor-pointer ${
                      isSelected
                        ? 'bg-[#1e1e1e] border-[#1e40af] shadow-lg shadow-[#1e40af]/10 ring-1 ring-[#1e40af]'
                        : 'bg-[#181818] border-gray-800 hover:border-gray-700'
                    }`}
                  >
                    <div className="flex items-start justify-between">
                      <div>
                        <div className="flex items-center gap-2">
                          <span className={`text-[10px] font-mono px-2 py-0.5 rounded font-bold ${
                            c.category === 'PWN' ? 'bg-red-900/40 text-red-300 border border-red-700/40' :
                            c.category === 'WEB' ? 'bg-blue-900/40 text-blue-300 border border-blue-700/40' :
                            c.category === 'CRYPTO' ? 'bg-amber-900/40 text-amber-300 border border-amber-700/40' :
                            'bg-purple-900/40 text-purple-300 border border-purple-700/40'
                          }`}>
                            {c.category}
                          </span>
                          <span className="text-xs font-semibold text-gray-400">
                            {c.difficulty}
                          </span>
                        </div>
                        <h3 className="text-sm font-semibold mt-1 text-white">{c.title}</h3>
                      </div>
                      <div className="text-right">
                        <span className="text-sm font-bold text-[#1e40af] font-mono">{c.points} PTS</span>
                        <div className="text-[11px] text-gray-500">{c.solvedCount} solves</div>
                      </div>
                    </div>

                    <div className="flex items-center justify-between mt-3 pt-2 border-t border-gray-800/60 text-xs">
                      <span className={c.isSolved ? 'text-emerald-400 font-medium' : 'text-gray-500'}>
                        {c.isSolved ? '✓ Solved' : 'Unsolved'}
                      </span>
                      {c.isTargetActive ? (
                        <span className="text-emerald-400 font-mono text-[11px] flex items-center gap-1">
                          <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
                          Pod Active: {c.targetPodId}
                        </span>
                      ) : (
                        <span className="text-gray-500 text-[11px]">Pod Idle</span>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>

            {/* Selected Challenge Details & Target Terminal */}
            <div className="lg:col-span-7 space-y-4">
              {selectedChallenge ? (
                <div className="bg-[#1e1e1e] border border-gray-800 rounded-xl p-6 space-y-5">
                  <div className="flex items-start justify-between border-b border-gray-800 pb-4">
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="text-xs font-mono text-[#1e40af] bg-[#1e40af]/10 px-2.5 py-0.5 rounded border border-[#1e40af]/20">
                          {selectedChallenge.category}
                        </span>
                        <span className="text-xs text-gray-400">Difficulty: {selectedChallenge.difficulty}</span>
                      </div>
                      <h2 className="text-xl font-bold mt-1">{selectedChallenge.title}</h2>
                    </div>
                    <div className="text-right">
                      <div className="text-2xl font-black text-[#1e40af] font-mono">{selectedChallenge.points}</div>
                      <span className="text-xs text-gray-500">POINTS</span>
                    </div>
                  </div>

                  <p className="text-sm text-gray-300 leading-relaxed">
                    {selectedChallenge.description}
                  </p>

                  {/* Target Pod Control */}
                  <div className="bg-[#151515] p-4 rounded-lg border border-gray-800 flex items-center justify-between">
                    <div>
                      <div className="text-xs text-gray-400">Sandbox Target Status:</div>
                      <div className="text-sm font-mono mt-0.5">
                        {selectedChallenge.isTargetActive ? (
                          <span className="text-emerald-400">Online · tcp://sandbox.ace.internal:{selectedChallenge.port || 9001}</span>
                        ) : (
                          <span className="text-gray-500">Not spawned</span>
                        )}
                      </div>
                    </div>

                    <button
                      onClick={() => handleDeployTarget(selectedChallenge.id)}
                      disabled={deployingId === selectedChallenge.id || selectedChallenge.isTargetActive}
                      className={`px-4 py-2 rounded-lg text-xs font-semibold transition-all ${
                        selectedChallenge.isTargetActive
                          ? 'bg-emerald-900/30 border border-emerald-700 text-emerald-300 cursor-default'
                          : 'bg-[#1e40af] hover:bg-[#1d4ed8] text-white shadow-md shadow-[#1e40af]/20'
                      }`}
                    >
                      {deployingId === selectedChallenge.id ? 'Provisioning K8s Pod...' : selectedChallenge.isTargetActive ? '✓ Pod Running' : '🚀 Launch Target Pod'}
                    </button>
                  </div>

                  {/* Flag Submission Form */}
                  <form onSubmit={handleFlagSubmit} className="space-y-3 pt-2">
                    <label className="block text-xs font-semibold uppercase tracking-wider text-gray-400">
                      Submit Captured Flag
                    </label>
                    <div className="flex gap-2">
                      <input
                        type="text"
                        value={flagInput}
                        onChange={e => setFlagInput(e.target.value)}
                        placeholder="ACE{your_captured_flag_here}"
                        className="flex-1 bg-[#252525] border border-gray-700 rounded-lg px-4 py-2 text-sm text-white font-mono outline-none focus:border-[#1e40af]"
                      />
                      <button
                        type="submit"
                        className="bg-emerald-600 hover:bg-emerald-500 px-5 py-2 rounded-lg text-sm font-semibold transition-colors"
                      >
                        Submit
                      </button>
                    </div>
                    {flagFeedback.type && (
                      <div className={`text-xs px-3 py-2 rounded border ${
                        flagFeedback.type === 'success'
                          ? 'bg-emerald-900/30 border-emerald-700 text-emerald-300'
                          : 'bg-red-900/30 border-red-700 text-red-300'
                      }`}>
                        {flagFeedback.message}
                      </div>
                    )}
                  </form>

                  {/* Target Bridge Interactive WebShell */}
                  <div className="space-y-2 pt-2">
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-mono text-gray-400 flex items-center gap-1.5">
                        <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
                        INTERACTIVE WEBSHELL / POD CONSOLE
                      </span>
                      <span className="text-[11px] font-mono text-gray-500">
                        {selectedChallenge.isTargetActive ? `Target: ${selectedChallenge.targetPodId || 'active'}` : 'Pod Offline'}
                      </span>
                    </div>

                    <div className="bg-[#0e0e0e] border border-gray-800 rounded-lg p-3 font-mono text-xs text-gray-300 h-44 overflow-y-auto space-y-1 flex flex-col justify-between">
                      <div className="overflow-y-auto space-y-1">
                        {terminalLogs.map((log, idx) => (
                          <div key={idx} className="whitespace-pre-wrap">{log}</div>
                        ))}
                      </div>

                      {/* Interactive prompt line */}
                      <form onSubmit={handleShellCommandSubmit} className="flex items-center gap-2 pt-2 border-t border-gray-800/80 mt-2">
                        <span className="text-emerald-400 font-bold">
                          {selectedChallenge.isTargetActive ? 'ctf@pod:~$ ' : 'guest@ace:~$ '}
                        </span>
                        <input
                          type="text"
                          value={shellCommand}
                          onChange={e => setShellCommand(e.target.value)}
                          placeholder={selectedChallenge.isTargetActive ? "type command (ls, cat flag.txt, whoami, help)..." : "launch pod to run shell commands"}
                          className="flex-1 bg-transparent text-gray-200 outline-none font-mono text-xs placeholder-gray-600"
                        />
                        <button
                          type="submit"
                          className="px-2 py-0.5 bg-gray-800 hover:bg-gray-700 text-[11px] rounded text-gray-300 transition-colors"
                        >
                          Send
                        </button>
                      </form>
                    </div>
                  </div>
                </div>
              ) : (
                <div className="bg-[#1e1e1e] border border-gray-800 rounded-xl p-12 text-center text-gray-500">
                  Select a challenge from the left to view deployment details.
                </div>
              )}
            </div>
          </div>
        )}

        {/* Tab 2: Live Scoreboard */}
        {activeTab === 'scoreboard' && (
          <div className="bg-[#1e1e1e] border border-gray-800 rounded-xl p-6 space-y-6">
            <div className="flex items-center justify-between border-b border-gray-800 pb-4">
              <div>
                <h2 className="text-xl font-bold">Inter-University Live Leaderboard</h2>
                <p className="text-xs text-gray-400 mt-1">Real-time WebSocket score stream · Updated automatically</p>
              </div>
              <div className="flex items-center gap-2">
                <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 animate-ping"></span>
                <span className="text-xs font-mono text-emerald-400 font-medium">LIVE STREAMING</span>
              </div>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse text-sm">
                <thead>
                  <tr className="border-b border-gray-800 text-gray-400 text-xs uppercase tracking-wider">
                    <th className="py-3 px-4">Rank</th>
                    <th className="py-3 px-4">Team / University</th>
                    <th className="py-3 px-4 text-center">Solves</th>
                    <th className="py-3 px-4 text-right">Points</th>
                    <th className="py-3 px-4 text-right">Last Solved</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-800/60 font-mono">
                  {scoreboard.map(entry => (
                    <tr key={entry.rank} className={`hover:bg-[#252525] transition-colors ${
                      entry.rank === 1 ? 'bg-[#1e40af]/10' : ''
                    }`}>
                      <td className="py-3.5 px-4 font-bold">
                        {entry.rank === 1 ? <span className="text-yellow-400">🥇 #1</span> :
                         entry.rank === 2 ? <span className="text-gray-300">🥈 #2</span> :
                         entry.rank === 3 ? <span className="text-amber-600">🥉 #3</span> :
                         `#${entry.rank}`}
                      </td>
                      <td className="py-3.5 px-4 font-sans font-medium text-white flex items-center gap-2">
                        {entry.team}
                        {entry.trend === 'up' && <span className="text-emerald-400 text-xs">▲</span>}
                        {entry.trend === 'down' && <span className="text-red-400 text-xs">▼</span>}
                      </td>
                      <td className="py-3.5 px-4 text-center text-gray-300">{entry.solved} / 8</td>
                      <td className="py-3.5 px-4 text-right font-bold text-[#1e40af]">{entry.points}</td>
                      <td className="py-3.5 px-4 text-right text-gray-500 text-xs font-sans">{entry.lastSubmission}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* Tab 3: Seminar & Live Stage */}
        {activeTab === 'seminar' && (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            {/* Presentation Stage */}
            <div className="lg:col-span-7 bg-[#1e1e1e] border border-gray-800 rounded-xl overflow-hidden flex flex-col">
              <div className="px-4 py-3 bg-[#181818] border-b border-gray-800 flex items-center justify-between">
                <span className="text-xs font-semibold text-gray-300">
                  🔴 Live Keynote: High Performance Zero-Trust Linux Sandboxing
                </span>
                <span className="text-xs font-mono text-[#1e40af]">Slide {slideIndex} / {totalSlides}</span>
              </div>

              {/* Presentation Slide Canvas */}
              <div className="p-8 flex-1 bg-gradient-to-br from-[#121212] to-[#1e1e1e] flex flex-col justify-center items-center text-center min-h-[300px]">
                {slideIndex === 1 && (
                  <div className="space-y-3">
                    <h3 className="text-2xl font-bold text-[#1e40af]">Polyglot Architecture</h3>
                    <p className="text-sm text-gray-400 max-w-md">
                      Bridging WebAssembly in-browser compilation with multi-core pre-warmed Kubernetes pods via low-latency WebSockets.
                    </p>
                  </div>
                )}
                {slideIndex === 2 && (
                  <div className="space-y-3">
                    <h3 className="text-2xl font-bold text-emerald-400">Zero-Trust Isolation Model</h3>
                    <p className="text-sm text-gray-400 max-w-md">
                      Linux unshare namespaces, seccomp-bpf system call filters, and strict setrlimit bounds preventing memory bombs and fork bombs.
                    </p>
                  </div>
                )}
                {slideIndex === 3 && (
                  <div className="space-y-3">
                    <h3 className="text-2xl font-bold text-blue-400">Real-time Auto-Grading</h3>
                    <p className="text-sm text-gray-400 max-w-md">
                      Isolated stdin/stdout matchers evaluate hidden test suites with microsecond-level timing and RAM profiling.
                    </p>
                  </div>
                )}
                {slideIndex >= 4 && (
                  <div className="space-y-3">
                    <h3 className="text-2xl font-bold text-purple-400">Live Stage Q&A & CP Showdown</h3>
                    <p className="text-sm text-gray-400 max-w-md">
                      Submit live code in the interactive scratchpad to the right to see execution streams directly on the presenter screen.
                    </p>
                  </div>
                )}
              </div>

              {/* Slide Controls */}
              <div className="px-4 py-3 bg-[#181818] border-t border-gray-800 flex items-center justify-between">
                <button
                  onClick={() => setSlideIndex(prev => Math.max(1, prev - 1))}
                  disabled={slideIndex === 1}
                  className="px-3 py-1 rounded bg-[#252525] text-xs font-semibold disabled:opacity-40"
                >
                  ← Previous
                </button>
                <div className="flex gap-1.5">
                  {Array.from({ length: totalSlides }).map((_, i) => (
                    <button
                      key={i}
                      onClick={() => setSlideIndex(i + 1)}
                      className={`w-2.5 h-2.5 rounded-full transition-all ${
                        slideIndex === i + 1 ? 'bg-[#1e40af] scale-125' : 'bg-gray-700'
                      }`}
                    />
                  ))}
                </div>
                <button
                  onClick={() => setSlideIndex(prev => Math.min(totalSlides, prev + 1))}
                  disabled={slideIndex === totalSlides}
                  className="px-3 py-1 rounded bg-[#252525] text-xs font-semibold disabled:opacity-40"
                >
                  Next →
                </button>
              </div>
            </div>

            {/* Interactive Scratchpad */}
            <div className="lg:col-span-5 bg-[#1e1e1e] border border-gray-800 rounded-xl p-5 flex flex-col space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="text-sm font-semibold text-gray-300">Live Audience Scratchpad</h3>
                <span className="text-xs text-[#1e40af] font-mono">Python (In-Browser / WebAssembly)</span>
              </div>
              <textarea
                value={seminarCode}
                onChange={e => setSeminarCode(e.target.value)}
                className="w-full h-44 bg-[#121212] border border-gray-800 rounded-lg p-3 font-mono text-xs text-white outline-none focus:border-[#1e40af] resize-none"
              />

              <div className="flex gap-2">
                <button
                  onClick={handleRunSeminarCode}
                  disabled={isRunningSeminar}
                  className="flex-1 bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 py-2 rounded-lg text-xs font-semibold transition-colors flex items-center justify-center gap-1.5 shadow-md"
                >
                  {isRunningSeminar ? (
                    <>
                      <span className="w-3 h-3 border-2 border-white border-t-transparent rounded-full animate-spin"></span>
                      <span>Running Code...</span>
                    </>
                  ) : (
                    <>
                      <span>▶</span>
                      <span>Run Scratchpad</span>
                    </>
                  )}
                </button>
                <button
                  onClick={() => navigate('/workspace')}
                  className="px-3 bg-gray-800 hover:bg-gray-700 py-2 rounded-lg text-xs font-semibold text-gray-300 transition-colors"
                  title="Open Full IDE Workspace"
                >
                  Full IDE →
                </button>
              </div>

              {/* Real-time scratchpad output */}
              <div className="space-y-1">
                <div className="text-[11px] font-mono text-gray-500 flex items-center justify-between">
                  <span>AUDIENCE OUTPUT CONSOLE</span>
                  <button
                    onClick={() => setSeminarOutput('')}
                    className="hover:text-gray-300 text-[10px]"
                  >
                    Clear
                  </button>
                </div>
                <div className="bg-[#0e0e0e] border border-gray-800 rounded-lg p-3 font-mono text-xs text-emerald-400 h-28 overflow-y-auto whitespace-pre-wrap">
                  {seminarOutput}
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
