import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import { api } from '../services/api';

export const AdminDashboard: React.FC = () => {
  const navigate = useNavigate();
  const { user } = useAuthStore();
  const [credits, setCredits] = useState(0);
  const [burnRate, setBurnRate] = useState<any>(null);
  const [forceWasm, setForceWasm] = useState(false);
  const [newCredits, setNewCredits] = useState('');
  const [message, setMessage] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    try {
      const billing = await api.getBillingCredits();
      setCredits(billing.compute_credits_remaining);
      const br = await api.getBurnRate();
      setBurnRate(br);
    } catch { /* */ }
    setLoading(false);
  };

  const handleAllocate = async () => {
    const val = parseFloat(newCredits);
    if (isNaN(val) || val < 0) return;
    try {
      await api.setTenantCredits(val);
      setMessage(`Compute credits allocated: ${val}`);
      loadData();
      setNewCredits('');
    } catch (err: any) {
      setMessage('Error: ' + err.message);
    }
  };

  const handleToggleWasm = async () => {
    try {
      const res = await api.toggleForceWasm(!forceWasm);
      setForceWasm(res.force_wasm);
      setMessage(`Client-side WASM policy: ${res.force_wasm ? 'ENFORCED (Zero Cloud Cost)' : 'STANDARD (Hybrid K8s)'}`);
    } catch (err: any) {
      setMessage('Error: ' + err.message);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-950 text-slate-100 p-6 flex items-center justify-center font-sans">
        <p className="text-slate-400 text-sm">Loading institutional management console...</p>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 font-sans selection:bg-blue-800 selection:text-white">
      <header className="flex items-center justify-between px-6 py-3.5 bg-slate-900 border-b border-slate-800 shadow-sm">
        <div className="flex items-center gap-4">
          <button onClick={() => navigate('/')} className="text-xs text-slate-400 hover:text-white transition-colors">
            &larr; Institutional Dashboard
          </button>
          <div className="h-4 w-px bg-slate-800" />
          <h1 className="text-base font-serif font-bold text-slate-100 tracking-tight">University Administration</h1>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={() => navigate('/admin/monitoring')}
            className="flex items-center gap-2 px-3 py-1.5 bg-blue-900/40 hover:bg-blue-850 text-blue-300 border border-blue-700/50 rounded-md text-xs font-medium tracking-wide transition-all shadow-sm"
          >
            <span>Observability & Audit Hub</span>
            <span className="inline-block w-2 h-2 rounded-full bg-emerald-400 ring-2 ring-emerald-500/20"></span>
          </button>
          <span className="text-xs text-slate-400 font-mono bg-slate-950 px-2 py-1 rounded border border-slate-800">
            {user?.displayName || 'Administrator'}
          </span>
        </div>
      </header>

      <div className="p-6 max-w-4xl mx-auto space-y-5">
        {message && (
          <div className="bg-blue-950/60 border border-blue-800 text-blue-200 px-4 py-2 rounded-md text-xs font-mono">
            {message}
          </div>
        )}

        {/* Observability Quick Banner */}
        <div className="bg-slate-900 border border-slate-800 rounded-lg p-4 flex flex-wrap items-center justify-between gap-4 shadow-sm">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-md bg-blue-950 border border-blue-800 flex items-center justify-center text-blue-400 font-bold text-sm">
              🏛️
            </div>
            <div>
              <h2 className="text-sm font-serif font-bold text-slate-100">Research Computing & Platform Audit Ledger</h2>
              <p className="text-xs text-slate-400">Live Prometheus metrics, sandbox node pools, and tamper-evident exam proctor audit logs.</p>
            </div>
          </div>
          <button
            onClick={() => navigate('/admin/monitoring')}
            className="px-3.5 py-1.5 bg-blue-700 hover:bg-blue-600 text-white rounded-md text-xs font-semibold tracking-wide shadow-sm transition-all shrink-0"
          >
            Launch Observatory &rarr;
          </button>
        </div>

        {/* Credit overview */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3.5">
          <div className="bg-slate-900 border border-slate-800 rounded-lg p-4 space-y-1">
            <div className="text-2xl font-bold font-mono text-slate-100">{credits.toFixed(1)}</div>
            <div className="text-xs text-slate-400 uppercase tracking-wider font-semibold">Available Quota (Credits)</div>
          </div>
          <div className="bg-slate-900 border border-slate-800 rounded-lg p-4 space-y-1">
            <div className="text-2xl font-bold font-mono text-amber-400">{burnRate?.total_spent?.toFixed(1) || '0.0'}</div>
            <div className="text-xs text-slate-400 uppercase tracking-wider font-semibold">Term Expenditure</div>
          </div>
          <div className="bg-slate-900 border border-slate-800 rounded-lg p-4 space-y-1">
            <div className="text-2xl font-bold font-mono text-blue-400">{burnRate?.total_executions || 0}</div>
            <div className="text-xs text-slate-400 uppercase tracking-wider font-semibold">Total Executions</div>
          </div>
        </div>

        {/* Allocate credits */}
        <div className="bg-slate-900 border border-slate-800 rounded-lg p-4 space-y-3 shadow-sm">
          <h3 className="text-xs font-bold text-slate-200 uppercase tracking-wider">Allocate Departmental Compute Quota</h3>
          <div className="flex gap-2">
            <input
              value={newCredits}
              onChange={e => setNewCredits(e.target.value)}
              type="number"
              step="100"
              placeholder="Enter credit balance..."
              className="flex-1 bg-slate-950 border border-slate-700 rounded-md px-3 py-1.5 text-xs text-slate-100 font-mono outline-none focus:border-blue-500"
            />
            <button
              onClick={handleAllocate}
              className="bg-blue-700 hover:bg-blue-600 px-4 py-1.5 rounded-md text-xs font-semibold text-white shadow-sm transition-colors"
            >
              Update Allocation
            </button>
          </div>
          {burnRate && (
            <p className="text-[11px] text-slate-400 font-mono">
              Average cost per student execution: {burnRate.avg_cost_per_execution} credits
            </p>
          )}
        </div>

        {/* Force WASM toggle */}
        <div className="bg-slate-900 border border-slate-800 rounded-lg p-4 flex items-center justify-between shadow-sm">
          <div>
            <h3 className="text-xs font-bold text-slate-200 uppercase tracking-wider">Enforce In-Browser WASM Mode</h3>
            <p className="text-xs text-slate-400 mt-0.5">When active, student code executions run strictly inside browser WebAssembly engines to preserve cloud budget.</p>
          </div>
          <button
            onClick={handleToggleWasm}
            className={`px-3.5 py-1.5 rounded-md text-xs font-semibold transition-colors ${
              forceWasm
                ? 'bg-emerald-700 hover:bg-emerald-600 text-white'
                : 'bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700'
            }`}
          >
            {forceWasm ? 'ENFORCED' : 'DISABLED'}
          </button>
        </div>
      </div>
    </div>
  );
};
