import React, { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { api } from '../services/api';

export const CourseModulesPage: React.FC = () => {
  const { courseId } = useParams<{ courseId: string }>();
  const navigate = useNavigate();
  const [modules, setModules] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [showForm, setShowForm] = useState(false);
  const [mTitle, setMTitle] = useState('');
  const [mDesc, setMDesc] = useState('');
  const [mContentType, setMContentType] = useState('lesson');
  const [mSortOrder, setMSortOrder] = useState('0');
  const [mParentId, setMParentId] = useState('');
  const [mError, setMError] = useState('');
  const [editingId, setEditingId] = useState<string | null>(null);

  if (!courseId) return null;

  const loadModules = async () => {
    setLoading(true);
    try {
      const data = await api.getTeacherModules(courseId);
      setModules(data);
    } catch (err: any) {
      setError(err.message);
    }
    setLoading(false);
  };

  useEffect(() => { loadModules(); }, [courseId]);

  const handleSubmit = async () => {
    if (!mTitle.trim()) { setMError('Title is required.'); return; }
    setMError('');
    try {
      const body: any = {
        title: mTitle.trim(),
        description: mDesc.trim(),
        content_type: mContentType,
        sort_order: parseInt(mSortOrder) || 0,
      };
      if (mParentId.trim()) body.parent_id = mParentId.trim();
      if (editingId) {
        await api.updateModule(courseId, editingId, body);
      } else {
        await api.createModule(courseId, body);
      }
      resetForm();
      loadModules();
    } catch (err: any) {
      setMError(err.message);
    }
  };

  const resetForm = () => {
    setMTitle(''); setMDesc(''); setMContentType('lesson'); setMSortOrder('0');
    setMParentId(''); setShowForm(false); setEditingId(null);
  };

  const handleEdit = (m: any) => {
    setMTitle(m.title);
    setMDesc(m.description || '');
    setMContentType(m.content_type || 'lesson');
    setMSortOrder(String(m.sort_order || 0));
    setMParentId(m.parent_id || '');
    setEditingId(m.id);
    setShowForm(true);
  };

  const handleDelete = async (id: string) => {
    if (!confirm('Delete this module and all children?')) return;
    try {
      await api.deleteModule(courseId, id);
      loadModules();
    } catch (err: any) {
      setError(err.message);
    }
  };

  const handleMove = async (m: any, direction: -1 | 1) => {
    const newOrder = (m.sort_order || 0) + direction;
    if (newOrder < 0) return;
    try {
      await api.updateModule(courseId, m.id, { sort_order: newOrder });
      loadModules();
    } catch (err: any) {
      setError(err.message);
    }
  };

  const sorted = [...modules].sort((a, b) => (a.sort_order || 0) - (b.sort_order || 0));
  const childrenOf = (parentId: string) => sorted.filter(m => m.parent_id === parentId);
  const roots = sorted.filter(m => !m.parent_id);

  const renderModule = (m: any, depth: number = 0) => {
    const kids = childrenOf(m.id);
    return (
      <React.Fragment key={m.id}>
        <div className={`bg-[#1e1e1e] border border-gray-800 rounded-lg px-4 py-3 flex items-center justify-between`} style={{ marginLeft: depth * 24 }}>
          <div>
            <span className="font-medium">{m.title}</span>
            <span className="ml-2 text-xs px-2 py-0.5 rounded bg-[#2d2d2d] text-gray-400">{m.content_type}</span>
            <span className="ml-2 text-xs text-gray-600">#{m.sort_order}</span>
            {m.description && <p className="text-xs text-gray-500 mt-1">{m.description}</p>}
          </div>
          <div className="flex items-center gap-2">
            <button onClick={() => handleMove(m, -1)} className="text-xs text-gray-500 hover:text-white" title="Move up">&#9650;</button>
            <button onClick={() => handleMove(m, 1)} className="text-xs text-gray-500 hover:text-white" title="Move down">&#9660;</button>
            <button onClick={() => handleEdit(m)} className="text-xs text-[#aa3bff] hover:underline">Edit</button>
            <button onClick={() => handleDelete(m.id)} className="text-xs text-red-400 hover:underline">Delete</button>
          </div>
        </div>
        {kids.map(kid => renderModule(kid, depth + 1))}
      </React.Fragment>
    );
  };

  return (
    <div className="min-h-screen bg-[#121212] text-white">
      <header className="flex items-center justify-between px-6 py-3 bg-[#1e1e1e] border-b border-gray-800">
        <div className="flex items-center gap-4">
          <button onClick={() => navigate(`/teacher/courses/${courseId}`)} className="text-gray-400 hover:text-white">&larr;</button>
          <h1 className="text-xl font-bold text-[#aa3bff]">Course Modules</h1>
          <span className="text-sm text-gray-500">{modules.length} modules</span>
        </div>
      </header>

      <div className="p-6 max-w-5xl mx-auto space-y-4">
        {error && <div className="bg-red-900/30 border border-red-700 text-red-300 px-4 py-2 rounded text-sm">{error}</div>}

        <div className="flex items-center justify-end">
          <button onClick={() => { setShowForm(!showForm); setEditingId(null); setMTitle(''); setMDesc(''); setMContentType('lesson'); setMSortOrder('0'); setMParentId(''); }} className="text-sm text-[#aa3bff] hover:underline">
            {showForm ? 'Cancel' : '+ New Module'}
          </button>
        </div>

        {showForm && (
          <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4 space-y-3">
            <h3 className="text-sm font-semibold">{editingId ? 'Edit Module' : 'Create Module'}</h3>
            {mError && <p className="text-red-400 text-xs">{mError}</p>}
            <input value={mTitle} onChange={e => setMTitle(e.target.value)} placeholder="Title"
              className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none" />
            <textarea value={mDesc} onChange={e => setMDesc(e.target.value)} placeholder="Description"
              className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none min-h-[60px]" />
            <div className="grid grid-cols-3 gap-3">
              <div>
                <label className="block text-xs text-gray-500 mb-1">Content Type</label>
                <select value={mContentType} onChange={e => setMContentType(e.target.value)}
                  className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none">
                  <option value="lesson">Lesson</option>
                  <option value="quiz">Quiz</option>
                  <option value="assignment">Assignment</option>
                  <option value="resource">Resource</option>
                </select>
              </div>
              <div>
                <label className="block text-xs text-gray-500 mb-1">Sort Order</label>
                <input value={mSortOrder} onChange={e => setMSortOrder(e.target.value)} type="number"
                  className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none" />
              </div>
              <div>
                <label className="block text-xs text-gray-500 mb-1">Parent ID (optional)</label>
                <input value={mParentId} onChange={e => setMParentId(e.target.value)} placeholder="Empty = root"
                  className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none" />
              </div>
            </div>
            <button onClick={handleSubmit} className="bg-[#aa3bff] hover:bg-[#912ee6] px-4 py-1.5 rounded text-sm font-semibold">
              {editingId ? 'Update' : 'Create'}
            </button>
          </div>
        )}

        {loading ? (
          <div className="text-gray-500 text-sm">Loading modules...</div>
        ) : modules.length === 0 ? (
          <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-8 text-center">
            <p className="text-gray-500">No modules yet. Add course content to get started.</p>
          </div>
        ) : (
          <div className="space-y-2">
            {roots.map(m => renderModule(m))}
          </div>
        )}
      </div>
    </div>
  );
};
