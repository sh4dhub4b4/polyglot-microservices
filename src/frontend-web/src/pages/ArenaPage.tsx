import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';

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

export const ArenaPage: React.FC = () => {
  const navigate = useNavigate();
  const { user, logout } = useAuthStore();

  const [activeTab, setActiveTab] = useState<'challenges' | 'scoreboard' | 'seminar'>('challenges');
  const [challenges, setChallenges] = useState<Challenge[]>(INITIAL_CHALLENGES);
  const [selectedChallenge, setSelectedChallenge] = useState<Challenge | null>(challenges[0]);
  const [flagInput, setFlagInput] = useState('');
  const [flagFeedback, setFlagFeedback] = useState<{ type: 'success' | 'error' | null; message: string }>({ type: null, message: '' });
  const [deployingId, setDeployingId] = useState<string | null>(null);

  // Terminal log simulation for CTF
  const [terminalLogs, setTerminalLogs] = useState<string[]>([
    '\x1b[36m[*] CTF Target Bridge initialized.\x1b[0m',
    '[*] Select a challenge and deploy a zero-trust target pod to begin.'
  ]);

  // Slide index for seminar mode
  const [slideIndex, setSlideIndex] = useState(1);
  const totalSlides = 5;

  const handleDeployTarget = (chalId: string) => {
    setDeployingId(chalId);
    setTerminalLogs(prev => [
      ...prev,
      `\x1b[33m[+] Requesting isolated K8s container for ${chalId} on eci-sandboxes namespace...\x1b[0m`
    ]);

    setTimeout(() => {
      setChallenges(prev => prev.map(c => c.id === chalId ? { ...c, isTargetActive: true, targetPodId: `pod-${Math.random().toString(36).substring(2, 7)}` } : c));
      setDeployingId(null);
      setTerminalLogs(prev => [
        ...prev,
        `\x1b[32m[✓] Target pod deployed successfully! Endpoint: tcp://sandbox.ace.internal:9001\x1b[0m`,
        `[i] Memory Limit: 64MB | Network: Isolated egress | Seccomp: STRICT`
      ]);
    }, 1200);
  };

  const handleFlagSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!flagInput.trim()) return;

    if (flagInput.trim().toUpperCase().includes('ACE{') || flagInput.trim() === 'ACE{STACK_SMASHED_2026}') {
      setFlagFeedback({ type: 'success', message: `[+] Correct Flag! +${selectedChallenge?.points || 150} points awarded.` });
      if (selectedChallenge) {
        setChallenges(prev => prev.map(c => c.id === selectedChallenge.id ? { ...c, isSolved: true } : c));
      }
      setTerminalLogs(prev => [...prev, `\x1b[32m[+] Flag submitted successfully for ${selectedChallenge?.title}\x1b[0m`]);
    } else {
      setFlagFeedback({ type: 'error', message: '[-] Invalid flag. Check payload and try again.' });
      setTerminalLogs(prev => [...prev, `\x1b[31m[-] Invalid flag attempt: ${flagInput}\x1b[0m`]);
    }
    setFlagInput('');
  };

  return (
    <div className="min-h-screen bg-[#121212] text-white flex flex-col">
      {/* Top Navigation Bar */}
      <header className="flex items-center justify-between px-6 py-3 bg-[#1e1e1e] border-b border-gray-800">
        <div className="flex items-center gap-6">
          <div className="flex items-center gap-2 cursor-pointer" onClick={() => navigate('/')}>
            <span className="text-xl font-bold bg-gradient-to-r from-[#aa3bff] to-indigo-400 bg-clip-text text-transparent">
              Ace 2.0
            </span>
            <span className="text-xs px-2 py-0.5 rounded bg-[#aa3bff]/20 text-[#aa3bff] border border-[#aa3bff]/40 font-mono">
              ARENA
            </span>
          </div>

          <nav className="flex items-center gap-1 bg-[#121212] p-1 rounded-lg border border-gray-800">
            <button
              onClick={() => setActiveTab('challenges')}
              className={`px-3 py-1.5 rounded-md text-xs font-semibold transition-all ${
                activeTab === 'challenges' ? 'bg-[#aa3bff] text-white shadow-sm' : 'text-gray-400 hover:text-white'
              }`}
            >
              🚩 CTF Challenges
            </button>
            <button
              onClick={() => setActiveTab('scoreboard')}
              className={`px-3 py-1.5 rounded-md text-xs font-semibold transition-all ${
                activeTab === 'scoreboard' ? 'bg-[#aa3bff] text-white shadow-sm' : 'text-gray-400 hover:text-white'
              }`}
            >
              📊 Live Scoreboard
            </button>
            <button
              onClick={() => setActiveTab('seminar')}
              className={`px-3 py-1.5 rounded-md text-xs font-semibold transition-all ${
                activeTab === 'seminar' ? 'bg-[#aa3bff] text-white shadow-sm' : 'text-gray-400 hover:text-white'
              }`}
            >
              🎥 Seminar & Live Stage
            </button>
          </nav>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={() => navigate('/workspace')}
            className="border border-gray-700 hover:border-[#aa3bff] px-3 py-1.5 rounded text-xs font-medium transition-colors"
          >
            💻 Workspace
          </button>
          <button
            onClick={() => navigate('/')}
            className="border border-gray-700 hover:border-[#aa3bff] px-3 py-1.5 rounded text-xs font-medium transition-colors"
          >
            🎓 Classroom
          </button>
          <div className="text-right pl-2 border-l border-gray-800 text-xs">
            <div className="text-gray-300 font-medium">{user?.displayName || 'Student Rep'}</div>
            <div className="text-emerald-400 font-mono">1,450 PTS</div>
          </div>
          <button onClick={() => { logout(); navigate('/login'); }} className="text-gray-500 hover:text-white text-xs ml-2">
            Logout
          </button>
        </div>
      </header>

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
                        ? 'bg-[#1e1e1e] border-[#aa3bff] shadow-lg shadow-[#aa3bff]/10 ring-1 ring-[#aa3bff]'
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
                        <span className="text-sm font-bold text-[#aa3bff] font-mono">{c.points} PTS</span>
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
                        <span className="text-xs font-mono text-[#aa3bff] bg-[#aa3bff]/10 px-2.5 py-0.5 rounded border border-[#aa3bff]/20">
                          {selectedChallenge.category}
                        </span>
                        <span className="text-xs text-gray-400">Difficulty: {selectedChallenge.difficulty}</span>
                      </div>
                      <h2 className="text-xl font-bold mt-1">{selectedChallenge.title}</h2>
                    </div>
                    <div className="text-right">
                      <div className="text-2xl font-black text-[#aa3bff] font-mono">{selectedChallenge.points}</div>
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
                          : 'bg-[#aa3bff] hover:bg-[#912ee6] text-white shadow-md shadow-[#aa3bff]/20'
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
                        className="flex-1 bg-[#252525] border border-gray-700 rounded-lg px-4 py-2 text-sm text-white font-mono outline-none focus:border-[#aa3bff]"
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

                  {/* Target Bridge Terminal Output */}
                  <div className="space-y-2 pt-2">
                    <span className="text-xs font-mono text-gray-500">TERMINAL OUTPUT / LOGS</span>
                    <div className="bg-[#0e0e0e] border border-gray-800 rounded-lg p-3 font-mono text-xs text-gray-300 h-32 overflow-y-auto space-y-1">
                      {terminalLogs.map((log, idx) => (
                        <div key={idx}>{log}</div>
                      ))}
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
                  {INITIAL_SCOREBOARD.map(entry => (
                    <tr key={entry.rank} className={`hover:bg-[#252525] transition-colors ${
                      entry.rank === 1 ? 'bg-[#aa3bff]/10' : ''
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
                      <td className="py-3.5 px-4 text-right font-bold text-[#aa3bff]">{entry.points}</td>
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
                <span className="text-xs font-mono text-[#aa3bff]">Slide {slideIndex} / {totalSlides}</span>
              </div>

              {/* Presentation Slide Canvas */}
              <div className="p-8 flex-1 bg-gradient-to-br from-[#121212] to-[#1e1e1e] flex flex-col justify-center items-center text-center min-h-[300px]">
                {slideIndex === 1 && (
                  <div className="space-y-3">
                    <h3 className="text-2xl font-bold text-[#aa3bff]">Polyglot Architecture</h3>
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
                        slideIndex === i + 1 ? 'bg-[#aa3bff] scale-125' : 'bg-gray-700'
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
                <span className="text-xs text-[#aa3bff] font-mono">Python / C++</span>
              </div>
              <textarea
                defaultValue={`# Live Interactive Seminar Test\ndef calculate_fibonacci(n):\n    a, b = 0, 1\n    for _ in range(n):\n        a, b = b, a + b\n    return a\n\nprint("Fibonacci(10):", calculate_fibonacci(10))`}
                className="w-full flex-1 min-h-[220px] bg-[#121212] border border-gray-800 rounded-lg p-3 font-mono text-xs text-white outline-none focus:border-[#aa3bff]"
              />
              <button
                onClick={() => navigate('/workspace')}
                className="w-full bg-[#aa3bff] hover:bg-[#912ee6] py-2 rounded-lg text-xs font-semibold transition-colors shadow-md"
              >
                Open Full IDE Workspace with xterm.js →
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
