import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import { useCourseStore, type Assignment } from '../store/courseStore';
import { useCatalogStore } from '../store/catalogStore';
import { api } from '../services/api';

export const Dashboard: React.FC = () => {
  const navigate = useNavigate();
  const { user, logout } = useAuthStore();
  const {
    courses,
    assignments,
    submissions,
    credits,
    loading,
    error,
    loadCourses,
    loadAssignments,
    loadSubmissions,
    loadCredits,
  } = useCourseStore();

  const [expandedCourse, setExpandedCourse] = useState<string | null>(null);
  const [showCreateCourse, setShowCreateCourse] = useState(false);
  const [newSection, setNewSection] = useState('');
  const [newCapacity, setNewCapacity] = useState('40');
  const [newCatalogId, setNewCatalogId] = useState('');
  const [newSemesterId, setNewSemesterId] = useState('');
  const [createError, setCreateError] = useState('');

  const catalogStore = useCatalogStore();
  const [announcements, setAnnouncements] = useState<Record<string, any[]>>({});
  const [showAnnForm, setShowAnnForm] = useState<string | null>(null);
  const [annTitle, setAnnTitle] = useState('');
  const [annBody, setAnnBody] = useState('');

  const [searchQuery, setSearchQuery] = useState('');
  const [selectedSemesterFilter, setSelectedSemesterFilter] = useState<string>('all');

  const isFaculty = user?.role === 'faculty';
  const isStudent = user?.role === 'student';
  const isAdmin = user?.role === 'admin';

  const loadAnnouncements = async (courseId: string) => {
    try {
      const data = isFaculty
        ? await api.getTeacherAnnouncements(courseId)
        : await api.getStudentAnnouncements(courseId);
      setAnnouncements((prev) => ({ ...prev, [courseId]: data }));
    } catch {
      /* ignore */
    }
  };

  useEffect(() => {
    loadCourses();
    loadSubmissions();
    loadCredits();
    catalogStore.loadCatalog();
    catalogStore.loadSemesters();
  }, []);

  const handleToggleCourse = async (courseId: string) => {
    if (expandedCourse === courseId) {
      setExpandedCourse(null);
    } else {
      setExpandedCourse(courseId);
      if (!assignments[courseId]) {
        await loadAssignments(courseId);
      }
      loadAnnouncements(courseId);
    }
  };

  const handleCreateCourseFull = async () => {
    if (!newSection.trim() || !newCatalogId || !newSemesterId) {
      setCreateError('Section, Course selection, and Semester are all required.');
      return;
    }
    setCreateError('');
    try {
      await api.createCourseBody({
        section_number: newSection.trim(),
        max_capacity: parseInt(newCapacity, 10) || 40,
        course_catalog_id: newCatalogId,
        semester_id: newSemesterId,
      });
      setNewSection('');
      setNewCatalogId('');
      setNewSemesterId('');
      setShowCreateCourse(false);
      await loadCourses();
    } catch (err: any) {
      setCreateError(err.message);
    }
  };

  // Filtered courses
  const filteredCourses = courses.filter((c) => {
    const matchesSearch =
      (c.course_code?.toLowerCase().includes(searchQuery.toLowerCase()) ?? false) ||
      (c.course_title?.toLowerCase().includes(searchQuery.toLowerCase()) ?? false) ||
      (c.section_number?.toLowerCase().includes(searchQuery.toLowerCase()) ?? false);

    const matchesSemester =
      selectedSemesterFilter === 'all' || c.semester_name === selectedSemesterFilter;

    return matchesSearch && matchesSemester;
  });

  const gradedCount = submissions.filter(
    (s) => s.status === 'graded' && s.marks_awarded != null
  ).length;

  return (
    <div className="min-h-screen bg-[#121212] text-white flex flex-col selection:bg-[#aa3bff] selection:text-white">
      {/* ── Top Global Executive Navigation Bar ── */}
      <header className="sticky top-0 z-50 bg-[#181818]/90 backdrop-blur-md border-b border-gray-800/80 px-6 py-3.5 flex items-center justify-between shadow-2xl">
        <div className="flex items-center gap-6">
          <div
            onClick={() => navigate('/')}
            className="flex items-center gap-3 cursor-pointer group"
          >
            <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-[#aa3bff] to-indigo-600 flex items-center justify-center font-black text-white text-lg shadow-lg shadow-[#aa3bff]/20 group-hover:scale-105 transition-transform">
              A2
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-base font-bold text-white tracking-tight">Ace 2.0 Academic Cloud</h1>
                <span className="text-[10px] uppercase font-mono px-2 py-0.5 rounded bg-[#aa3bff]/20 text-[#aa3bff] border border-[#aa3bff]/30 font-bold">
                  {user?.role || 'Guest'}
                </span>
              </div>
              <p className="text-xs text-gray-400">
                {user?.displayName || 'User'} · Tenant:{' '}
                <span className="font-mono text-gray-300">
                  {user?.tenantId ? user.tenantId.slice(0, 8) : 'University'}...
                </span>
              </p>
            </div>
          </div>

          {/* Ecosystem Tab Pills */}
          <nav className="hidden lg:flex items-center bg-[#121212] p-1 rounded-xl border border-gray-800 shadow-inner">
            <button
              onClick={() => navigate('/')}
              className="px-3.5 py-1.5 rounded-lg text-xs font-semibold bg-[#aa3bff] text-white shadow-sm flex items-center gap-1.5"
            >
              🎓 Classroom Hub
            </button>
            <button
              onClick={() => navigate('/workspace')}
              className="px-3.5 py-1.5 rounded-lg text-xs font-semibold text-gray-400 hover:text-white transition-colors flex items-center gap-1.5"
            >
              💻 Dev Workspace
            </button>
            <button
              onClick={() => navigate('/arena')}
              className="px-3.5 py-1.5 rounded-lg text-xs font-semibold text-gray-400 hover:text-white transition-colors flex items-center gap-1.5"
            >
              🏆 Arena & CTF
            </button>
            <button
              onClick={() => navigate('/exams')}
              className="px-3.5 py-1.5 rounded-lg text-xs font-semibold text-gray-400 hover:text-white transition-colors flex items-center gap-1.5"
            >
              ⏱ Exams Center
            </button>
          </nav>
        </div>

        {/* Right Executive Toolbar */}
        <div className="flex items-center gap-3">
          {credits && (
            <div className="bg-[#1e1e1e] border border-gray-800 px-3 py-1.5 rounded-lg text-xs flex items-center gap-2">
              <span className="text-gray-400">Compute Credits:</span>
              <span className="text-[#aa3bff] font-bold font-mono text-sm">
                {credits.remaining.toFixed(1)}
              </span>
              <span className="text-[10px] text-gray-500 font-mono">({credits.tier})</span>
            </div>
          )}

          <button
            onClick={() => navigate('/catalog')}
            className="hidden sm:block border border-gray-700 hover:border-gray-500 text-gray-300 hover:text-white px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors"
          >
            Catalog
          </button>

          {isStudent && (
            <button
              onClick={() => navigate('/student/progress')}
              className="hidden sm:block border border-gray-700 hover:border-gray-500 text-gray-300 hover:text-white px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors"
            >
              Progress
            </button>
          )}

          {isFaculty && (
            <button
              onClick={() => navigate('/teacher/progress')}
              className="hidden sm:block border border-gray-700 hover:border-gray-500 text-gray-300 hover:text-white px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors"
            >
              Faculty Analytics
            </button>
          )}

          {isAdmin && (
            <button
              onClick={() => navigate('/admin')}
              className="border border-purple-900/60 bg-purple-950/40 text-purple-300 hover:bg-purple-900/60 px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors"
            >
              Admin
            </button>
          )}

          <button
            onClick={() => navigate('/workspace')}
            className="bg-gradient-to-r from-[#aa3bff] to-indigo-600 hover:brightness-110 text-white font-bold px-4 py-1.5 rounded-lg text-xs shadow-lg shadow-[#aa3bff]/20 transition-all flex items-center gap-1.5"
          >
            ▶ Launch IDE
          </button>

          <button
            onClick={() => {
              logout();
              navigate('/login');
            }}
            className="text-gray-500 hover:text-red-400 text-xs px-2 py-1 rounded transition-colors"
            title="Sign out"
          >
            Logout
          </button>
        </div>
      </header>

      {/* ── Main Executive Workspace Canvas ── */}
      <div className="flex-1 p-6 max-w-7xl w-full mx-auto space-y-6">
        {/* Error notification banner */}
        {error && (
          <div className="bg-red-950/40 border border-red-800 text-red-300 px-4 py-3 rounded-xl text-sm flex items-center justify-between shadow-lg">
            <span>{error}</span>
          </div>
        )}

        {/* ── KPI & Telemetry Highlights ── */}
        <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="bg-[#1e1e1e] border border-gray-800/90 rounded-2xl p-5 relative overflow-hidden shadow-xl group hover:border-[#aa3bff]/50 transition-colors">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold uppercase tracking-wider text-gray-400">
                Active Courses
              </span>
              <span className="p-2 rounded-lg bg-[#aa3bff]/10 text-[#aa3bff] text-sm">📚</span>
            </div>
            <div className="text-3xl font-extrabold text-white mt-2 font-mono tracking-tight">
              {courses.length}
            </div>
            <div className="text-xs text-gray-500 mt-1 flex items-center gap-1">
              <span className="text-emerald-400 font-medium">● Operational</span>
              <span>· {catalogStore.semesters.length} Semesters Active</span>
            </div>
          </div>

          <div className="bg-[#1e1e1e] border border-gray-800/90 rounded-2xl p-5 relative overflow-hidden shadow-xl group hover:border-emerald-500/50 transition-colors">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold uppercase tracking-wider text-gray-400">
                Code Submissions
              </span>
              <span className="p-2 rounded-lg bg-emerald-950/50 text-emerald-400 text-sm">⚡</span>
            </div>
            <div className="text-3xl font-extrabold text-emerald-400 mt-2 font-mono tracking-tight">
              {submissions.length}
            </div>
            <div className="text-xs text-gray-500 mt-1 flex items-center gap-1">
              <span className="text-emerald-400 font-medium">{gradedCount} Graded</span>
              <span>· Auto-Grader Realtime</span>
            </div>
          </div>

          <div className="bg-[#1e1e1e] border border-gray-800/90 rounded-2xl p-5 relative overflow-hidden shadow-xl group hover:border-indigo-500/50 transition-colors">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold uppercase tracking-wider text-gray-400">
                Arena & CTF Rank
              </span>
              <span className="p-2 rounded-lg bg-indigo-950/50 text-indigo-400 text-sm">🏆</span>
            </div>
            <div className="text-3xl font-extrabold text-indigo-400 mt-2 font-mono tracking-tight">
              #1 <span className="text-xs text-gray-400 font-sans font-normal">(1,450 PTS)</span>
            </div>
            <div className="text-xs text-gray-500 mt-1 flex items-center justify-between">
              <span>ByteKnights (DU)</span>
              <span
                onClick={() => navigate('/arena')}
                className="text-[#aa3bff] hover:underline cursor-pointer"
              >
                Open Arena →
              </span>
            </div>
          </div>

          <div className="bg-[#1e1e1e] border border-gray-800/90 rounded-2xl p-5 relative overflow-hidden shadow-xl group hover:border-blue-500/50 transition-colors">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold uppercase tracking-wider text-gray-400">
                Isolation Sandbox
              </span>
              <span className="p-2 rounded-lg bg-blue-950/50 text-blue-400 text-sm">🛡️</span>
            </div>
            <div className="text-3xl font-extrabold text-blue-400 mt-2 font-mono tracking-tight">
              0.0ms
            </div>
            <div className="text-xs text-gray-500 mt-1 flex items-center gap-1">
              <span className="text-emerald-400">✓ Warm Pool Ready</span>
              <span>· 12 K8s Pods</span>
            </div>
          </div>
        </section>

        {/* ── Course Offerings & Interactive Classroom Center ── */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* Main Courses Column */}
          <div className="lg:col-span-8 space-y-4">
            {/* Control Bar: Search, Semester Filter & Create Action */}
            <div className="bg-[#1e1e1e] border border-gray-800 rounded-2xl p-4 flex flex-wrap items-center justify-between gap-3 shadow-lg">
              <div className="flex flex-1 items-center gap-2 min-w-[240px]">
                <input
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Search courses by code, title, or section..."
                  className="w-full bg-[#141414] border border-gray-700/80 rounded-xl px-3.5 py-2 text-xs text-white placeholder-gray-500 outline-none focus:border-[#aa3bff] transition-colors"
                />
              </div>

              <div className="flex items-center gap-2">
                <select
                  value={selectedSemesterFilter}
                  onChange={(e) => setSelectedSemesterFilter(e.target.value)}
                  className="bg-[#141414] border border-gray-700/80 rounded-xl px-3 py-2 text-xs text-gray-300 outline-none focus:border-[#aa3bff]"
                >
                  <option value="all">All Semesters</option>
                  {catalogStore.semesters.map((s) => (
                    <option key={s.id} value={s.name}>
                      {s.name}
                    </option>
                  ))}
                </select>

                {isFaculty && (
                  <button
                    onClick={() => setShowCreateCourse(!showCreateCourse)}
                    className="bg-[#aa3bff] hover:bg-[#912ee6] text-white font-semibold px-4 py-2 rounded-xl text-xs transition-all shadow-md shadow-[#aa3bff]/20 flex items-center gap-1.5"
                  >
                    {showCreateCourse ? 'Cancel' : '+ New Offering'}
                  </button>
                )}
              </div>
            </div>

            {/* Create Offering Form */}
            {showCreateCourse && (
              <div className="bg-[#1c1c1c] border border-[#aa3bff]/60 rounded-2xl p-5 space-y-4 shadow-2xl animate-in fade-in duration-200">
                <div className="flex items-center justify-between border-b border-gray-800 pb-2">
                  <h3 className="text-sm font-bold text-white flex items-center gap-2">
                    <span className="w-2.5 h-2.5 rounded-full bg-[#aa3bff]"></span>
                    Create Course Offering Section
                  </h3>
                  <span className="text-xs text-gray-500">Auto-provisions roster & grader</span>
                </div>

                {createError && (
                  <p className="text-red-400 text-xs bg-red-950/40 p-2.5 rounded-lg border border-red-800">
                    {createError}
                  </p>
                )}

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <div>
                    <label className="block text-xs text-gray-400 mb-1 font-semibold">Course Catalog Entry</label>
                    <select
                      value={newCatalogId}
                      onChange={(e) => setNewCatalogId(e.target.value)}
                      className="w-full bg-[#121212] border border-gray-700 rounded-xl px-3 py-2 text-xs text-white outline-none focus:border-[#aa3bff]"
                    >
                      <option value="">— Select Catalog Course —</option>
                      {catalogStore.catalog.map((c) => (
                        <option key={c.id} value={c.id}>
                          {c.code} — {c.title} ({c.credits} Credits)
                        </option>
                      ))}
                    </select>
                  </div>

                  <div>
                    <label className="block text-xs text-gray-400 mb-1 font-semibold">Academic Semester</label>
                    <select
                      value={newSemesterId}
                      onChange={(e) => setNewSemesterId(e.target.value)}
                      className="w-full bg-[#121212] border border-gray-700 rounded-xl px-3 py-2 text-xs text-white outline-none focus:border-[#aa3bff]"
                    >
                      <option value="">— Select Academic Semester —</option>
                      {catalogStore.semesters.map((s) => (
                        <option key={s.id} value={s.id}>
                          {s.name}
                        </option>
                      ))}
                    </select>
                  </div>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                  <div className="sm:col-span-2">
                    <label className="block text-xs text-gray-400 mb-1 font-semibold">Section Identifier</label>
                    <input
                      value={newSection}
                      onChange={(e) => setNewSection(e.target.value)}
                      placeholder="e.g. CS101-Section A"
                      className="w-full bg-[#121212] border border-gray-700 rounded-xl px-3 py-2 text-xs text-white outline-none focus:border-[#aa3bff]"
                    />
                  </div>
                  <div>
                    <label className="block text-xs text-gray-400 mb-1 font-semibold">Seat Capacity</label>
                    <input
                      value={newCapacity}
                      onChange={(e) => setNewCapacity(e.target.value)}
                      placeholder="40"
                      type="number"
                      className="w-full bg-[#121212] border border-gray-700 rounded-xl px-3 py-2 text-xs text-white outline-none focus:border-[#aa3bff]"
                    />
                  </div>
                </div>

                <div className="flex justify-end pt-2">
                  <button
                    onClick={handleCreateCourseFull}
                    className="bg-[#aa3bff] hover:bg-[#912ee6] text-white px-5 py-2 rounded-xl text-xs font-bold transition-colors shadow-lg"
                  >
                    Confirm & Publish Section
                  </button>
                </div>
              </div>
            )}

            {/* Courses List */}
            {loading && (
              <div className="bg-[#1e1e1e] border border-gray-800 rounded-2xl p-12 text-center text-gray-400 text-xs">
                <div className="inline-block w-6 h-6 border-2 border-[#aa3bff] border-t-transparent rounded-full animate-spin mb-3"></div>
                <p>Loading course offerings and gradebook data...</p>
              </div>
            )}

            {!loading && filteredCourses.length === 0 && (
              <div className="bg-[#1e1e1e] border border-gray-800 rounded-2xl p-12 text-center space-y-3">
                <div className="text-4xl">📚</div>
                <h3 className="text-base font-bold text-gray-200">No course offerings found</h3>
                <p className="text-xs text-gray-500 max-w-sm mx-auto">
                  {isFaculty
                    ? 'You have not created any course offerings for this semester yet. Click "+ New Offering" to begin.'
                    : 'You are not enrolled in any matching courses. Browse the catalog to join courses.'}
                </p>
                {isStudent && (
                  <button
                    onClick={() => navigate('/student/courses')}
                    className="bg-[#aa3bff] hover:bg-[#912ee6] px-4 py-2 rounded-xl text-xs font-semibold"
                  >
                    Browse Available Courses
                  </button>
                )}
              </div>
            )}

            <div className="space-y-3">
              {filteredCourses.map((course) => {
                const isExpanded = expandedCourse === course.id;
                return (
                  <div
                    key={course.id}
                    className={`bg-[#1e1e1e] border rounded-2xl overflow-hidden transition-all duration-200 ${
                      isExpanded
                        ? 'border-[#aa3bff] shadow-xl shadow-[#aa3bff]/5'
                        : 'border-gray-800 hover:border-gray-700'
                    }`}
                  >
                    <button
                      onClick={() => handleToggleCourse(course.id)}
                      className="w-full flex items-center justify-between px-5 py-4 hover:bg-[#222222] transition-colors text-left"
                    >
                      <div className="flex items-center gap-4">
                        <div className="w-10 h-10 rounded-xl bg-[#252525] border border-gray-700 flex items-center justify-center text-[#aa3bff] font-mono font-bold text-sm">
                          {course.course_code ? course.course_code.slice(0, 3) : 'CSE'}
                        </div>
                        <div>
                          <div className="flex items-center gap-2">
                            <span className="text-[#aa3bff] font-mono font-bold text-xs">
                              {course.course_code || 'CS-COURSE'}
                            </span>
                            <span className="text-white font-semibold text-sm">
                              {course.course_title || course.section_number}
                            </span>
                            {course.section_number && course.course_title && (
                              <span className="text-xs px-2 py-0.5 rounded bg-[#141414] text-gray-400 font-mono">
                                Sec {course.section_number}
                              </span>
                            )}
                          </div>
                          <div className="flex items-center gap-3 text-xs text-gray-500 mt-1 font-mono">
                            {course.semester_name && <span>🗓 {course.semester_name}</span>}
                            {isStudent && course.enrollment_id && (
                              <span className="text-emerald-400 font-medium">✓ Enrolled</span>
                            )}
                          </div>
                        </div>
                      </div>

                      <div className="flex items-center gap-3">
                        <span className="text-xs text-gray-500 font-mono hidden sm:inline">
                          {isExpanded ? 'Collapse' : 'View Assignments & Modules'}
                        </span>
                        <span
                          className={`text-gray-400 text-xs transition-transform duration-200 ${
                            isExpanded ? 'rotate-180 text-[#aa3bff]' : ''
                          }`}
                        >
                          ▼
                        </span>
                      </div>
                    </button>

                    {/* Expanded Course Drawer */}
                    {isExpanded && (
                      <div className="border-t border-gray-800/90 bg-[#161616] p-5 space-y-5 animate-in slide-in-from-top-2 duration-200">
                        {/* Course Quick Action Tabs */}
                        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-gray-800 pb-3">
                          <div className="flex items-center gap-2">
                            <span className="text-xs font-bold uppercase tracking-wider text-gray-400">
                              Active Assignments & Labs
                            </span>
                          </div>

                          <div className="flex items-center gap-2">
                            {isFaculty && (
                              <>
                                <button
                                  onClick={() => navigate(`/teacher/courses/${course.id}`)}
                                  className="border border-gray-700 hover:border-[#aa3bff] px-3 py-1 rounded-lg text-xs font-semibold text-gray-300 transition-colors"
                                >
                                  Manage Course
                                </button>
                                <button
                                  onClick={() => navigate(`/teacher/courses/${course.id}/gradebook`)}
                                  className="bg-indigo-950/60 border border-indigo-700 hover:bg-indigo-900/60 text-indigo-300 px-3 py-1 rounded-lg text-xs font-semibold transition-colors"
                                >
                                  Full Gradebook
                                </button>
                                <button
                                  onClick={() => navigate(`/teacher/courses/${course.id}/modules`)}
                                  className="border border-gray-700 hover:border-[#aa3bff] px-3 py-1 rounded-lg text-xs font-semibold text-gray-300 transition-colors"
                                >
                                  Modules
                                </button>
                              </>
                            )}
                            {isStudent && (
                              <button
                                onClick={() => navigate('/workspace')}
                                className="bg-[#aa3bff] hover:bg-[#912ee6] text-white px-3 py-1 rounded-lg text-xs font-bold transition-colors"
                              >
                                Launch Sandbox
                              </button>
                            )}
                          </div>
                        </div>

                        {/* Assignments List */}
                        <AssignmentsList
                          courseId={course.id}
                          assignments={assignments[course.id] || []}
                          submissions={submissions}
                          isFaculty={isFaculty}
                        />

                        {/* Announcements Feed */}
                        <div className="border-t border-gray-800/90 pt-4 mt-4 space-y-3">
                          <div className="flex items-center justify-between">
                            <h4 className="text-xs font-bold uppercase tracking-wider text-gray-400 flex items-center gap-1.5">
                              <span>📢</span> Course Broadcasts & Updates
                            </h4>
                            {isFaculty && (
                              <button
                                onClick={() =>
                                  setShowAnnForm(showAnnForm === course.id ? null : course.id)
                                }
                                className="text-xs text-[#aa3bff] font-semibold hover:underline"
                              >
                                {showAnnForm === course.id ? 'Cancel' : '+ New Broadcast'}
                              </button>
                            )}
                          </div>

                          {showAnnForm === course.id && (
                            <div className="bg-[#1f1f1f] border border-gray-700 rounded-xl p-3.5 space-y-2.5">
                              <input
                                value={annTitle}
                                onChange={(e) => setAnnTitle(e.target.value)}
                                placeholder="Broadcast title..."
                                className="w-full bg-[#121212] border border-gray-700 rounded-lg px-3 py-1.5 text-xs text-white outline-none focus:border-[#aa3bff]"
                              />
                              <textarea
                                value={annBody}
                                onChange={(e) => setAnnBody(e.target.value)}
                                placeholder="Announcement details, room changes, or assignment tips..."
                                className="w-full bg-[#121212] border border-gray-700 rounded-lg px-3 py-1.5 text-xs text-white outline-none min-h-[60px]"
                              />
                              <button
                                onClick={async () => {
                                  if (!annTitle.trim()) return;
                                  await api.postAnnouncement(course.id, annTitle.trim(), annBody);
                                  setAnnTitle('');
                                  setAnnBody('');
                                  setShowAnnForm(null);
                                  loadAnnouncements(course.id);
                                }}
                                className="bg-[#aa3bff] hover:bg-[#912ee6] px-4 py-1.5 rounded-lg text-xs font-bold text-white transition-colors"
                              >
                                Post Announcement
                              </button>
                            </div>
                          )}

                          {!announcements[course.id] || announcements[course.id].length === 0 ? (
                            <p className="text-gray-500 text-xs italic">No announcements posted for this section yet.</p>
                          ) : (
                            <div className="space-y-2">
                              {announcements[course.id].map((a: any) => (
                                <div
                                  key={a.id}
                                  className="bg-[#1f1f1f] border border-gray-800 rounded-xl p-3 space-y-1"
                                >
                                  <div className="flex items-center justify-between">
                                    <span className="text-xs font-bold text-white">{a.title}</span>
                                    <div className="flex items-center gap-2">
                                      <span className="text-[11px] text-gray-500 font-mono">
                                        {a.created_at ? new Date(a.created_at).toLocaleDateString() : ''}
                                      </span>
                                      {isFaculty && (
                                        <button
                                          onClick={() =>
                                            api
                                              .deleteAnnouncement(a.id)
                                              .then(() => loadAnnouncements(course.id))
                                          }
                                          className="text-red-400 hover:text-red-300 text-xs font-mono"
                                        >
                                          ✕
                                        </button>
                                      )}
                                    </div>
                                  </div>
                                  {a.body && <p className="text-xs text-gray-300 leading-relaxed">{a.body}</p>}
                                </div>
                              ))}
                            </div>
                          )}
                        </div>
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          </div>

          {/* Right Executive Ecosystem Hub Column */}
          <div className="lg:col-span-4 space-y-4">
            {/* Quick Launchpad Card */}
            <div className="bg-[#1e1e1e] border border-gray-800 rounded-2xl p-5 space-y-4 shadow-xl">
              <div className="flex items-center justify-between border-b border-gray-800 pb-3">
                <h3 className="text-xs font-bold uppercase tracking-wider text-gray-300 flex items-center gap-2">
                  <span>⚡</span> Platform Quick Launch
                </h3>
                <span className="text-[10px] font-mono bg-emerald-950/60 text-emerald-400 px-2 py-0.5 rounded">
                  ONLINE
                </span>
              </div>

              <div className="space-y-2.5">
                <button
                  onClick={() => navigate('/workspace')}
                  className="w-full bg-[#252525] hover:bg-[#2d2d2d] border border-gray-700/80 hover:border-[#aa3bff] p-3 rounded-xl text-left transition-all group flex items-center justify-between"
                >
                  <div>
                    <div className="text-xs font-bold text-white group-hover:text-[#aa3bff] transition-colors">
                      💻 Dev Code-Workspace
                    </div>
                    <div className="text-[11px] text-gray-400 mt-0.5">Monaco + xterm.js + WASM Engine</div>
                  </div>
                  <span className="text-gray-500 group-hover:text-white transition-colors">→</span>
                </button>

                <button
                  onClick={() => navigate('/arena')}
                  className="w-full bg-[#252525] hover:bg-[#2d2d2d] border border-gray-700/80 hover:border-indigo-500 p-3 rounded-xl text-left transition-all group flex items-center justify-between"
                >
                  <div>
                    <div className="text-xs font-bold text-white group-hover:text-indigo-400 transition-colors">
                      🏆 CTF & CP Arena
                    </div>
                    <div className="text-[11px] text-gray-400 mt-0.5">Target Pods & Live Scoreboards</div>
                  </div>
                  <span className="text-gray-500 group-hover:text-white transition-colors">→</span>
                </button>

                <button
                  onClick={() => navigate('/exams')}
                  className="w-full bg-[#252525] hover:bg-[#2d2d2d] border border-gray-700/80 hover:border-amber-500 p-3 rounded-xl text-left transition-all group flex items-center justify-between"
                >
                  <div>
                    <div className="text-xs font-bold text-white group-hover:text-amber-400 transition-colors">
                      ⏱ Monitored Exam Center
                    </div>
                    <div className="text-[11px] text-gray-400 mt-0.5">Strict timers & hidden validation</div>
                  </div>
                  <span className="text-gray-500 group-hover:text-white transition-colors">→</span>
                </button>
              </div>
            </div>

            {/* Academic Tools Navigation */}
            <div className="bg-[#1e1e1e] border border-gray-800 rounded-2xl p-5 space-y-3 shadow-xl">
              <h3 className="text-xs font-bold uppercase tracking-wider text-gray-300">
                Academic Operations
              </h3>

              <div className="grid grid-cols-2 gap-2">
                <button
                  onClick={() => navigate('/catalog')}
                  className="bg-[#161616] hover:bg-[#222222] border border-gray-800 p-3 rounded-xl text-left transition-colors"
                >
                  <div className="text-xs font-bold text-white">📖 Catalog</div>
                  <div className="text-[10px] text-gray-500 mt-0.5">Course syllabi</div>
                </button>

                <button
                  onClick={() => navigate('/admin/semesters')}
                  className="bg-[#161616] hover:bg-[#222222] border border-gray-800 p-3 rounded-xl text-left transition-colors"
                >
                  <div className="text-xs font-bold text-white">🗓 Semesters</div>
                  <div className="text-[10px] text-gray-500 mt-0.5">Term calendar</div>
                </button>

                {isStudent && (
                  <>
                    <button
                      onClick={() => navigate('/student/courses')}
                      className="bg-[#161616] hover:bg-[#222222] border border-gray-800 p-3 rounded-xl text-left transition-colors"
                    >
                      <div className="text-xs font-bold text-white">🎒 Enroll</div>
                      <div className="text-[10px] text-gray-500 mt-0.5">Find offerings</div>
                    </button>
                    <button
                      onClick={() => navigate('/student/grades')}
                      className="bg-[#161616] hover:bg-[#222222] border border-gray-800 p-3 rounded-xl text-left transition-colors"
                    >
                      <div className="text-xs font-bold text-white">📊 My Grades</div>
                      <div className="text-[10px] text-gray-500 mt-0.5">Transcript view</div>
                    </button>
                  </>
                )}

                {isFaculty && (
                  <>
                    <button
                      onClick={() => navigate('/teacher/progress')}
                      className="bg-[#161616] hover:bg-[#222222] border border-gray-800 p-3 rounded-xl text-left transition-colors"
                    >
                      <div className="text-xs font-bold text-white">📈 Analytics</div>
                      <div className="text-[10px] text-gray-500 mt-0.5">Cohort telemetry</div>
                    </button>
                    <button
                      onClick={() => navigate('/teacher/exams/new')}
                      className="bg-[#161616] hover:bg-[#222222] border border-gray-800 p-3 rounded-xl text-left transition-colors"
                    >
                      <div className="text-xs font-bold text-white">✍️ Create Exam</div>
                      <div className="text-[10px] text-gray-500 mt-0.5">Test builder</div>
                    </button>
                  </>
                )}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

// ─── Subcomponent: Assignments & Auto-Grader Telemetry Row ───
function AssignmentsList({
  courseId,
  assignments,
  submissions,
  isFaculty,
}: {
  courseId: string;
  assignments: Assignment[];
  submissions: any[];
  isFaculty?: boolean;
}) {
  const navigate = useNavigate();

  if (assignments.length === 0) {
    return (
      <div className="text-center py-4 bg-[#141414] border border-gray-800/80 rounded-xl space-y-2">
        <p className="text-gray-500 text-xs">No active assignments created for this offering yet.</p>
        {isFaculty && (
          <button
            onClick={() => navigate(`/teacher/courses/${courseId}`)}
            className="text-xs text-[#aa3bff] font-bold hover:underline"
          >
            + Create First Assignment with Hidden Tests
          </button>
        )}
      </div>
    );
  }

  return (
    <div className="space-y-2">
      {assignments.map((a) => {
        const sub = submissions.find((s) => s.assignment_id === a.id);
        const isPassed = sub && sub.tests_passed === sub.tests_total && sub.tests_total > 0;

        return (
          <div
            key={a.id}
            className="bg-[#181818] border border-gray-800 hover:border-gray-700 rounded-xl p-3.5 flex items-center justify-between transition-colors text-xs"
          >
            <div className="space-y-1">
              <div className="flex items-center gap-2">
                <span className="font-bold text-white text-xs">{a.title}</span>
                <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-gray-800 text-gray-300">
                  {a.max_marks} Marks
                </span>
                {a.due_date && (
                  <span className="text-[11px] text-gray-500">
                    Due: {new Date(a.due_date).toLocaleDateString()}
                  </span>
                )}
              </div>

              {a.description && (
                <p className="text-gray-400 text-[11px] line-clamp-1">{a.description}</p>
              )}
            </div>

            <div className="flex items-center gap-3">
              {sub ? (
                <div className="text-right">
                  <div
                    className={`font-mono font-bold text-xs ${
                      isPassed ? 'text-emerald-400' : 'text-amber-400'
                    }`}
                  >
                    {sub.marks_awarded != null ? `${sub.marks_awarded} / ${a.max_marks}` : 'Submitted'}
                  </div>
                  <div className="text-[10px] text-gray-500 font-mono">
                    {sub.tests_passed !== undefined
                      ? `${sub.tests_passed}/${sub.tests_total} Tests Passed`
                      : 'Awaiting Grading'}
                  </div>
                </div>
              ) : (
                <span className="text-gray-500 font-mono text-[11px]">Unsubmitted</span>
              )}

              <button
                onClick={() => navigate('/workspace')}
                className={`px-3 py-1.5 rounded-lg font-bold text-xs transition-all ${
                  sub
                    ? 'border border-gray-700 hover:border-[#aa3bff] text-gray-300 hover:text-white'
                    : 'bg-[#aa3bff] hover:bg-[#912ee6] text-white shadow-sm shadow-[#aa3bff]/20'
                }`}
              >
                {sub ? 'Resubmit Code' : 'Solve in IDE'}
              </button>
            </div>
          </div>
        );
      })}
    </div>
  );
}
