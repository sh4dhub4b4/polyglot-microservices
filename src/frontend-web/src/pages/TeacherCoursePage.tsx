import React, { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { api } from '../services/api';

type GoogleClassroomTab = 'stream' | 'classwork' | 'people' | 'grades';

export const TeacherCoursePage: React.FC = () => {
  const { courseId } = useParams<{ courseId: string }>();
  const navigate = useNavigate();
  const [activeTab, setActiveTab] = useState<GoogleClassroomTab>('stream');
  const [error, setError] = useState('');

  // Course Details
  const [courseInfo, setCourseInfo] = useState<any>(null);

  // Roster / People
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

  // Progress / Grades
  const [progressStudents, setProgressStudents] = useState<any[]>([]);

  if (!courseId) return null;

  const loadCourseHeader = async () => {
    try {
      const courses = await api.getTeacherCourses();
      const match = courses.find((c: any) => c.id === courseId);
      if (match) setCourseInfo(match);
    } catch { /* */ }
  };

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
      const subs = await api.getStudentAssignments(courseId).catch(() => []);
      setAssignments(subs);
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
    loadCourseHeader();
    loadRoster();
    loadAssignments();
    loadModules();
    loadAnnouncements();
    loadResources();
    loadProgress();
  }, [courseId]);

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
    } catch { /* */ }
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

  return (
    <div className="min-h-screen bg-[#202124] text-[#e8eaed] font-sans flex flex-col">
      
      {/* ── Google Classroom Sticky Top Navigation Bar ── */}
      <header className="sticky top-0 z-40 bg-[#202124] border-b border-[#3c4043] px-6 py-2 flex items-center justify-between">
        <div className="flex items-center gap-4">
          <button
            onClick={() => navigate('/')}
            className="w-10 h-10 rounded-full hover:bg-[#303134] flex items-center justify-center text-[#9aa0a6] hover:text-[#e8eaed] transition-colors"
            title="Back to all classes"
          >
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
            </svg>
          </button>

          <div>
            <h1 className="text-base font-semibold text-[#e8eaed] leading-tight">
              {courseInfo ? `${courseInfo.course_code} · ${courseInfo.course_title}` : 'Course Management'}
            </h1>
            <p className="text-xs text-[#9aa0a6]">
              {courseInfo ? `${courseInfo.section_number} · ${courseInfo.semester_name}` : 'Google Classroom Course Space'}
            </p>
          </div>
        </div>

        {/* Center Google Classroom 4-Tabs */}
        <div className="flex items-center gap-1 border-b border-transparent">
          <button
            onClick={() => setActiveTab('stream')}
            className={`px-5 py-2 text-sm font-semibold transition-all border-b-2 ${
              activeTab === 'stream'
                ? 'text-[#8ab4f8] border-[#8ab4f8]'
                : 'text-[#9aa0a6] border-transparent hover:text-[#e8eaed]'
            }`}
          >
            Stream
          </button>
          <button
            onClick={() => setActiveTab('classwork')}
            className={`px-5 py-2 text-sm font-semibold transition-all border-b-2 ${
              activeTab === 'classwork'
                ? 'text-[#8ab4f8] border-[#8ab4f8]'
                : 'text-[#9aa0a6] border-transparent hover:text-[#e8eaed]'
            }`}
          >
            Classwork
          </button>
          <button
            onClick={() => setActiveTab('people')}
            className={`px-5 py-2 text-sm font-semibold transition-all border-b-2 ${
              activeTab === 'people'
                ? 'text-[#8ab4f8] border-[#8ab4f8]'
                : 'text-[#9aa0a6] border-transparent hover:text-[#e8eaed]'
            }`}
          >
            People
          </button>
          <button
            onClick={() => setActiveTab('grades')}
            className={`px-5 py-2 text-sm font-semibold transition-all border-b-2 ${
              activeTab === 'grades'
                ? 'text-[#8ab4f8] border-[#8ab4f8]'
                : 'text-[#9aa0a6] border-transparent hover:text-[#e8eaed]'
            }`}
          >
            Grades
          </button>
        </div>

        {/* Right Action Icons */}
        <div className="flex items-center gap-2">
          <button
            onClick={() => navigate(`/teacher/courses/${courseId}/gradebook`)}
            className="px-3 py-1.5 rounded-lg bg-[#303134] hover:bg-[#3c4043] text-xs font-semibold text-[#8ab4f8] transition-colors"
          >
            📊 Open Gradebook
          </button>
          <button
            onClick={() => navigate('/workspace')}
            className="px-3 py-1.5 rounded-lg bg-[#1967d2] hover:bg-[#1557b0] text-xs font-semibold text-white transition-colors"
          >
            💻 Launch IDE
          </button>
        </div>
      </header>

      {/* Main Tab Views */}
      <main className="flex-1 max-w-6xl w-full mx-auto p-6 md:p-8 space-y-6">
        {error && (
          <div className="bg-red-900/30 border border-red-700 text-red-300 px-4 py-3 rounded-xl text-xs">
            {error}
          </div>
        )}

        {/* ── 1. STREAM TAB ── */}
        {activeTab === 'stream' && (
          <div className="space-y-6">
            {/* Google Classroom Hero Banner */}
            <div className="bg-gradient-to-r from-[#1967d2] via-[#1557b0] to-[#0d47a1] rounded-2xl p-6 text-white relative shadow-xl min-h-[160px] flex flex-col justify-between overflow-hidden">
              <div className="space-y-1 z-10">
                <h1 className="text-2xl font-bold tracking-tight">
                  {courseInfo?.course_code || 'CSE 4101'}: {courseInfo?.course_title || 'Distributed Systems & Microservices'}
                </h1>
                <p className="text-sm text-blue-100 font-medium">
                  {courseInfo?.section_number || 'Section 01'} · {courseInfo?.semester_name || 'Fall 2026'}
                </p>
              </div>

              <div className="flex items-center justify-between pt-4 border-t border-white/20 z-10 text-xs">
                <div className="flex items-center gap-3">
                  <span className="bg-black/30 px-3 py-1 rounded-lg font-mono">
                    Class Code: <strong className="text-blue-200">ace-{courseId.slice(0, 6)}</strong>
                  </span>
                  <button
                    onClick={() => navigator.clipboard?.writeText(`ace-${courseId.slice(0, 6)}`)}
                    className="hover:underline text-blue-200"
                  >
                    Copy Code
                  </button>
                </div>

                <div className="flex items-center gap-2">
                  <button
                    onClick={() => navigate('/arena')}
                    className="bg-white/20 hover:bg-white/30 text-white px-3 py-1 rounded-lg font-semibold transition-colors"
                  >
                    🏆 Open CTF Lab Arena
                  </button>
                </div>
              </div>
            </div>

            {/* Stream Grid (Upcoming + Feed) */}
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
              
              {/* Left Column: Upcoming Work Box */}
              <div className="md:col-span-1 space-y-4">
                <div className="bg-[#28292c] border border-[#3c4043] rounded-2xl p-4 shadow">
                  <h3 className="text-xs font-bold text-[#e8eaed] uppercase tracking-wider mb-2">Upcoming</h3>
                  {assignments.length > 0 ? (
                    <div className="space-y-2">
                      {assignments.slice(0, 3).map((a: any) => (
                        <div key={a.id} className="text-xs text-[#9aa0a6] hover:text-[#8ab4f8] cursor-pointer">
                          <div className="font-semibold text-[#e8eaed] line-clamp-1">{a.title}</div>
                          <div className="text-[10px] text-gray-400">Due {a.due_date ? new Date(a.due_date).toLocaleDateString() : 'No date'}</div>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="text-xs text-[#9aa0a6]">Woohoo, no work due soon!</p>
                  )}
                  <button
                    onClick={() => setActiveTab('classwork')}
                    className="mt-3 text-xs font-semibold text-[#8ab4f8] hover:underline block"
                  >
                    View all classwork
                  </button>
                </div>
              </div>

              {/* Right Column: Announcement Composer & Stream Feed */}
              <div className="md:col-span-3 space-y-4">
                {/* Announcement Composer Box */}
                <div className="bg-[#28292c] border border-[#3c4043] rounded-2xl p-4 shadow">
                  {!showAnnForm ? (
                    <div
                      onClick={() => setShowAnnForm(true)}
                      className="flex items-center gap-3 cursor-pointer text-[#9aa0a6] hover:text-[#e8eaed]"
                    >
                      <div className="w-9 h-9 rounded-full bg-[#8ab4f8] text-[#202124] flex items-center justify-center font-bold text-xs">
                        T
                      </div>
                      <div className="text-xs text-[#9aa0a6] hover:bg-[#303134] w-full p-2.5 rounded-full border border-[#3c4043] transition-colors">
                        Announce something to your class...
                      </div>
                    </div>
                  ) : (
                    <div className="space-y-3">
                      <input
                        type="text"
                        value={annTitle}
                        onChange={e => setAnnTitle(e.target.value)}
                        placeholder="Announcement Title"
                        className="w-full bg-[#1f2023] border border-[#3c4043] rounded-lg px-3 py-2 text-xs text-white outline-none focus:border-[#8ab4f8]"
                      />
                      <textarea
                        value={annBody}
                        onChange={e => setAnnBody(e.target.value)}
                        placeholder="Share instructions, lab schedules, or assignment notes with your students..."
                        rows={3}
                        className="w-full bg-[#1f2023] border border-[#3c4043] rounded-lg px-3 py-2 text-xs text-white outline-none focus:border-[#8ab4f8] resize-none"
                      />
                      <div className="flex justify-end gap-2 pt-2 border-t border-[#3c4043]">
                        <button
                          onClick={() => setShowAnnForm(false)}
                          className="px-3 py-1.5 text-xs text-[#9aa0a6] hover:text-white"
                        >
                          Cancel
                        </button>
                        <button
                          onClick={handlePostAnnouncement}
                          className="px-4 py-1.5 bg-[#8ab4f8] hover:bg-[#aecbfa] text-[#202124] font-bold text-xs rounded-lg shadow"
                        >
                          Post
                        </button>
                      </div>
                    </div>
                  )}
                </div>

                {/* Announcement & Activity Cards */}
                {announcements.map((a: any) => (
                  <div key={a.id} className="bg-[#28292c] border border-[#3c4043] rounded-2xl p-4 shadow space-y-2">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-3">
                        <div className="w-8 h-8 rounded-full bg-[#137333] text-white flex items-center justify-center font-bold text-xs">
                          📢
                        </div>
                        <div>
                          <div className="font-semibold text-xs text-[#e8eaed]">{a.title}</div>
                          <div className="text-[10px] text-[#9aa0a6]">
                            {new Date(a.created_at).toLocaleString()}
                          </div>
                        </div>
                      </div>
                      <button
                        onClick={() => handleDeleteAnnouncement(a.id)}
                        className="text-xs text-red-400 hover:underline"
                      >
                        Delete
                      </button>
                    </div>
                    {a.body && <p className="text-xs text-[#cccccc] pl-11">{a.body}</p>}
                  </div>
                ))}

                {/* Published Assignments in Stream */}
                {assignments.map((asgn: any) => (
                  <div key={asgn.id} className="bg-[#28292c] border border-[#3c4043] rounded-2xl p-4 shadow flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="w-8 h-8 rounded-full bg-[#1967d2] text-white flex items-center justify-center font-bold text-xs">
                        📋
                      </div>
                      <div>
                        <div className="font-semibold text-xs text-[#e8eaed]">{asgn.title}</div>
                        <div className="text-[10px] text-[#9aa0a6]">
                          Posted Assignment · Max Marks: {asgn.max_marks}
                        </div>
                      </div>
                    </div>
                    <button
                      onClick={() => navigate('/workspace')}
                      className="text-xs text-[#8ab4f8] hover:underline"
                    >
                      Open in IDE &rarr;
                    </button>
                  </div>
                ))}
              </div>

            </div>
          </div>
        )}

        {/* ── 2. CLASSWORK TAB ── */}
        {activeTab === 'classwork' && (
          <div className="space-y-6">
            {/* Create Action Bar */}
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <button
                  onClick={() => setShowAssignmentForm(!showAssignmentForm)}
                  className="px-5 py-2.5 rounded-full bg-[#8ab4f8] hover:bg-[#aecbfa] text-[#202124] font-bold text-xs flex items-center gap-2 shadow"
                >
                  <span>+</span> Create Assignment
                </button>
                <button
                  onClick={() => setShowModuleForm(!showModuleForm)}
                  className="px-4 py-2.5 rounded-full bg-[#303134] hover:bg-[#3c4043] text-xs font-semibold text-[#e8eaed]"
                >
                  + Add Topic / Module
                </button>
                <button
                  onClick={() => setShowResourceForm(!showResourceForm)}
                  className="px-4 py-2.5 rounded-full bg-[#303134] hover:bg-[#3c4043] text-xs font-semibold text-[#e8eaed]"
                >
                  + Add Material
                </button>
              </div>
            </div>

            {/* Assignment Form Modal / Collapsible */}
            {showAssignmentForm && (
              <div className="bg-[#28292c] border border-[#3c4043] rounded-2xl p-5 shadow-xl space-y-4 animate-in fade-in duration-150">
                <h3 className="text-sm font-bold text-[#e8eaed]">New Academic Assignment & Auto-Grader</h3>
                {aError && <p className="text-xs text-red-400">{aError}</p>}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <input
                    type="text"
                    value={aTitle}
                    onChange={e => setATitle(e.target.value)}
                    placeholder="Assignment Title (e.g. Lab 04: Raft Consensus)"
                    className="w-full bg-[#1f2023] border border-[#3c4043] rounded-lg px-3 py-2 text-xs text-white outline-none"
                  />
                  <input
                    type="number"
                    value={aMaxMarks}
                    onChange={e => setAMaxMarks(e.target.value)}
                    placeholder="Max Marks (default 100)"
                    className="w-full bg-[#1f2023] border border-[#3c4043] rounded-lg px-3 py-2 text-xs text-white outline-none"
                  />
                </div>
                <textarea
                  value={aDesc}
                  onChange={e => setADesc(e.target.value)}
                  placeholder="Detailed assignment instructions and problem statement..."
                  rows={3}
                  className="w-full bg-[#1f2023] border border-[#3c4043] rounded-lg px-3 py-2 text-xs text-white outline-none resize-none"
                />
                <textarea
                  value={aTests}
                  onChange={e => setATests(e.target.value)}
                  placeholder='Hidden Test Cases JSON: [{"input": "5\n", "expected_output": "120\n", "weight": 50}]'
                  rows={2}
                  className="w-full bg-[#1f2023] border border-[#3c4043] rounded-lg px-3 py-2 font-mono text-xs text-[#8ab4f8] outline-none resize-none"
                />
                <div className="flex justify-end gap-3 pt-2 border-t border-[#3c4043]">
                  <button onClick={() => setShowAssignmentForm(false)} className="text-xs text-[#9aa0a6] hover:text-white">
                    Cancel
                  </button>
                  <button onClick={handleCreateAssignment} className="px-5 py-2 bg-[#8ab4f8] text-[#202124] font-bold text-xs rounded-lg shadow">
                    Assign
                  </button>
                </div>
              </div>
            )}

            {/* Module Form Modal */}
            {showModuleForm && (
              <div className="bg-[#28292c] border border-[#3c4043] rounded-2xl p-5 shadow-xl space-y-4 animate-in fade-in duration-150">
                <h3 className="text-sm font-bold text-[#e8eaed]">{editingModuleId ? 'Edit Topic / Module' : 'New Course Topic / Module'}</h3>
                {mError && <p className="text-xs text-red-400">{mError}</p>}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <input
                    type="text"
                    value={mTitle}
                    onChange={e => setMTitle(e.target.value)}
                    placeholder="Module Title (e.g. Week 4: Concurrency & Threads)"
                    className="w-full bg-[#1f2023] border border-[#3c4043] rounded-lg px-3 py-2 text-xs text-white outline-none"
                  />
                  <select
                    value={mContentType}
                    onChange={e => setMContentType(e.target.value)}
                    className="w-full bg-[#1f2023] border border-[#3c4043] rounded-lg px-3 py-2 text-xs text-white outline-none"
                  >
                    <option value="lesson">Lesson / Lecture</option>
                    <option value="lab">Lab Workshop</option>
                    <option value="exam">Exam Section</option>
                  </select>
                </div>
                <textarea
                  value={mDesc}
                  onChange={e => setMDesc(e.target.value)}
                  placeholder="Module objectives and reading notes..."
                  rows={2}
                  className="w-full bg-[#1f2023] border border-[#3c4043] rounded-lg px-3 py-2 text-xs text-white outline-none resize-none"
                />
                <div className="flex justify-end gap-3 pt-2 border-t border-[#3c4043]">
                  <button onClick={() => { setShowModuleForm(false); setEditingModuleId(null); }} className="text-xs text-[#9aa0a6] hover:text-white">
                    Cancel
                  </button>
                  <button onClick={handleCreateModule} className="px-5 py-2 bg-[#8ab4f8] text-[#202124] font-bold text-xs rounded-lg shadow">
                    {editingModuleId ? 'Save Changes' : 'Create Topic'}
                  </button>
                </div>
              </div>
            )}

            {/* Resource / Material Form Modal */}
            {showResourceForm && (
              <div className="bg-[#28292c] border border-[#3c4043] rounded-2xl p-5 shadow-xl space-y-4 animate-in fade-in duration-150">
                <h3 className="text-sm font-bold text-[#e8eaed]">Add Course Material / Slide Deck</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <input
                    type="text"
                    value={rTitle}
                    onChange={e => setRTitle(e.target.value)}
                    placeholder="Material Title (e.g. Lecture 04 Slides PDF)"
                    className="w-full bg-[#1f2023] border border-[#3c4043] rounded-lg px-3 py-2 text-xs text-white outline-none"
                  />
                  <select
                    value={rFileType}
                    onChange={e => setRFileType(e.target.value)}
                    className="w-full bg-[#1f2023] border border-[#3c4043] rounded-lg px-3 py-2 text-xs text-white outline-none"
                  >
                    <option value="document">PDF / Document</option>
                    <option value="slides">Presentation Slides</option>
                    <option value="link">External Web Link</option>
                    <option value="video">Recorded Lecture Video</option>
                  </select>
                </div>
                <input
                  type="text"
                  value={rFileUrl}
                  onChange={e => setRFileUrl(e.target.value)}
                  placeholder="File URL or Google Drive Link (https://...)"
                  className="w-full bg-[#1f2023] border border-[#3c4043] rounded-lg px-3 py-2 text-xs text-white outline-none"
                />
                <div className="flex justify-end gap-3 pt-2 border-t border-[#3c4043]">
                  <button onClick={() => setShowResourceForm(false)} className="text-xs text-[#9aa0a6] hover:text-white">
                    Cancel
                  </button>
                  <button onClick={handleAddResource} className="px-5 py-2 bg-[#8ab4f8] text-[#202124] font-bold text-xs rounded-lg shadow">
                    Add Material
                  </button>
                </div>
              </div>
            )}

            {/* Modules and Nested Assignments */}
            <div className="space-y-4">
              {/* Course Materials / Resources */}
              {resources.length > 0 && (
                <div className="bg-[#28292c] border border-[#3c4043] rounded-2xl p-5 shadow space-y-3">
                  <h3 className="text-xs font-bold text-[#9aa0a6] uppercase tracking-wider">Course Reference Materials</h3>
                  <div className="space-y-2">
                    {resources.map((r: any) => (
                      <div key={r.id} className="flex items-center justify-between text-xs p-2 rounded-lg hover:bg-[#303134]">
                        <div className="flex items-center gap-2">
                          <span>📎</span>
                          <span className="font-semibold text-[#e8eaed]">{r.title}</span>
                          <span className="text-[10px] text-gray-500 uppercase font-mono">({r.file_type})</span>
                        </div>
                        <div className="flex items-center gap-3">
                          <a href={r.file_url} target="_blank" rel="noreferrer" className="text-blue-400 hover:underline">Open Link</a>
                          <button onClick={() => handleDeleteResource(r.id)} className="text-red-400 hover:underline">Delete</button>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
              {modules.map((m: any) => (
                <div key={m.id} className="bg-[#28292c] border border-[#3c4043] rounded-2xl p-5 shadow space-y-3">
                  <div className="flex items-center justify-between border-b border-[#3c4043] pb-3">
                    <div>
                      <h4 className="font-bold text-sm text-[#e8eaed]">{m.title}</h4>
                      {m.description && <p className="text-xs text-[#9aa0a6] mt-0.5">{m.description}</p>}
                    </div>
                    <div className="flex items-center gap-2 text-xs">
                      <button onClick={() => handleMoveModule(m, -1)} className="hover:text-white">▲</button>
                      <button onClick={() => handleMoveModule(m, 1)} className="hover:text-white">▼</button>
                      <button onClick={() => handleEditModule(m)} className="text-blue-400 hover:underline">Edit</button>
                      <button onClick={() => handleDeleteModule(m.id)} className="text-red-400 hover:underline">Delete</button>
                    </div>
                  </div>
                </div>
              ))}

              {/* Assignment Items List */}
              <div className="space-y-3">
                <h3 className="text-xs font-bold text-[#9aa0a6] uppercase tracking-wider">All Active Course Assignments</h3>
                {assignments.map((asgn: any) => (
                  <div key={asgn.id} className="bg-[#28292c] border border-[#3c4043] rounded-2xl p-4 shadow flex items-center justify-between hover:bg-[#303134] transition-colors">
                    <div className="flex items-center gap-3">
                      <div className="w-9 h-9 rounded-full bg-[#1967d2] text-white flex items-center justify-center font-bold text-xs">
                        📄
                      </div>
                      <div>
                        <h4 className="font-semibold text-xs text-[#e8eaed]">{asgn.title}</h4>
                        <div className="text-[10px] text-[#9aa0a6] flex items-center gap-3 mt-0.5">
                          <span>Max Marks: {asgn.max_marks}</span>
                          <span>Due: {asgn.due_date ? new Date(asgn.due_date).toLocaleDateString() : 'No deadline'}</span>
                        </div>
                      </div>
                    </div>
                    <div className="flex items-center gap-3">
                      <button
                        onClick={() => navigate('/workspace')}
                        className="px-3 py-1 rounded bg-[#1967d2] hover:bg-[#1557b0] text-xs font-semibold text-white"
                      >
                        Launch IDE
                      </button>
                      <button
                        onClick={() => handleDeleteAssignment(asgn.id)}
                        className="text-xs text-red-400 hover:underline"
                      >
                        Delete
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* ── 3. PEOPLE TAB ── */}
        {activeTab === 'people' && (
          <div className="space-y-8 max-w-4xl mx-auto">
            {/* Teachers Section */}
            <div className="space-y-3">
              <div className="flex items-center justify-between border-b border-[#3c4043] pb-2">
                <h2 className="text-lg font-bold text-[#8ab4f8]">Teachers</h2>
              </div>
              <div className="flex items-center gap-3 py-2">
                <div className="w-10 h-10 rounded-full bg-[#8ab4f8] text-[#202124] flex items-center justify-center font-bold text-sm">
                  {courseInfo?.faculty_id?.charAt(0).toUpperCase() || 'P'}
                </div>
                <div>
                  <div className="font-semibold text-xs text-[#e8eaed]">Faculty In-Charge</div>
                  <div className="text-[11px] text-[#9aa0a6] font-mono">{courseInfo?.faculty_id || 'Prof. Faculty Lead'}</div>
                </div>
              </div>
            </div>

            {/* Students Section */}
            <div className="space-y-4">
              <div className="flex items-center justify-between border-b border-[#3c4043] pb-2">
                <h2 className="text-lg font-bold text-[#8ab4f8]">Classmates</h2>
                <span className="text-xs text-[#9aa0a6] font-mono">{roster.length} students enrolled</span>
              </div>

              {/* Add Student Bar */}
              <div className="flex items-center gap-3 bg-[#28292c] border border-[#3c4043] rounded-2xl p-3">
                <input
                  type="text"
                  value={enrollStudentId}
                  onChange={e => setEnrollStudentId(e.target.value)}
                  placeholder="Enroll student by User UUID or ID..."
                  className="flex-1 bg-[#1f2023] border border-[#3c4043] rounded-lg px-3 py-2 text-xs text-white outline-none"
                />
                <button
                  onClick={handleEnrollStudent}
                  className="px-4 py-2 bg-[#8ab4f8] hover:bg-[#aecbfa] text-[#202124] font-bold text-xs rounded-lg shadow"
                >
                  + Enroll Student
                </button>
              </div>

              {/* Roster List */}
              {rosterLoading ? (
                <div className="text-xs text-gray-400 py-4">Loading roster...</div>
              ) : roster.length === 0 ? (
                <p className="text-xs text-gray-500 py-4">No students enrolled yet. Share the class code with your students.</p>
              ) : (
                <div className="divide-y divide-[#3c4043]">
                  {roster.map((s: any) => (
                    <div key={s.id || s.user_id} className="py-3 flex items-center justify-between">
                      <div className="flex items-center gap-3">
                        <div className="w-8 h-8 rounded-full bg-[#3c4043] text-[#e8eaed] flex items-center justify-center font-bold text-xs">
                          {s.displayName?.charAt(0) || s.email?.charAt(0) || 'S'}
                        </div>
                        <div>
                          <div className="text-xs font-semibold text-[#e8eaed]">{s.displayName || s.email || s.user_id}</div>
                          <div className="text-[10px] text-[#9aa0a6] font-mono">{s.user_id}</div>
                        </div>
                      </div>
                      <span className="text-[10px] px-2 py-0.5 rounded-full bg-emerald-900/30 text-emerald-300 border border-emerald-800">
                        Active
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}

        {/* ── 4. GRADES TAB ── */}
        {activeTab === 'grades' && (
          <div className="space-y-6">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold text-[#8ab4f8]">Student Grades & Auto-Grader Metrics</h2>
              <button
                onClick={() => navigate(`/teacher/courses/${courseId}/gradebook`)}
                className="px-4 py-2 bg-[#1967d2] hover:bg-[#1557b0] text-white font-bold text-xs rounded-lg shadow"
              >
                Open Full Gradebook Matrix &rarr;
              </button>
            </div>

            {progressStudents.length === 0 ? (
              <div className="bg-[#28292c] border border-[#3c4043] rounded-2xl p-8 text-center text-xs text-[#9aa0a6]">
                No submissions recorded yet for this course offering.
              </div>
            ) : (
              <div className="bg-[#28292c] border border-[#3c4043] rounded-2xl overflow-hidden shadow">
                <table className="w-full text-xs text-left">
                  <thead className="bg-[#303134] text-[#9aa0a6] uppercase tracking-wider text-[10px]">
                    <tr>
                      <th className="p-3">Student</th>
                      <th className="p-3">Submissions</th>
                      <th className="p-3">Average Score</th>
                      <th className="p-3">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#3c4043]">
                    {progressStudents.map((ps: any) => (
                      <tr key={ps.student_id} className="hover:bg-[#303134]/50">
                        <td className="p-3 font-mono text-[#e8eaed]">{ps.student_id}</td>
                        <td className="p-3">{ps.completed_assignments || 0}</td>
                        <td className="p-3 font-bold text-[#8ab4f8]">{ps.average_score?.toFixed(1) || '0.0'}%</td>
                        <td className="p-3">
                          <button
                            onClick={() => navigate(`/teacher/courses/${courseId}/gradebook`)}
                            className="text-xs text-[#8ab4f8] hover:underline"
                          >
                            Review &rarr;
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        )}

      </main>

    </div>
  );
};
