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
      setMessage(`Credits set to ${val}`);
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
      setMessage(`Force-WASM: ${res.force_wasm ? 'ON' : 'OFF'}`);
    } catch (err: any) {
      setMessage('Error: ' + err.message);
    }
  };

  if (loading) return <div className="min-h-screen bg-[#121212] text-white p-6"><p className="text-gray-500">Loading...</p></div>;

  return (
    <div className="min-h-screen bg-[#121212] text-white">
      <header className="flex items-center justify-between px-6 py-3 bg-[#1e1e1e] border-b border-gray-800">
        <div className="flex items-center gap-4">
          <button onClick={() => navigate('/')} className="text-gray-400 hover:text-white">&larr; Dashboard</button>
          <h1 className="text-xl font-bold text-[#aa3bff]">Admin Panel</h1>
          <span className="text-sm text-gray-500">{user?.displayName}</span>
        </div>
      </header>

      <div className="p-6 max-w-4xl mx-auto space-y-6">
        {message && (
          <div className="bg-blue-900/30 border border-blue-700 text-blue-300 px-4 py-2 rounded text-sm">{message}</div>
        )}

        {/* Credit overview */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4">
            <div className="text-2xl font-bold text-[#aa3bff]">{credits.toFixed(1)}</div>
            <div className="text-sm text-gray-400">Current Credits</div>
          </div>
          <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4">
            <div className="text-2xl font-bold text-yellow-400">{burnRate?.total_spent.toFixed(1) || '0.0'}</div>
            <div className="text-sm text-gray-400">Total Spent</div>
          </div>
          <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4">
            <div className="text-2xl font-bold text-blue-400">{burnRate?.total_executions || 0}</div>
            <div className="text-sm text-gray-400">Total Executions</div>
          </div>
        </div>

        {/* Allocate credits */}
        <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4">
          <h3 className="font-semibold mb-3">Allocate Compute Credits</h3>
          <div className="flex gap-2">
            <input
              value={newCredits}
              onChange={e => setNewCredits(e.target.value)}
              type="number"
              step="100"
              placeholder="Credit amount"
              className="flex-1 bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none"
            />
            <button onClick={handleAllocate} className="bg-[#aa3bff] hover:bg-[#912ee6] px-4 rounded text-sm font-semibold">
              Set Credits
            </button>
          </div>
          {burnRate && (
            <p className="text-xs text-gray-500 mt-2">
              Avg cost/execution: {burnRate.avg_cost_per_execution} credits
            </p>
          )}
        </div>

        {/* Force WASM toggle */}
        <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4 flex items-center justify-between">
          <div>
            <h3 className="font-semibold">Force WASM Mode</h3>
            <p className="text-sm text-gray-400">When enabled, student code runs in-browser via WASM to save cloud credits.</p>
          </div>
          <button
            onClick={handleToggleWasm}
            className={`px-4 py-2 rounded text-sm font-semibold transition-colors ${
              forceWasm
                ? 'bg-green-600 hover:bg-green-700'
                : 'bg-gray-700 hover:bg-gray-600'
            }`}
          >
            {forceWasm ? 'ON' : 'OFF'}
          </button>
        </div>
      </div>
    </div>
  );
};
