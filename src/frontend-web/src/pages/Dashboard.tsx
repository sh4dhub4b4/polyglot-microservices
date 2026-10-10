import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import { useCourseStore } from '../store/courseStore';
import { useCatalogStore } from '../store/catalogStore';
import { api } from '../services/api';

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

  const [showCreateModal, setShowCreateModal] = useState(false);
  const [showSideDrawer, setShowSideDrawer] = useState(false);
  const [showUserMenu, setShowUserMenu] = useState(false);
  const [showAppsMenu, setShowAppsMenu] = useState(false);

  // Create offering form
  const [newSection, setNewSection] = useState('');
  const [newCapacity, setNewCapacity] = useState('40');
  const [newCatalogId, setNewCatalogId] = useState('');
  const [newSemesterId, setNewSemesterId] = useState('');
  const [createError, setCreateError] = useState('');

  const catalogStore = useCatalogStore();
  const [selectedSemesterFilter, setSelectedSemesterFilter] = useState<string>('all');
  const [searchQuery, setSearchQuery] = useState('');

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

  return (
    <div className="min-h-screen bg-[#202124] text-[#e8eaed] flex flex-col font-sans selection:bg-[#8ab4f8] selection:text-[#202124]">
      {/* ── Google Classroom Master Header ── */}
      <header className="sticky top-0 z-40 bg-[#202124] border-b border-[#3c4043] px-4 py-2 flex items-center justify-between shadow-sm">
        {/* Left hamburger + Logo */}
        <div className="flex items-center gap-4">
          <button
            onClick={() => setShowSideDrawer(!showSideDrawer)}
            className="w-10 h-10 rounded-full hover:bg-[#303134] flex items-center justify-center text-[#9aa0a6] hover:text-[#e8eaed] transition-colors"
            title="Main menu"
          >
            <svg className="w-6 h-6" fill="currentColor" viewBox="0 0 24 24">
              <path d="M3 18h18v-2H3v2zm0-5h18v-2H3v2zm0-7v2h18V6H3z"/>
            </svg>
          </button>

          <div
            onClick={() => navigate('/')}
            className="flex items-center gap-2.5 cursor-pointer select-none"
          >
            <div className="w-8 h-8 rounded-lg bg-[#137333] flex items-center justify-center text-white font-black text-sm shadow">
              <svg className="w-5 h-5 text-white" viewBox="0 0 24 24" fill="currentColor">
                <path d="M12 3L1 9l11 6l9-4.91V17h2V9L12 3z M5 13.18v4L12 21l7-3.82v-4L12 17L5 13.18z"/>
              </svg>
            </div>
            <span className="text-[20px] font-normal tracking-tight text-[#e8eaed] hover:text-[#8ab4f8] transition-colors">
              Google Classroom <span className="text-xs text-[#8ab4f8] font-mono font-medium ml-1">Ace 2.0</span>
            </span>
          </div>
        </div>

        {/* Center Search Bar */}
        <div className="hidden md:flex flex-1 max-w-xl mx-8 items-center bg-[#303134] rounded-full px-4 py-2 border border-transparent focus-within:border-[#8ab4f8] focus-within:bg-[#202124] transition-all">
          <svg className="w-5 h-5 text-[#9aa0a6] mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
          </svg>
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search your classes and course codes..."
            className="w-full bg-transparent text-sm text-[#e8eaed] placeholder-[#9aa0a6] outline-none"
          />
        </div>

        {/* Right Google Actions Menu */}
        <div className="flex items-center gap-2">
          {/* Create or Join Class Plus (+) Button */}
          <div className="relative">
            <button
              onClick={() => {
                if (isFaculty) setShowCreateModal(true);
                else navigate('/student/courses');
              }}
              className="w-10 h-10 rounded-full hover:bg-[#303134] flex items-center justify-center text-[#e8eaed] transition-colors"
              title={isFaculty ? 'Create or join a class' : 'Join a class'}
            >
              <svg className="w-6 h-6" fill="currentColor" viewBox="0 0 24 24">
                <path d="M19 13h-6v6h-2v-6H5v-2h6V5h2v6h6v2z"/>
              </svg>
            </button>
          </div>

          {/* Google Apps 9-dots icon (Ecosystem Switcher) */}
          <div className="relative">
            <button
              onClick={() => setShowAppsMenu(!showAppsMenu)}
              className="w-10 h-10 rounded-full hover:bg-[#303134] flex items-center justify-center text-[#9aa0a6] hover:text-[#e8eaed] transition-colors"
              title="Google apps & Ace tools"
            >
              <svg className="w-6 h-6" fill="currentColor" viewBox="0 0 24 24">
                <path d="M6 10c-1.1 0-2 .9-2 2s.9 2 2 2 2-.9 2-2-.9-2-2-2zm12 0c-1.1 0-2 .9-2 2s.9 2 2 2 2-.9 2-2-.9-2-2-2zm-6 0c-1.1 0-2 .9-2 2s.9 2 2 2 2-.9 2-2-.9-2-2-2zM6 4c-1.1 0-2 .9-2 2s.9 2 2 2 2-.9 2-2-.9-2-2-2zm12 0c-1.1 0-2 .9-2 2s.9 2 2 2 2-.9 2-2-.9-2-2-2zm-6 0c-1.1 0-2 .9-2 2s.9 2 2 2 2-.9 2-2-.9-2-2-2zm-6 12c-1.1 0-2 .9-2 2s.9 2 2 2 2-.9 2-2-.9-2-2-2zm12 0c-1.1 0-2 .9-2 2s.9 2 2 2 2-.9 2-2-.9-2-2-2zm-6 0c-1.1 0-2 .9-2 2s.9 2 2 2 2-.9 2-2-.9-2-2-2z"/>
              </svg>
            </button>

            {/* Apps Dropdown Matrix */}
            {showAppsMenu && (
              <div className="absolute right-0 mt-2 w-72 bg-[#2d2e31] border border-[#3c4043] rounded-2xl p-4 shadow-2xl z-50 animate-in fade-in duration-150">
                <div className="text-xs font-semibold text-[#9aa0a6] uppercase tracking-wider mb-3 px-2">Ace 2.0 Ecosystem</div>
                <div className="grid grid-cols-3 gap-3 text-center">
                  <div onClick={() => { setShowAppsMenu(false); navigate('/workspace'); }} className="p-2.5 rounded-xl hover:bg-[#3c4043] cursor-pointer transition-colors">
                    <div className="text-2xl mb-1">💻</div>
                    <div className="text-xs text-[#e8eaed] font-medium truncate">IDE Sandbox</div>
                  </div>
                  <div onClick={() => { setShowAppsMenu(false); navigate('/arena'); }} className="p-2.5 rounded-xl hover:bg-[#3c4043] cursor-pointer transition-colors">
                    <div className="text-2xl mb-1">🏆</div>
                    <div className="text-xs text-[#e8eaed] font-medium truncate">CTF Arena</div>
                  </div>
                  <div onClick={() => { setShowAppsMenu(false); navigate('/exams'); }} className="p-2.5 rounded-xl hover:bg-[#3c4043] cursor-pointer transition-colors">
                    <div className="text-2xl mb-1">⏱</div>
                    <div className="text-xs text-[#e8eaed] font-medium truncate">Exams</div>
                  </div>
                  <div onClick={() => { setShowAppsMenu(false); navigate('/catalog'); }} className="p-2.5 rounded-xl hover:bg-[#3c4043] cursor-pointer transition-colors">
                    <div className="text-2xl mb-1">📖</div>
                    <div className="text-xs text-[#e8eaed] font-medium truncate">Catalog</div>
                  </div>
                  <div onClick={() => { setShowAppsMenu(false); navigate('/admin/semesters'); }} className="p-2.5 rounded-xl hover:bg-[#3c4043] cursor-pointer transition-colors">
                    <div className="text-2xl mb-1">🗓</div>
                    <div className="text-xs text-[#e8eaed] font-medium truncate">Semesters</div>
                  </div>
                  <div onClick={() => { setShowAppsMenu(false); navigate(isFaculty ? '/teacher/progress' : '/student/progress'); }} className="p-2.5 rounded-xl hover:bg-[#3c4043] cursor-pointer transition-colors">
                    <div className="text-2xl mb-1">📊</div>
                    <div className="text-xs text-[#e8eaed] font-medium truncate">Progress</div>
                  </div>
                </div>
              </div>
            )}
          </div>

          {/* User Profile Avatar */}
          <div className="relative">
            <button
              onClick={() => setShowUserMenu(!showUserMenu)}
              className="w-9 h-9 rounded-full bg-[#8ab4f8] text-[#202124] font-bold text-sm flex items-center justify-center hover:ring-2 hover:ring-[#8ab4f8]/50 transition-all ml-1"
            >
              {user?.displayName ? user.displayName.charAt(0).toUpperCase() : 'U'}
            </button>

            {showUserMenu && (
              <div className="absolute right-0 mt-2 w-64 bg-[#2d2e31] border border-[#3c4043] rounded-2xl p-4 shadow-2xl z-50">
                <div className="text-center pb-3 border-b border-[#3c4043]">
                  <div className="w-12 h-12 rounded-full bg-[#8ab4f8] text-[#202124] font-bold text-lg flex items-center justify-center mx-auto mb-2">
                    {user?.displayName ? user.displayName.charAt(0).toUpperCase() : 'U'}
                  </div>
                  <div className="font-medium text-sm text-[#e8eaed]">{user?.displayName}</div>
                  <div className="text-xs text-[#9aa0a6] truncate">{user?.userId}</div>
                  <div className="mt-1 text-[11px] font-mono px-2 py-0.5 rounded-full bg-[#3c4043] text-[#8ab4f8] inline-block font-semibold uppercase">
                    {user?.role}
                  </div>
                </div>

                {credits && (
                  <div className="py-2.5 px-1 border-b border-[#3c4043] text-xs flex justify-between items-center font-mono">
                    <span className="text-[#9aa0a6]">Compute Credits:</span>
                    <span className="text-[#8ab4f8] font-bold">{credits.remaining.toFixed(1)} CR</span>
                  </div>
                )}

                <div className="pt-3">
                  <button
                    onClick={() => { logout(); navigate('/login'); }}
                    className="w-full py-2 text-center text-xs font-semibold text-red-400 hover:bg-[#3c4043] rounded-lg transition-colors"
                  >
                    Sign out of Ace Classroom
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      </header>

      {/* ── Google Classroom Side Drawer / Sidebar ── */}
      {showSideDrawer && (
        <div className="fixed inset-0 z-50 flex">
          <div
            className="fixed inset-0 bg-black/60 transition-opacity"
            onClick={() => setShowSideDrawer(false)}
          />
          <div className="relative w-72 bg-[#28292c] border-r border-[#3c4043] h-full p-4 flex flex-col justify-between shadow-2xl z-10 animate-in slide-in-from-left duration-200">
            <div className="space-y-4">
              <div className="flex items-center gap-3 px-2 py-1 text-sm font-semibold text-[#8ab4f8]">
                <svg className="w-5 h-5 text-[#8ab4f8]" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M10 20v-6h4v6h5v-8h3L12 3 2 12h3v8z"/>
                </svg>
                Classes Overview
              </div>

              <div className="border-t border-[#3c4043] pt-3 space-y-1">
                <div className="text-[11px] font-bold uppercase tracking-wider text-[#9aa0a6] px-3 mb-1">
                  {isFaculty ? 'Teaching' : 'Enrolled'}
                </div>
                {courses.map((c) => (
                  <div
                    key={c.id}
                    onClick={() => {
                      setShowSideDrawer(false);
                      navigate(isFaculty ? `/teacher/courses/${c.id}` : '/workspace');
                    }}
                    className="flex items-center gap-3 px-3 py-2 rounded-lg text-xs text-[#e8eaed] hover:bg-[#3c4043] cursor-pointer transition-colors"
                  >
                    <span className="w-6 h-6 rounded-full bg-[#1967d2] text-white flex items-center justify-center font-bold text-[10px]">
                      {c.course_code ? c.course_code.charAt(0) : 'C'}
                    </span>
                    <div className="truncate">
                      <div className="font-semibold truncate">{c.course_title || c.section_number}</div>
                      <div className="text-[10px] text-[#9aa0a6]">{c.course_code}</div>
                    </div>
                  </div>
                ))}
              </div>

              <div className="border-t border-[#3c4043] pt-3 space-y-1 text-xs">
                <div
                  onClick={() => { setShowSideDrawer(false); navigate('/workspace'); }}
                  className="flex items-center gap-3 px-3 py-2 rounded-lg text-[#e8eaed] hover:bg-[#3c4043] cursor-pointer"
                >
                  <span>💻</span> Cloud IDE Workspace
                </div>
                <div
                  onClick={() => { setShowSideDrawer(false); navigate('/arena'); }}
                  className="flex items-center gap-3 px-3 py-2 rounded-lg text-[#e8eaed] hover:bg-[#3c4043] cursor-pointer"
                >
                  <span>🏆</span> CTF & CP Arena
                </div>
                <div
                  onClick={() => { setShowSideDrawer(false); navigate('/exams'); }}
                  className="flex items-center gap-3 px-3 py-2 rounded-lg text-[#e8eaed] hover:bg-[#3c4043] cursor-pointer"
                >
                  <span>⏱</span> Monitored Exams
                </div>
                <div
                  onClick={() => { setShowSideDrawer(false); navigate('/catalog'); }}
                  className="flex items-center gap-3 px-3 py-2 rounded-lg text-[#e8eaed] hover:bg-[#3c4043] cursor-pointer"
                >
                  <span>📖</span> Course Catalog
                </div>
              </div>
            </div>

            <div className="border-t border-[#3c4043] pt-3 text-xs text-[#9aa0a6] px-2">
              Ace 2.0 Academic Cloud · Zero-Trust
            </div>
          </div>
        </div>
      )}

      {/* ── Main Google Classroom Canvas ── */}
      <main className="flex-1 p-6 max-w-7xl w-full mx-auto space-y-6">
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
