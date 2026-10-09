import React, { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { api } from '../services/api';

type Tab = 'roster' | 'assignments' | 'modules' | 'announcements' | 'resources' | 'progress';

export const TeacherCoursePage: React.FC = () => {
  const { courseId } = useParams<{ courseId: string }>();
  const navigate = useNavigate();
  const [tab, setTab] = useState<Tab>('roster');
  const [error, setError] = useState('');

  // Roster
  const [roster, setRoster] = useState<any[]>([]);
  const [enrollStudentId, setEnrollStudentId] = useState('');
  const [rosterLoading, setRosterLoading] = useState(false);

  // Assignments
  const [assignments, setAssignments] = useState<any[]>([]);
  const [showAssignmentForm, setShowAssignmentForm] = useState(false);
  const [aTitle, setATitle] = useState('');
  const [aDesc, setADesc] = useState('');
  const [aMaxMarks, setAMaxMarks] = useState('100');
  const [aDueDate, setADueDate] = useState('');
  const [aTests, setATests] = useState('');
  const [aError, setAError] = useState('');

  // Modules
  const [modules, setModules] = useState<any[]>([]);
  const [showModuleForm, setShowModuleForm] = useState(false);
  const [mTitle, setMTitle] = useState('');
  const [mDesc, setMDesc] = useState('');
  const [mContentType, setMContentType] = useState('lesson');
  const [mSortOrder, setMSortOrder] = useState('0');
  const [mParentId, setMParentId] = useState('');
  const [mError, setMError] = useState('');
  const [editingModuleId, setEditingModuleId] = useState<string | null>(null);

  // Announcements
  const [announcements, setAnnouncements] = useState<any[]>([]);
  const [showAnnForm, setShowAnnForm] = useState(false);
  const [annTitle, setAnnTitle] = useState('');
  const [annBody, setAnnBody] = useState('');

  // Resources
  const [resources, setResources] = useState<any[]>([]);
  const [showResourceForm, setShowResourceForm] = useState(false);
  const [rTitle, setRTitle] = useState('');
  const [rFileType, setRFileType] = useState('document');
  const [rFileUrl, setRFileUrl] = useState('');

  // Progress
  const [progressStudents, setProgressStudents] = useState<any[]>([]);

  if (!courseId) return null;

  const loadRoster = async () => {
    setRosterLoading(true);
    try {
      const data = await api.getCourseRoster(courseId);
      setRoster(data.students || []);
    } catch { /* */ }
    setRosterLoading(false);
  };

  const loadAssignments = async () => {
    try {
      const courses = await api.getTeacherCourses();
      const course = courses.find((c: any) => c.id === courseId);
      if (course) {
        const subs = await api.getStudentAssignments(courseId).catch(() => []);
        setAssignments(subs);
      }
    } catch { /* */ }
  };

  const loadModules = async () => {
    try {
      const data = await api.getTeacherModules(courseId);
      setModules(data);
    } catch { /* */ }
  };

  const loadAnnouncements = async () => {
    try {
      const data = await api.getTeacherAnnouncements(courseId);
      setAnnouncements(data);
    } catch { /* */ }
  };

  const loadResources = async () => {
    try {
      const data = await api.getTeacherResources(courseId);
      setResources(data);
    } catch { /* */ }
  };

  const loadProgress = async () => {
    try {
      const data = await api.getCourseProgress(courseId);
      setProgressStudents(data.students || []);
    } catch { /* */ }
  };

  useEffect(() => {
    if (tab === 'roster') loadRoster();
    if (tab === 'assignments') loadAssignments();
    if (tab === 'modules') loadModules();
    if (tab === 'announcements') loadAnnouncements();
    if (tab === 'resources') loadResources();
    if (tab === 'progress') loadProgress();
  }, [tab]);

  const handleEnrollStudent = async () => {
    if (!enrollStudentId.trim()) return;
    try {
      await api.enrollStudentInCourse(courseId, enrollStudentId.trim());
      setEnrollStudentId('');
      loadRoster();
    } catch (err: any) {
      setError(err.message);
    }
  };

  const handleCreateAssignment = async () => {
    if (!aTitle.trim()) { setAError('Title is required.'); return; }
    setAError('');
    try {
      const body: any = {
        course_offering_id: courseId,
        title: aTitle.trim(),
        description: aDesc.trim(),
        max_marks: parseFloat(aMaxMarks) || 100,
      };
      if (aDueDate) body.due_date = new Date(aDueDate).toISOString();
      if (aTests.trim()) {
        try { body.hidden_test_cases = JSON.parse(aTests); } catch { body.hidden_test_cases = []; }
      }
      await api.createAssignment(body);
      setATitle(''); setADesc(''); setAMaxMarks('100'); setADueDate(''); setATests('');
      setShowAssignmentForm(false);
      loadAssignments();
    } catch (err: any) {
      setAError(err.message);
    }
  };

  const handleDeleteAssignment = async (id: string) => {
    if (!confirm('Delete this assignment?')) return;
    try {
      await api.deleteAssignment(id);
      loadAssignments();
    } catch (err: any) {
      setError(err.message);
    }
  };

  const handlePostAnnouncement = async () => {
    if (!annTitle.trim()) return;
    try {
      await api.postAnnouncement(courseId, annTitle.trim(), annBody);
      setAnnTitle(''); setAnnBody('');
      setShowAnnForm(false);
      loadAnnouncements();
    } catch (err: any) {
      setError(err.message);
    }
  };

  const handleDeleteAnnouncement = async (id: string) => {
    try {
      await api.deleteAnnouncement(id);
      loadAnnouncements();
    } catch { /* */ }
  };

  const handleAddResource = async () => {
    if (!rTitle.trim() || !rFileUrl.trim()) return;
    try {
      await api.addResource(courseId, { title: rTitle.trim(), file_type: rFileType, file_url: rFileUrl.trim() });
      setRTitle(''); setRFileType('document'); setRFileUrl('');
      setShowResourceForm(false);
      loadResources();
    } catch (err: any) {
      setError(err.message);
    }
  };

  const handleDeleteResource = async (id: string) => {
    try {
      await api.deleteResource(courseId, id);
      loadResources();
    } catch (err: any) {
      setError(err.message);
    }
  };

  const handleCreateModule = async () => {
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
      if (editingModuleId) {
        await api.updateModule(courseId, editingModuleId, body);
      } else {
        await api.createModule(courseId, body);
      }
      setMTitle(''); setMDesc(''); setMContentType('lesson'); setMSortOrder('0'); setMParentId('');
      setShowModuleForm(false); setEditingModuleId(null);
      loadModules();
    } catch (err: any) {
      setMError(err.message);
    }
  };

  const handleEditModule = (m: any) => {
    setMTitle(m.title);
    setMDesc(m.description || '');
    setMContentType(m.content_type || 'lesson');
    setMSortOrder(String(m.sort_order || 0));
    setMParentId(m.parent_id || '');
    setEditingModuleId(m.id);
    setShowModuleForm(true);
  };

  const handleDeleteModule = async (id: string) => {
    if (!confirm('Delete this module?')) return;
    try {
      await api.deleteModule(courseId, id);
      loadModules();
    } catch (err: any) {
      setError(err.message);
    }
  };

  const handleMoveModule = async (m: any, direction: -1 | 1) => {
    const newOrder = (m.sort_order || 0) + direction;
    if (newOrder < 0) return;
    try {
      await api.updateModule(courseId, m.id, { sort_order: newOrder });
      loadModules();
    } catch (err: any) {
      setError(err.message);
    }
  };

  const tabs: { key: Tab; label: string }[] = [
    { key: 'roster', label: 'Roster' },
    { key: 'assignments', label: 'Assignments' },
    { key: 'modules', label: 'Modules' },
    { key: 'announcements', label: 'Announcements' },
    { key: 'resources', label: 'Resources' },
    { key: 'progress', label: 'Progress' },
  ];

  return (
    <div className="min-h-screen bg-[#121212] text-white">
      <header className="flex items-center justify-between px-6 py-3 bg-[#1e1e1e] border-b border-gray-800">
        <div className="flex items-center gap-4">
          <button onClick={() => navigate('/')} className="text-gray-400 hover:text-white">&larr;</button>
          <h1 className="text-xl font-bold text-[#aa3bff]">Course Management</h1>
          <button onClick={() => navigate(`/teacher/courses/${courseId}/gradebook`)} className="text-xs text-blue-400 hover:underline">
            Gradebook
          </button>
        </div>
      </header>

      <div className="p-6 max-w-5xl mx-auto space-y-4">
        {error && <div className="bg-red-900/30 border border-red-700 text-red-300 px-4 py-2 rounded text-sm">{error}</div>}

        {/* Tabs */}
        <div className="flex gap-1 border-b border-gray-800">
          {tabs.map((t) => (
            <button
              key={t.key}
              onClick={() => setTab(t.key)}
              className={`px-4 py-2 text-sm font-medium transition-colors ${
                tab === t.key
                  ? 'text-[#aa3bff] border-b-2 border-[#aa3bff]'
                  : 'text-gray-400 hover:text-white'
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>

        {/* Roster Tab */}
        {tab === 'roster' && (
          <div className="space-y-4">
            <div className="flex items-center gap-2">
              <input
                value={enrollStudentId}
                onChange={e => setEnrollStudentId(e.target.value)}
                placeholder="Student ID to enroll"
                className="flex-1 bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none"
              />
              <button onClick={handleEnrollStudent} className="bg-[#aa3bff] hover:bg-[#912ee6] px-4 py-1.5 rounded text-sm font-semibold">
                Enroll Student
              </button>
            </div>

            {rosterLoading ? (
              <div className="text-gray-500 text-sm">Loading roster...</div>
            ) : roster.length === 0 ? (
              <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-8 text-center">
                <p className="text-gray-500">No students enrolled yet.</p>
              </div>
            ) : (
              <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg overflow-hidden">
                <table className="w-full text-sm">
                  <thead className="bg-[#252525] text-gray-400">
                    <tr>
                      <th className="px-4 py-2 text-left">Student</th>
                      <th className="px-4 py-2 text-left">Email</th>
                      <th className="px-4 py-2 text-right">Enrolled</th>
                    </tr>
                  </thead>
                  <tbody>
                    {roster.map((s) => (
                      <tr key={s.student_id} className="border-t border-gray-800">
                        <td className="px-4 py-2">{s.name}</td>
                        <td className="px-4 py-2 text-gray-400">{s.email}</td>
                        <td className="px-4 py-2 text-right text-xs text-gray-500">
                          {s.enrolled_at ? new Date(s.enrolled_at).toLocaleDateString() : '-'}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        )}

        {/* Assignments Tab */}
        {tab === 'assignments' && (
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-400">{assignments.length} assignments</span>
              <button onClick={() => setShowAssignmentForm(!showAssignmentForm)} className="text-sm text-[#aa3bff] hover:underline">
                {showAssignmentForm ? 'Cancel' : '+ New Assignment'}
              </button>
            </div>

            {showAssignmentForm && (
              <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4 space-y-3">
                <h3 className="text-sm font-semibold">Create Assignment</h3>
                {aError && <p className="text-red-400 text-xs">{aError}</p>}
                <input value={aTitle} onChange={e => setATitle(e.target.value)} placeholder="Title"
                  className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none" />
                <textarea value={aDesc} onChange={e => setADesc(e.target.value)} placeholder="Description"
                  className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none min-h-[60px]" />
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="block text-xs text-gray-500 mb-1">Max Marks</label>
                    <input value={aMaxMarks} onChange={e => setAMaxMarks(e.target.value)} type="number"
                      className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none" />
                  </div>
                  <div>
                    <label className="block text-xs text-gray-500 mb-1">Due Date</label>
                    <input value={aDueDate} onChange={e => setADueDate(e.target.value)} type="datetime-local"
                      className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none" />
                  </div>
                </div>
                <textarea value={aTests} onChange={e => setATests(e.target.value)}
                  placeholder='Hidden test cases (JSON array, e.g. [{"input":"1 2","expected":"3"}])'
                  className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none font-mono min-h-[60px]" />
                <button onClick={handleCreateAssignment} className="bg-[#aa3bff] hover:bg-[#912ee6] px-4 py-1.5 rounded text-sm font-semibold">
                  Create
                </button>
              </div>
            )}

            {assignments.length === 0 ? (
              <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-8 text-center">
                <p className="text-gray-500">No assignments yet.</p>
              </div>
            ) : (
              <div className="space-y-2">
                {assignments.map((a) => (
                  <div key={a.id} className="bg-[#1e1e1e] border border-gray-800 rounded-lg px-4 py-3 flex items-center justify-between">
                    <div>
                      <span className="font-medium">{a.title}</span>
                      {a.due_date && <span className="ml-2 text-xs text-gray-500">Due: {new Date(a.due_date).toLocaleDateString()}</span>}
                      <span className="ml-2 text-xs text-gray-600">{a.max_marks} pts</span>
                    </div>
                    <div className="flex items-center gap-3">
                      <button onClick={() => navigate('/workspace')} className="text-xs text-[#aa3bff] hover:underline">Solve</button>
                      <button onClick={() => handleDeleteAssignment(a.id)} className="text-xs text-red-400 hover:underline">Delete</button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Modules Tab */}
        {tab === 'modules' && (
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-400">{modules.length} modules</span>
              <button onClick={() => { setShowModuleForm(!showModuleForm); setEditingModuleId(null); setMTitle(''); setMDesc(''); setMContentType('lesson'); setMSortOrder('0'); setMParentId(''); }} className="text-sm text-[#aa3bff] hover:underline">
                {showModuleForm ? 'Cancel' : '+ New Module'}
              </button>
            </div>

            {showModuleForm && (
              <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4 space-y-3">
                <h3 className="text-sm font-semibold">{editingModuleId ? 'Edit Module' : 'Create Module'}</h3>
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
                    <input value={mParentId} onChange={e => setMParentId(e.target.value)} placeholder="Leave empty for root"
                      className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none" />
                  </div>
                </div>
                <button onClick={handleCreateModule} className="bg-[#aa3bff] hover:bg-[#912ee6] px-4 py-1.5 rounded text-sm font-semibold">
                  {editingModuleId ? 'Update' : 'Create'}
                </button>
              </div>
            )}

            {modules.length === 0 ? (
              <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-8 text-center">
                <p className="text-gray-500">No modules yet.</p>
              </div>
            ) : (
              <div className="space-y-2">
                {modules.sort((a, b) => (a.sort_order || 0) - (b.sort_order || 0)).map((m) => (
                  <div key={m.id} className={`bg-[#1e1e1e] border border-gray-800 rounded-lg px-4 py-3 flex items-center justify-between ${m.parent_id ? 'ml-6' : ''}`}>
                    <div>
                      <span className="font-medium">{m.title}</span>
                      <span className="ml-2 text-xs px-2 py-0.5 rounded bg-[#2d2d2d] text-gray-400">{m.content_type}</span>
                      <span className="ml-2 text-xs text-gray-600">#{m.sort_order}</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <button onClick={() => handleMoveModule(m, -1)} className="text-xs text-gray-500 hover:text-white" title="Move up">&#9650;</button>
                      <button onClick={() => handleMoveModule(m, 1)} className="text-xs text-gray-500 hover:text-white" title="Move down">&#9660;</button>
                      <button onClick={() => handleEditModule(m)} className="text-xs text-[#aa3bff] hover:underline">Edit</button>
                      <button onClick={() => handleDeleteModule(m.id)} className="text-xs text-red-400 hover:underline">Delete</button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Announcements Tab */}
        {tab === 'announcements' && (
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-400">{announcements.length} announcements</span>
              <button onClick={() => setShowAnnForm(!showAnnForm)} className="text-sm text-[#aa3bff] hover:underline">
                {showAnnForm ? 'Cancel' : '+ Post Announcement'}
              </button>
            </div>

            {showAnnForm && (
              <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4 space-y-3">
                <input value={annTitle} onChange={e => setAnnTitle(e.target.value)} placeholder="Title"
                  className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none" />
                <textarea value={annBody} onChange={e => setAnnBody(e.target.value)} placeholder="Announcement text..."
                  className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none min-h-[80px]" />
                <button onClick={handlePostAnnouncement} className="bg-[#aa3bff] hover:bg-[#912ee6] px-4 py-1.5 rounded text-sm font-semibold">
                  Post
                </button>
              </div>
            )}

            {announcements.length === 0 ? (
              <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-8 text-center">
                <p className="text-gray-500">No announcements yet.</p>
              </div>
            ) : (
              <div className="space-y-2">
                {announcements.map((a) => (
                  <div key={a.id} className="bg-[#1e1e1e] border border-gray-800 rounded-lg px-4 py-3">
                    <div className="flex items-center justify-between">
                      <span className="font-medium">{a.title}</span>
                      <div className="flex items-center gap-3">
                        <span className="text-xs text-gray-500">{a.created_at ? new Date(a.created_at).toLocaleDateString() : ''}</span>
                        <button onClick={() => handleDeleteAnnouncement(a.id)} className="text-xs text-red-400 hover:underline">Delete</button>
                      </div>
                    </div>
                    {a.body && <p className="text-sm text-gray-400 mt-1">{a.body}</p>}
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Resources Tab */}
        {tab === 'resources' && (
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-400">{resources.length} resources</span>
              <button onClick={() => setShowResourceForm(!showResourceForm)} className="text-sm text-[#aa3bff] hover:underline">
                {showResourceForm ? 'Cancel' : '+ Add Resource'}
              </button>
            </div>

            {showResourceForm && (
              <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4 space-y-3">
                <input value={rTitle} onChange={e => setRTitle(e.target.value)} placeholder="Title"
                  className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none" />
                <div className="grid grid-cols-2 gap-3">
                  <select value={rFileType} onChange={e => setRFileType(e.target.value)}
                    className="bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none">
                    <option value="document">Document</option>
                    <option value="video">Video</option>
                    <option value="link">Link</option>
                    <option value="code">Code</option>
                  </select>
                  <input value={rFileUrl} onChange={e => setRFileUrl(e.target.value)} placeholder="File URL"
                    className="bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none" />
                </div>
                <button onClick={handleAddResource} className="bg-[#aa3bff] hover:bg-[#912ee6] px-4 py-1.5 rounded text-sm font-semibold">
                  Add
                </button>
              </div>
            )}

            {resources.length === 0 ? (
              <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-8 text-center">
                <p className="text-gray-500">No resources yet.</p>
              </div>
            ) : (
              <div className="space-y-2">
                {resources.map((r) => (
                  <div key={r.id} className="bg-[#1e1e1e] border border-gray-800 rounded-lg px-4 py-3 flex items-center justify-between">
                    <div>
                      <span className="font-medium">{r.title}</span>
                      <span className="ml-2 text-xs text-gray-500">{r.file_type}</span>
                      {r.file_size_bytes && <span className="ml-2 text-xs text-gray-600">{Math.round(r.file_size_bytes / 1024)}KB</span>}
                      {r.created_at && <span className="ml-2 text-xs text-gray-600">{new Date(r.created_at).toLocaleDateString()}</span>}
                    </div>
                    <div className="flex items-center gap-3">
                      <a href={r.file_url} target="_blank" rel="noreferrer" className="text-xs text-blue-400 hover:underline">Open</a>
                      <button onClick={() => handleDeleteResource(r.id)} className="text-xs text-red-400 hover:underline">Delete</button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Progress Tab */}
        {tab === 'progress' && (
          <div className="space-y-4">
            {progressStudents.length === 0 ? (
              <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-8 text-center">
                <p className="text-gray-500">No student progress data.</p>
              </div>
            ) : (
              <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg overflow-hidden">
                <table className="w-full text-sm">
                  <thead className="bg-[#252525] text-gray-400">
                    <tr>
                      <th className="px-4 py-2 text-left">Student</th>
                      <th className="px-4 py-2 text-center">Submitted</th>
                      <th className="px-4 py-2 text-center">Marks</th>
                      <th className="px-4 py-2 text-center">Progress</th>
                    </tr>
                  </thead>
                  <tbody>
                    {progressStudents.map((s) => (
                      <tr key={s.student_id} className={`border-t border-gray-800 ${s.at_risk ? 'bg-red-900/10' : ''}`}>
                        <td className="px-4 py-2">
                          <span className={s.at_risk ? 'text-red-400' : ''}>{s.student_name}</span>
                          {s.at_risk && <span className="ml-2 text-xs text-red-400 font-semibold">AT RISK</span>}
                        </td>
                        <td className="px-4 py-2 text-center text-gray-400">{s.assignments_submitted}/{s.total_assignments}</td>
                        <td className="px-4 py-2 text-center text-gray-400">{s.marks_earned}</td>
                        <td className="px-4 py-2">
                          <div className="flex items-center gap-2">
                            <div className="flex-1 bg-[#2d2d2d] rounded-full h-1.5">
                              <div
                                className={`h-1.5 rounded-full ${s.completion_pct >= 60 ? 'bg-green-500' : 'bg-red-500'}`}
                                style={{ width: `${Math.min(s.completion_pct, 100)}%` }}
                              />
                            </div>
                            <span className={`text-xs font-semibold ${s.completion_pct >= 60 ? 'text-green-400' : 'text-red-400'}`}>
                              {s.completion_pct}%
                            </span>
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};
