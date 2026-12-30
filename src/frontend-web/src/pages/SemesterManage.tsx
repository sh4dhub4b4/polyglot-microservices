import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import { useCatalogStore } from '../store/catalogStore';

export const SemesterManage: React.FC = () => {
  const navigate = useNavigate();
  const { user } = useAuthStore();
  const { semesters, loading, loadSemesters, createSemester } = useCatalogStore();
  const [showForm, setShowForm] = useState(false);
  const [name, setName] = useState('');
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [formError, setFormError] = useState('');

  const isFaculty = user?.role === 'faculty' || user?.role === 'admin';

  useEffect(() => { loadSemesters(); }, []);

  const handleCreate = async () => {
    if (!name.trim() || !startDate || !endDate) {
      setFormError('All fields are required.');
      return;
    }
    setFormError('');
    try {
      await createSemester({ name: name.trim(), start_date: startDate, end_date: endDate });
      setName(''); setStartDate(''); setEndDate('');
      setShowForm(false);
      await loadSemesters();
    } catch (err: any) {
      setFormError(err.message);
    }
  };

  return (
    <div className="min-h-screen bg-[#121212] text-white">
      <header className="flex items-center justify-between px-6 py-3 bg-[#1e1e1e] border-b border-gray-800">
        <div className="flex items-center gap-4">
          <button onClick={() => navigate('/')} className="text-gray-400 hover:text-white">&larr; Dashboard</button>
          <h1 className="text-xl font-bold text-[#1e40af]">Semesters</h1>
        </div>
      </header>

      <div className="p-6 max-w-3xl mx-auto space-y-4">
        {formError && <div className="bg-red-900/30 border border-red-700 text-red-300 px-4 py-2 rounded text-sm">{formError}</div>}

        <div className="flex items-center justify-between">
          <p className="text-sm text-gray-400">{semesters.length} semesters</p>
          {isFaculty && (
            <button onClick={() => setShowForm(!showForm)} className="text-sm text-[#1e40af] hover:underline">
              {showForm ? 'Cancel' : '+ New Semester'}
            </button>
          )}
        </div>

        {showForm && (
          <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4 space-y-3">
            <h3 className="text-sm font-semibold">Create Semester</h3>
            <input value={name} onChange={e => setName(e.target.value)} placeholder="Name (e.g. Fall 2026)" className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none" />
            <div className="grid grid-cols-2 gap-3">
              <div><label className="block text-xs text-gray-500 mb-1">Start Date</label><input value={startDate} onChange={e => setStartDate(e.target.value)} type="date" className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none" /></div>
              <div><label className="block text-xs text-gray-500 mb-1">End Date</label><input value={endDate} onChange={e => setEndDate(e.target.value)} type="date" className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none" /></div>
            </div>
            <button onClick={handleCreate} className="bg-[#1e40af] hover:bg-[#1d4ed8] px-4 py-1.5 rounded text-sm font-semibold">Create</button>
          </div>
        )}

        {loading && <div className="text-gray-500 text-sm">Loading...</div>}

        {!loading && semesters.length === 0 && (
          <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-8 text-center">
            <p className="text-gray-500">No semesters yet.</p>
          </div>
        )}

        <div className="space-y-2">
          {semesters.map((sem) => (
            <div key={sem.id} className="bg-[#1e1e1e] border border-gray-800 rounded-lg px-4 py-3 flex items-center justify-between">
              <div>
                <span className="font-medium">{sem.name}</span>
                <span className="ml-3 text-xs text-gray-500">
                  {sem.start_date} → {sem.end_date}
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
