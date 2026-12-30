import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import { useCourseStore } from '../store/courseStore';
import { useCatalogStore } from '../store/catalogStore';
import { api } from '../services/api';
import { GoogleNavBar } from '../components/common/GoogleNavBar';
import { GoogleIcon } from '../components/common/GoogleIcon';

// Google Classroom Card Header Colors
const HEADER_GRADIENTS = [
  'from-[#1967d2] to-[#1557b0]', // Google Blue
  'from-[#137333] to-[#0d652d]', // Google Green
  'from-[#a50e0e] to-[#8c0b0b]', // Google Red
  'from-[#7627bb] to-[#5e199e]', // Google Purple
  'from-[#e37400] to-[#b05a00]', // Google Orange
  'from-[#007b83] to-[#005f66]', // Google Teal
];

export const Dashboard: React.FC = () => {
  const navigate = useNavigate();
  const { user } = useAuthStore();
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

  const [showCreateModal, setShowCreateModal] = useState(false);

  // Create offering form
  const [newSection, setNewSection] = useState('');
  const [newCapacity, setNewCapacity] = useState('40');
  const [newCatalogId, setNewCatalogId] = useState('');
  const [newSemesterId, setNewSemesterId] = useState('');
  const [createError, setCreateError] = useState('');

  const catalogStore = useCatalogStore();
  const [selectedSemesterFilter, setSelectedSemesterFilter] = useState<string>('all');
  const searchQuery = '';

  const isFaculty = user?.role === 'faculty';
  const isStudent = user?.role === 'student';

  useEffect(() => {
    loadCourses();
    loadSubmissions();
    loadCredits();
    catalogStore.loadCatalog();
    catalogStore.loadSemesters();
  }, []);

  // Pre-load assignments for courses
  useEffect(() => {
    courses.forEach((c) => {
      if (!assignments[c.id]) {
        loadAssignments(c.id);
      }
    });
  }, [courses]);

  const handleCreateCourse = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newSection.trim() || !newCatalogId || !newSemesterId) {
      setCreateError('Class name, section, and semester are required.');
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
      setShowCreateModal(false);
      await loadCourses();
    } catch (err: any) {
      setCreateError(err.message || 'Failed to create class');
    }
  };

  const filteredCourses = courses.filter((c) => {
    const matchesSearch =
      (c.course_code?.toLowerCase().includes(searchQuery.toLowerCase()) ?? false) ||
      (c.course_title?.toLowerCase().includes(searchQuery.toLowerCase()) ?? false) ||
      (c.section_number?.toLowerCase().includes(searchQuery.toLowerCase()) ?? false);

    const matchesSemester =
      selectedSemesterFilter === 'all' || c.semester_name === selectedSemesterFilter;

    return matchesSearch && matchesSemester;
  });

  const activeHeroCourse = filteredCourses[0] || courses[0];

  return (
    <div className="min-h-screen bg-[#0e131f] text-[#e2e8f0] flex flex-col font-sans selection:bg-blue-500 selection:text-white">
      {/* ── Google Classroom Master Navigation Bar ── */}
      <GoogleNavBar />

      {/* ── Main Dashboard Body: Bento Grid + Academic Classroom ── */}
      <main className="flex-1 max-w-7xl w-full mx-auto p-4 md:p-8 space-y-6">

        {/* ── Top Bento Row: Hero Active Course & Compute Gauge ── */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">

          {/* Bento Cell 1 (8 Cols): Hero Active Course with Glassmorphism */}
          <div className="lg:col-span-8 backdrop-blur-xl bg-gradient-to-br from-[#162136]/90 to-[#101726]/90 border border-white/10 rounded-3xl p-6 relative overflow-hidden shadow-2xl flex flex-col justify-between group">
            <div className="absolute -right-12 -bottom-12 w-64 h-64 bg-blue-500/10 rounded-full blur-3xl pointer-events-none"></div>

            <div>
              <div className="flex items-center justify-between mb-3">
                <span className="text-xs font-mono px-3 py-1 rounded-full bg-blue-500/20 text-blue-300 border border-blue-400/30 font-semibold">
                  {activeHeroCourse ? `${activeHeroCourse.course_code || 'CS-ACAD'} · Sec ${activeHeroCourse.section_number}` : 'Academic Cloud'}
                </span>
                <span className="text-xs text-slate-400 font-medium">
                  Semester: {activeHeroCourse?.semester_name || 'Fall 2026'}
                </span>
              </div>

              <h2 className="text-2xl font-black text-white tracking-tight mb-2">
                {activeHeroCourse?.course_title || 'Distributed Systems & Cloud Kernels'}
              </h2>
              <p className="text-xs text-slate-300 max-w-xl leading-relaxed">
                Integrated Google Classroom academic lifecycle: units, hierarchical modules, zero-trust sandbox pod testing, and proctored exam anti-cheat.
              </p>
            </div>

            <div className="mt-6 pt-4 border-t border-white/10 flex flex-wrap items-center gap-3">
              <button
                onClick={() => navigate(isFaculty ? (activeHeroCourse ? `/teacher/courses/${activeHeroCourse.id}` : '/') : '/workspace')}
                className="px-5 py-2.5 rounded-2xl bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 text-white text-xs font-bold shadow-lg shadow-blue-600/30 transition-all flex items-center gap-2"
              >
                <span>{isFaculty ? 'Manage Class Stream' : 'Open Dev Workspace'}</span>
                <span>→</span>
              </button>

              <button
                onClick={() => navigate('/arena')}
                className="px-4 py-2.5 rounded-2xl bg-white/5 hover:bg-white/10 border border-white/10 text-slate-200 text-xs font-semibold transition-all flex items-center gap-2"
              >
                <GoogleIcon name="trophy" className="w-4 h-4 text-purple-400" />
                <span>CTF Lab Arena</span>
              </button>

              {isFaculty && (
                <button
                  onClick={() => setShowCreateModal(true)}
                  className="px-4 py-2.5 rounded-2xl bg-white/5 hover:bg-white/10 border border-white/10 text-slate-200 text-xs font-semibold transition-all"
                >
                  + Add Course Offering
                </button>
              )}
            </div>
          </div>

          {/* Bento Cell 2 (4 Cols): Compute Quota & WASM Telemetry */}
          <div className="lg:col-span-4 backdrop-blur-xl bg-[#131b2c]/85 border border-white/10 rounded-3xl p-6 flex flex-col justify-between shadow-xl">
            <div>
              <div className="flex items-center justify-between text-xs text-slate-400 mb-2 font-medium">
                <span>Tenant Compute Credits</span>
                <span className="font-mono text-emerald-400 font-bold">
                  {credits ? `${credits.remaining.toFixed(0)} CR` : '8,450 / 10,000 hrs'}
                </span>
              </div>
              <div className="text-3xl font-extrabold text-white font-mono mb-2">
                {credits ? credits.remaining.toFixed(0) : '8,450'}
                <span className="text-xs text-slate-400 font-normal font-sans ml-1">Credits Available</span>
              </div>
              <div className="w-full bg-slate-800 h-2 rounded-full overflow-hidden mb-4 border border-white/5">
                <div className="bg-gradient-to-r from-blue-500 to-indigo-500 h-full rounded-full" style={{ width: '84%' }}></div>
              </div>
            </div>

            <div className="space-y-2 text-xs">
              <div className="bg-[#0b101b] p-3 rounded-2xl border border-white/5 flex items-center justify-between">
                <span className="text-slate-400">Execution Mode</span>
                <span className="text-emerald-400 font-mono font-semibold">● Hybrid (WASM + K8s)</span>
              </div>
              <div className="bg-[#0b101b] p-3 rounded-2xl border border-white/5 flex items-center justify-between">
                <span className="text-slate-400">Active Tenant</span>
                <span className="text-blue-300 font-mono">MIT-EECS-2026</span>
              </div>
            </div>
          </div>

        </div>

        {/* ── Mid Bento Row: Quick IDE Scratchpad, CTF Arena & Exam Center ── */}
        <div className="grid grid-cols-1 md:grid-cols-12 gap-5">

          {/* Bento Cell 3 (4 Cols): Quick Code Runner / Scratchpad */}
          <div className="md:col-span-4 backdrop-blur-xl bg-[#131b2c]/85 border border-white/10 rounded-3xl p-5 space-y-3 shadow-xl">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold uppercase tracking-wider text-indigo-400 flex items-center gap-1.5">
                <span className="w-2 h-2 rounded-full bg-indigo-400"></span> Monaco IDE Preview
              </span>
              <span className="text-[11px] font-mono text-slate-400">Pyodide WASM</span>
            </div>
            <div className="bg-[#0b101b] border border-white/5 rounded-2xl p-3.5 font-mono text-xs text-slate-300 space-y-1">
              <div className="text-indigo-300"># Interactive student scratchpad</div>
              <div>def calculate_consensus(votes):</div>
              <div className="pl-4">return sum(votes) &gt; (len(votes) // 2)</div>
              <div className="text-emerald-400 pt-1">&gt;&gt; Ready for client execution</div>
            </div>
            <button
              onClick={() => navigate('/workspace')}
              className="w-full py-2.5 bg-indigo-600/20 hover:bg-indigo-600/30 text-indigo-300 border border-indigo-500/30 rounded-2xl text-xs font-bold transition-all"
            >
              Launch Full Monaco IDE →
            </button>
          </div>

          {/* Bento Cell 4 (5 Cols): CTF & Competition Status */}
          <div className="md:col-span-5 backdrop-blur-xl bg-[#131b2c]/85 border border-white/10 rounded-3xl p-5 space-y-3 shadow-xl">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold uppercase tracking-wider text-purple-400 flex items-center gap-1.5">
                <span className="w-2 h-2 rounded-full bg-purple-400"></span> Inter-Uni Cyber Lab Arena
              </span>
              <span className="text-xs font-mono text-slate-400">Scoreboard: Live</span>
            </div>
            <div className="grid grid-cols-2 gap-2.5 text-xs">
              <div className="bg-[#0b101b] border border-white/5 rounded-2xl p-3">
                <div className="text-slate-400">Active Challenge</div>
                <div className="text-white font-bold text-xs mt-1 truncate">Stack Smasher 101</div>
                <div className="text-purple-300 font-mono text-[10px] mt-0.5">+150 Pts · PWN</div>
              </div>
              <div className="bg-[#0b101b] border border-white/5 rounded-2xl p-3">
                <div className="text-slate-400">Sandbox Target Pod</div>
                <div className="text-emerald-400 font-mono text-xs mt-1">pod-9102 Online</div>
                <div className="text-slate-500 font-mono text-[10px] mt-0.5">Port 9001 Isolated</div>
              </div>
            </div>
            <button
              onClick={() => navigate('/arena')}
              className="w-full py-2.5 bg-purple-600/20 hover:bg-purple-600/30 text-purple-300 border border-purple-500/30 rounded-2xl text-xs font-bold transition-all"
            >
              Open CTF Arena & WebShell →
            </button>
          </div>

          {/* Bento Cell 5 (3 Cols): Proctored Exam Center */}
          <div className="md:col-span-3 backdrop-blur-xl bg-[#131b2c]/85 border border-white/10 rounded-3xl p-5 flex flex-col justify-between shadow-xl">
            <div>
              <span className="text-xs font-bold uppercase tracking-wider text-rose-400 flex items-center gap-1.5 mb-2">
                <span className="w-2 h-2 rounded-full bg-rose-400"></span> Exam Center
              </span>
              <h3 className="text-xs font-bold text-white mb-1">Midterm Exam 2026</h3>
              <p className="text-[11px] text-slate-400 leading-snug mb-3">
                Anti-cheat proctoring: fullscreen lock & window blur strike tracking.
              </p>
            </div>
            <button
              onClick={() => navigate('/exams')}
              className="w-full py-2.5 bg-rose-600/20 hover:bg-rose-600/30 text-rose-300 border border-rose-500/30 rounded-2xl text-xs font-bold transition-all"
            >
              View Exams →
            </button>
          </div>

        </div>

        {/* ── Google Classroom All Courses Feed ── */}
        <div className="space-y-4 pt-4">
          {/* Top Filter Chips */}
          <div className="flex flex-wrap items-center justify-between gap-3 pb-2 border-b border-[#3c4043]/60">
            <div className="flex items-center gap-2">
              <span className="text-xs text-[#9aa0a6] font-semibold uppercase tracking-wider">Semester:</span>
              <select
                value={selectedSemesterFilter}
                onChange={(e) => setSelectedSemesterFilter(e.target.value)}
                className="bg-[#303134] border border-[#3c4043] text-xs text-[#e8eaed] rounded-lg px-3 py-1.5 outline-none focus:border-[#8ab4f8]"
              >
                <option value="all">All Active Terms</option>
                {catalogStore.semesters.map((s) => (
                  <option key={s.id} value={s.name}>
                    {s.name}
                  </option>
                ))}
              </select>
            </div>

            <div className="flex items-center gap-3">
              {isFaculty && (
                <button
                  onClick={() => setShowCreateModal(true)}
                  className="bg-[#8ab4f8] hover:bg-[#aecbfa] text-[#202124] font-semibold px-4 py-1.5 rounded-lg text-xs transition-colors shadow flex items-center gap-1.5"
                >
                  + Create class
                </button>
              )}
              {isStudent && (
                <button
                  onClick={() => navigate('/student/courses')}
                  className="bg-[#8ab4f8] hover:bg-[#aecbfa] text-[#202124] font-semibold px-4 py-1.5 rounded-lg text-xs transition-colors shadow flex items-center gap-1.5"
                >
                  + Join class
                </button>
              )}
            </div>
          </div>
        </div>

        {error && (
          <div className="bg-red-950/40 border border-red-800 text-red-300 px-4 py-3 rounded-xl text-sm">
            {error}
          </div>
        )}

        {/* Loading Spinner */}
        {loading && (
          <div className="py-20 text-center space-y-3">
            <div className="inline-block w-8 h-8 border-3 border-[#8ab4f8] border-t-transparent rounded-full animate-spin"></div>
            <p className="text-xs text-[#9aa0a6]">Loading your Google Classroom dashboard...</p>
          </div>
        )}

        {/* Empty State */}
        {!loading && filteredCourses.length === 0 && (
          <div className="bg-[#28292c] border border-[#3c4043] rounded-2xl p-16 text-center space-y-4 max-w-md mx-auto my-10 shadow-xl">
            <div className="w-16 h-16 rounded-full bg-[#3c4043] flex items-center justify-center text-3xl mx-auto">
              🎓
            </div>
            <h3 className="text-lg font-bold text-white">Don't see your existing classes?</h3>
            <p className="text-xs text-[#9aa0a6] leading-relaxed">
              {isFaculty
                ? 'Create your first course offering section to publish assignments and automated code grading.'
                : 'Ask your professor for the class enrollment code or browse available courses in the catalog.'}
            </p>
            <button
              onClick={() => (isFaculty ? setShowCreateModal(true) : navigate('/student/courses'))}
              className="bg-[#8ab4f8] hover:bg-[#aecbfa] text-[#202124] font-bold px-5 py-2 rounded-lg text-xs transition-colors"
            >
              {isFaculty ? 'Create a class' : 'Browse Course Catalog'}
            </button>
          </div>
        )}

        {/* ── Google Classroom Card Grid ── */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
          {filteredCourses.map((course, idx) => {
            const gradient = HEADER_GRADIENTS[idx % HEADER_GRADIENTS.length];
            const courseAssignments = assignments[course.id] || [];
            const upcomingAssignment = courseAssignments.find((a) => !submissions.some((s) => s.assignment_id === a.id));

            return (
              <div
                key={course.id}
                className="bg-[#28292c] border border-[#3c4043] hover:border-[#5f6368] rounded-xl overflow-hidden shadow-lg hover:shadow-2xl transition-all flex flex-col justify-between group"
              >
                {/* Google Card Header with Gradient */}
                <div className={`p-4 bg-gradient-to-r ${gradient} text-white relative min-h-[120px] flex flex-col justify-between cursor-pointer`}
                  onClick={() => navigate(isFaculty ? `/teacher/courses/${course.id}` : '/workspace')}
                >
                  <div className="flex items-start justify-between">
                    <div>
                      <h2 className="text-lg font-bold leading-snug group-hover:underline line-clamp-1">
                        {course.course_title || course.section_number}
                      </h2>
                      <p className="text-xs text-white/80 font-mono mt-0.5">
                        {course.course_code || 'CS-ACAD'} · Sec {course.section_number}
                      </p>
                    </div>

                    {/* Options 3-dots */}
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        navigate(isFaculty ? `/teacher/courses/${course.id}` : '/workspace');
                      }}
                      className="text-white/80 hover:text-white p-1 rounded-full hover:bg-black/20"
                    >
                      <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
                        <path d="M12 8c1.1 0 2-.9 2-2s-.9-2-2-2-2 .9-2 2 .9 2 2 2zm0 2c-1.1 0-2 .9-2 2s.9 2 2 2 2-.9 2-2-.9-2-2-2zm0 6c-1.1 0-2 .9-2 2s.9 2 2 2 2-.9 2-2-.9-2-2-2z"/>
                      </svg>
                    </button>
                  </div>

                  <div className="text-[11px] text-white/90 flex items-center justify-between">
                    <span>🗓 {course.semester_name || 'Fall 2026'}</span>
                    <span className="bg-black/20 px-2 py-0.5 rounded font-mono text-[10px]">
                      {isStudent ? 'Enrolled' : 'Faculty'}
                    </span>
                  </div>
                </div>

                {/* Card Body: Due Assignments / Quick Stats */}
                <div className="p-4 flex-1 flex flex-col justify-between space-y-3 min-h-[110px] bg-[#28292c]">
                  {upcomingAssignment ? (
                    <div className="space-y-1">
                      <div className="text-[11px] text-[#9aa0a6] uppercase tracking-wider font-bold">Due Soon</div>
                      <div
                        onClick={() => navigate('/workspace')}
                        className="text-xs text-[#8ab4f8] hover:underline cursor-pointer font-medium line-clamp-2"
                      >
                        {upcomingAssignment.title} ({upcomingAssignment.max_marks} pts)
                      </div>
                    </div>
                  ) : (
                    <div className="text-xs text-[#9aa0a6] py-2 italic">
                      Woohoo, no work due soon!
                    </div>
                  )}

                  {/* Submission status tally */}
                  <div className="flex items-center justify-between text-[11px] text-[#9aa0a6] pt-2 border-t border-[#3c4043]">
                    <span>{courseAssignments.length} Assignments</span>
                    {isFaculty && (
                      <span
                        onClick={() => navigate(`/teacher/courses/${course.id}/gradebook`)}
                        className="text-[#8ab4f8] hover:underline cursor-pointer font-medium"
                      >
                        Gradebook →
                      </span>
                    )}
                  </div>
                </div>

                {/* Google Card Bottom Action Bar */}
                <div className="px-4 py-2.5 bg-[#202124] border-t border-[#3c4043] flex items-center justify-end gap-3 text-[#9aa0a6]">
                  {isFaculty && (
                    <button
                      onClick={() => navigate(`/teacher/courses/${course.id}/gradebook`)}
                      className="hover:text-[#8ab4f8] transition-colors p-1"
                      title="Open Gradebook"
                    >
                      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                      </svg>
                    </button>
                  )}

                  <button
                    onClick={() => navigate('/workspace')}
                    className="hover:text-[#8ab4f8] transition-colors p-1"
                    title="Launch Code Editor"
                  >
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M10 20l4-16m4 4l4 4-4 4M6 16l-4-4 4-4" />
                    </svg>
                  </button>

                  <button
                    onClick={() => navigate(isFaculty ? `/teacher/courses/${course.id}` : `/teacher/courses/${course.id}`)}
                    className="hover:text-[#8ab4f8] transition-colors p-1"
                    title="Open Folder / Class Details"
                  >
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M3 7v10a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-6l-2-2H5a2 2 0 00-2 2z" />
                    </svg>
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      </main>

      {/* ── Google Modal: Create Class (Faculty) ── */}
      {showCreateModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
          <div
            className="fixed inset-0 bg-black/70 backdrop-blur-sm"
            onClick={() => setShowCreateModal(false)}
          />
          <div className="relative bg-[#28292c] border border-[#3c4043] rounded-2xl max-w-md w-full p-6 shadow-2xl z-10 space-y-5 animate-in zoom-in-95 duration-150">
            <div className="flex items-center justify-between border-b border-[#3c4043] pb-3">
              <h2 className="text-lg font-bold text-white">Create class</h2>
              <button
                onClick={() => setShowCreateModal(false)}
                className="text-[#9aa0a6] hover:text-white"
              >
                ✕
              </button>
            </div>

            {createError && (
              <p className="text-red-300 bg-red-950/50 p-2.5 rounded-lg border border-red-800 text-xs">
                {createError}
              </p>
            )}

            <form onSubmit={handleCreateCourse} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-[#9aa0a6] mb-1">
                  Course from Catalog (required)
                </label>
                <select
                  value={newCatalogId}
                  onChange={(e) => setNewCatalogId(e.target.value)}
                  className="w-full bg-[#1f2023] border border-[#3c4043] rounded-lg px-3 py-2 text-xs text-white outline-none focus:border-[#8ab4f8]"
                  required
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
                <label className="block text-xs font-semibold text-[#9aa0a6] mb-1">
                  Section identifier (required)
                </label>
                <input
                  type="text"
                  value={newSection}
                  onChange={(e) => setNewSection(e.target.value)}
                  placeholder="e.g. Section 01 / Lab A"
                  className="w-full bg-[#1f2023] border border-[#3c4043] rounded-lg px-3 py-2 text-xs text-white outline-none focus:border-[#8ab4f8]"
                  required
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-[#9aa0a6] mb-1">
                  Academic Semester
                </label>
                <select
                  value={newSemesterId}
                  onChange={(e) => setNewSemesterId(e.target.value)}
                  className="w-full bg-[#1f2023] border border-[#3c4043] rounded-lg px-3 py-2 text-xs text-white outline-none focus:border-[#8ab4f8]"
                  required
                >
                  <option value="">— Select Semester —</option>
                  {catalogStore.semesters.map((s) => (
                    <option key={s.id} value={s.id}>
                      {s.name}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-[#9aa0a6] mb-1">
                  Max capacity (seats)
                </label>
                <input
                  type="number"
                  value={newCapacity}
                  onChange={(e) => setNewCapacity(e.target.value)}
                  className="w-full bg-[#1f2023] border border-[#3c4043] rounded-lg px-3 py-2 text-xs text-white outline-none focus:border-[#8ab4f8]"
                />
              </div>

              <div className="flex items-center justify-end gap-3 pt-3 border-t border-[#3c4043]">
                <button
                  type="button"
                  onClick={() => setShowCreateModal(false)}
                  className="px-4 py-2 text-xs font-semibold text-[#8ab4f8] hover:bg-[#3c4043] rounded-lg transition-colors"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-5 py-2 text-xs font-bold bg-[#8ab4f8] hover:bg-[#aecbfa] text-[#202124] rounded-lg transition-colors shadow"
                >
                  Create
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
