import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import { useCatalogStore, type CatalogEntry } from '../store/catalogStore';

export const CatalogPage: React.FC = () => {
  const navigate = useNavigate();
  const { user } = useAuthStore();
  const { catalog, loading, error, loadCatalog, createEntry, deleteEntry } = useCatalogStore();
  const [showForm, setShowForm] = useState(false);
  const [code, setCode] = useState('');
  const [title, setTitle] = useState('');
  const [credits, setCredits] = useState('3');
  const [description, setDescription] = useState('');
  const [prereqs, setPrereqs] = useState('');
  const [outcomes, setOutcomes] = useState('');
  const [syllabus, setSyllabus] = useState('');
  const [formError, setFormError] = useState('');
  const [expanded, setExpanded] = useState<string | null>(null);

  useEffect(() => { loadCatalog(); }, []);

  const isFaculty = user?.role === 'faculty' || user?.role === 'admin';

  const handleCreate = async () => {
    if (!code.trim() || !title.trim()) { setFormError('Code and Title are required.'); return; }
    setFormError('');
    try {
      await createEntry({
        code: code.trim(),
        title: title.trim(),
        credits: parseInt(credits) || 3,
        description,
        prerequisites: prereqs.split(',').map(s => s.trim()).filter(Boolean),
        learning_outcomes: outcomes.split('\n').map(s => s.trim()).filter(Boolean),
        syllabus,
      });
      setCode(''); setTitle(''); setDescription(''); setPrereqs(''); setOutcomes(''); setSyllabus('');
      setShowForm(false);
      await loadCatalog();
    } catch (err: any) {
      setFormError(err.message);
    }
  };

  return (
    <div className="min-h-screen bg-[#121212] text-white">
      <header className="flex items-center justify-between px-6 py-3 bg-[#1e1e1e] border-b border-gray-800">
        <div className="flex items-center gap-4">
          <button onClick={() => navigate('/')} className="text-gray-400 hover:text-white">&larr; Dashboard</button>
          <h1 className="text-xl font-bold text-[#aa3bff]">Course Catalog</h1>
        </div>
      </header>

      <div className="p-6 max-w-4xl mx-auto space-y-4">
        {error && <div className="bg-red-900/30 border border-red-700 text-red-300 px-4 py-2 rounded text-sm">{error}</div>}

        <div className="flex items-center justify-between">
          <p className="text-sm text-gray-400">{catalog.length} courses</p>
          {isFaculty && (
            <button onClick={() => setShowForm(!showForm)} className="text-sm text-[#aa3bff] hover:underline">
              {showForm ? 'Cancel' : '+ Add Course'}
            </button>
          )}
        </div>

        {showForm && (
          <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4 space-y-3">
            <h3 className="text-sm font-semibold mb-2">New Course Catalog Entry</h3>
            {formError && <p className="text-red-400 text-xs">{formError}</p>}
            <div className="grid grid-cols-3 gap-3">
              <input value={code} onChange={e => setCode(e.target.value)} placeholder="Code (e.g. CS201)" className="bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none" />
              <input value={title} onChange={e => setTitle(e.target.value)} placeholder="Title" className="col-span-2 bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none" />
            </div>
            <div className="grid grid-cols-3 gap-3">
              <input value={credits} onChange={e => setCredits(e.target.value)} placeholder="Credits" type="number" className="bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none" />
              <input value={prereqs} onChange={e => setPrereqs(e.target.value)} placeholder="Prerequisites (comma-separated codes)" className="col-span-2 bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none" />
            </div>
            <textarea value={description} onChange={e => setDescription(e.target.value)} placeholder="Description" className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none min-h-[60px]" />
            <textarea value={outcomes} onChange={e => setOutcomes(e.target.value)} placeholder="Learning outcomes (one per line)" className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none min-h-[60px]" />
            <textarea value={syllabus} onChange={e => setSyllabus(e.target.value)} placeholder="Syllabus" className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none min-h-[80px]" />
            <button onClick={handleCreate} className="bg-[#aa3bff] hover:bg-[#912ee6] px-4 py-1.5 rounded text-sm font-semibold">Create</button>
          </div>
        )}

        {loading && <div className="text-gray-500 text-sm">Loading...</div>}

        {!loading && catalog.length === 0 && (
          <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-8 text-center">
            <p className="text-gray-500">No courses in the catalog yet.</p>
          </div>
        )}

        <div className="space-y-2">
          {catalog.map((entry: CatalogEntry) => (
            <div key={entry.id} className="bg-[#1e1e1e] border border-gray-800 rounded-lg overflow-hidden">
              <button
                onClick={() => setExpanded(expanded === entry.id ? null : entry.id)}
                className="w-full flex items-center justify-between px-4 py-3 hover:bg-[#252525] transition-colors text-left"
              >
                <div className="flex items-center gap-3">
                  <span className="text-[#aa3bff] font-mono text-sm">{entry.code}</span>
                  <span className="font-medium">{entry.title}</span>
                  <span className="text-xs text-gray-500">{entry.credits} cr</span>
                </div>
                <span className={`text-gray-500 transition-transform ${expanded === entry.id ? 'rotate-180' : ''}`}>▼</span>
              </button>
              {expanded === entry.id && (
                <div className="border-t border-gray-800 px-4 py-3 space-y-2 text-sm">
                  {entry.description && <p className="text-gray-400">{entry.description}</p>}
                  {entry.prerequisites.length > 0 && (
                    <div><span className="text-gray-500">Prerequisites: </span>{entry.prerequisites.join(', ')}</div>
                  )}
                  {entry.learning_outcomes.length > 0 && (
                    <div>
                      <span className="text-gray-500">Learning Outcomes:</span>
                      <ul className="list-disc list-inside text-gray-400 ml-2">{entry.learning_outcomes.map((o, i) => <li key={i}>{o}</li>)}</ul>
                    </div>
                  )}
                  {entry.syllabus && (
                    <div><span className="text-gray-500">Syllabus:</span><pre className="text-gray-400 text-xs mt-1 whitespace-pre-wrap">{entry.syllabus}</pre></div>
                  )}
                  {isFaculty && (
                    <button onClick={() => deleteEntry(entry.id).then(() => loadCatalog())} className="text-red-400 hover:text-red-300 text-xs mt-2">Delete</button>
                  )}
                </div>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
