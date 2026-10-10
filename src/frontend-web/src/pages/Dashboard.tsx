import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import { useCourseStore, type Assignment } from '../store/courseStore';
import { useCatalogStore } from '../store/catalogStore';
import { api } from '../services/api';

export const Dashboard: React.FC = () => {
  const navigate = useNavigate();
  const { user, logout } = useAuthStore();
  const { courses, assignments, submissions, credits, loading, error, loadCourses, loadAssignments, loadSubmissions, loadCredits } = useCourseStore();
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

  const loadAnnouncements = async (courseId: string) => {
    try {
      const data = isFaculty
        ? await api.getTeacherAnnouncements(courseId)
        : await api.getStudentAnnouncements(courseId);
      setAnnouncements(prev => ({ ...prev, [courseId]: data }));
    } catch { /* ignore */ }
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

  // ponytail: old handleCreateCourse removed, handleCreateCourseFull is the active one
  const handleCreateCourseFull = async () => {
    if (!newSection.trim() || !newCatalogId || !newSemesterId) {
      setCreateError('Section, Catalog entry, and Semester are required.');
      return;
    }
    setCreateError('');
    try {
      await api.createCourseBody({
        section_number: newSection.trim(),
        max_capacity: parseInt(newCapacity) || 40,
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

  const isFaculty = user?.role === 'faculty';
  const isStudent = user?.role === 'student';

  return (
    <div className="min-h-screen bg-[#121212] text-white">
      {/* Top nav */}
      <header className="flex items-center justify-between px-6 py-3 bg-[#1e1e1e] border-b border-gray-800">
        <div>
          <h1 className="text-2xl font-bold text-[#aa3bff]">Ace 2.0 Dashboard</h1>
          <p className="text-gray-500 text-sm">
            {user?.displayName} · {user?.role} · Tenant: {user?.tenantId?.slice(0, 8)}...
          </p>
        </div>
        <div className="flex items-center gap-3">
          {credits && (
            <span className="text-xs text-gray-400">
              Credits: <span className="text-[#aa3bff] font-semibold">{credits.remaining.toFixed(1)}</span>
              <span className="text-gray-600"> ({credits.tier})</span>
            </span>
          )}
          <button
            onClick={() => navigate('/arena')}
            className="border border-[#aa3bff]/50 bg-[#aa3bff]/10 hover:bg-[#aa3bff]/20 text-[#aa3bff] px-3 py-1.5 rounded text-xs font-semibold transition-colors"
          >
            🏆 Arena & CTF
          </button>
          <button
            onClick={() => navigate('/exams')}
            className="border border-gray-700 hover:border-[#aa3bff] px-3 py-1.5 rounded text-xs font-medium transition-colors"
          >
            Exams
          </button>
          <button
            onClick={() => navigate('/catalog')}
            className="border border-gray-700 hover:border-[#aa3bff] px-3 py-1.5 rounded text-xs font-medium transition-colors"
          >
            Catalog
          </button>
          {isStudent && (
            <button
              onClick={() => navigate('/student/progress')}
              className="border border-gray-700 hover:border-[#aa3bff] px-3 py-1.5 rounded text-xs font-medium transition-colors"
            >
              Progress
            </button>
          )}
          {isFaculty && (
            <button
              onClick={() => navigate('/teacher/progress')}
              className="border border-gray-700 hover:border-[#aa3bff] px-3 py-1.5 rounded text-xs font-medium transition-colors"
            >
              Faculty Stats
            </button>
          )}
          <button
            onClick={() => navigate('/workspace')}
            className="bg-[#aa3bff] hover:bg-[#912ee6] px-4 py-1.5 rounded text-sm font-semibold transition-colors"
          >
            Open Workspace
          </button>
          <button onClick={() => { logout(); navigate('/login'); }} className="text-gray-500 hover:text-white text-sm">
            Logout
          </button>
        </div>
      </header>

      <div className="p-6 max-w-6xl mx-auto space-y-6">
        {/* Quick stats */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4">
            <div className="text-2xl font-bold text-[#aa3bff]">{courses.length}</div>
            <div className="text-sm text-gray-400">Active Courses</div>
          </div>
          <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4">
            <div className="text-2xl font-bold text-[#aa3bff]">{submissions.length}</div>
            <div className="text-sm text-gray-400">Submissions</div>
          </div>
          <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4">
            <div className="text-2xl font-bold text-[#aa3bff]">
              {submissions.filter(s => s.status === 'graded' && s.marks_awarded != null).length}
            </div>
            <div className="text-sm text-gray-400">Graded</div>
          </div>
        </div>

        {/* Error banner */}
        {error && (
          <div className="bg-red-900/30 border border-red-700 text-red-300 px-4 py-2 rounded text-sm">
            {error}
          </div>
        )}

        {/* Courses section */}
        <div>
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-lg font-semibold">
              {isFaculty ? 'My Course Offerings' : 'My Enrolled Courses'}
            </h2>
            {isFaculty && (
              <button
                onClick={() => setShowCreateCourse(!showCreateCourse)}
                className="text-sm text-[#aa3bff] hover:underline"
              >
                + New Course
              </button>
            )}
          </div>

          {showCreateCourse && (
            <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4 mb-4">
              <h3 className="text-sm font-semibold mb-2">Create Course Offering</h3>
              {createError && <p className="text-red-400 text-xs mb-2">{createError}</p>}
              <div className="space-y-2">
                <div className="grid grid-cols-2 gap-2">
                  <select
                    value={newCatalogId}
                    onChange={(e) => setNewCatalogId(e.target.value)}
                    className="bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none"
                  >
                    <option value="">— Select Course —</option>
                    {catalogStore.catalog.map((c) => (
                      <option key={c.id} value={c.id}>{c.code} — {c.title}</option>
                    ))}
                  </select>
                  <select
                    value={newSemesterId}
                    onChange={(e) => setNewSemesterId(e.target.value)}
                    className="bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none"
                  >
                    <option value="">— Select Semester —</option>
                    {catalogStore.semesters.map((s) => (
                      <option key={s.id} value={s.id}>{s.name}</option>
                    ))}
                  </select>
                </div>
                <div className="flex gap-2">
                  <input
                    value={newSection}
                    onChange={(e) => setNewSection(e.target.value)}
                    placeholder="Section number (e.g. CS101-A)"
                    className="flex-1 bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none"
                  />
                  <input
                    value={newCapacity}
                    onChange={(e) => setNewCapacity(e.target.value)}
                    placeholder="Capacity"
                    type="number"
                    className="w-24 bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none"
                  />
                  <button onClick={handleCreateCourseFull} className="bg-[#aa3bff] px-4 rounded text-sm font-semibold">Create</button>
                </div>
              </div>
            </div>
          )}

          {loading && <div className="text-gray-500 text-sm">Loading courses...</div>}

          {!loading && courses.length === 0 && (
            <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-8 text-center">
              <p className="text-gray-500">
                {isFaculty
                  ? 'No course offerings yet. Create your first one!'
                  : 'No enrolled courses. Ask your faculty to enroll you.'}
              </p>
            </div>
          )}

          <div className="space-y-2">
            {courses.map((course) => (
              <div key={course.id} className="bg-[#1e1e1e] border border-gray-800 rounded-lg overflow-hidden">
                <button
                  onClick={() => handleToggleCourse(course.id)}
                  className="w-full flex items-center justify-between px-4 py-3 hover:bg-[#252525] transition-colors text-left"
                >
                  <div>
                    <span className="font-medium">
                      {course.course_code ? (
                        <><span className="text-[#aa3bff] font-mono text-sm">{course.course_code}</span> — {course.course_title}</>
                      ) : (
                        course.section_number
                      )}
                    </span>
                    {course.semester_name && (
                      <span className="ml-2 text-xs text-gray-500">{course.semester_name}</span>
                    )}
                    {isStudent && course.enrollment_id && (
                      <span className="ml-2 text-xs text-gray-500">Enrolled</span>
                    )}
                  </div>
                  <span className={`text-gray-500 transition-transform ${expandedCourse === course.id ? 'rotate-180' : ''}`}>
                    ▼
                  </span>
                </button>

                {expandedCourse === course.id && (
                  <div className="border-t border-gray-800 px-4 py-3 space-y-3">
                    <AssignmentsList
                      courseId={course.id}
                      assignments={assignments[course.id] || []}
                      submissions={submissions}
                      isFaculty={isFaculty}
                    />

                    {/* Announcements */}
                    <div className="border-t border-gray-800 pt-3 mt-3">
                      <div className="flex items-center justify-between mb-2">
                        <h4 className="text-xs font-semibold text-gray-400 uppercase tracking-wide">Announcements</h4>
                        {isFaculty && (
                          <button onClick={() => setShowAnnForm(showAnnForm === course.id ? null : course.id)}
                            className="text-xs text-[#aa3bff] hover:underline">
                            {showAnnForm === course.id ? 'Cancel' : '+ Post'}
                          </button>
                        )}
                      </div>

                      {showAnnForm === course.id && (
                        <div className="bg-[#252525] rounded p-2 mb-2 space-y-2">
                          <input value={annTitle} onChange={e => setAnnTitle(e.target.value)}
                            placeholder="Title" className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-2 py-1 text-xs text-white outline-none" />
                          <textarea value={annBody} onChange={e => setAnnBody(e.target.value)}
                            placeholder="Announcement text..." className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-2 py-1 text-xs text-white outline-none min-h-[50px]" />
                          <button onClick={async () => {
                            if (!annTitle.trim()) return;
                            await api.postAnnouncement(course.id, annTitle.trim(), annBody);
                            setAnnTitle(''); setAnnBody('');
                            setShowAnnForm(null);
                            loadAnnouncements(course.id);
                          }} className="bg-[#aa3bff] px-3 py-1 rounded text-xs font-semibold">Post</button>
                        </div>
                      )}

                      {(!announcements[course.id] || announcements[course.id].length === 0) ? (
                        <p className="text-gray-600 text-xs">No announcements yet.</p>
                      ) : (
                        <div className="space-y-2">
                          {announcements[course.id].map((a: any) => (
                            <div key={a.id} className="bg-[#252525] rounded p-2">
                              <div className="flex items-center justify-between">
                                <span className="text-sm font-medium">{a.title}</span>
                                <div className="flex items-center gap-2">
                                  <span className="text-xs text-gray-500">
                                    {a.created_at ? new Date(a.created_at).toLocaleDateString() : ''}
                                  </span>
                                  {isFaculty && (
                                    <button onClick={() => api.deleteAnnouncement(a.id).then(() => loadAnnouncements(course.id))}
                                      className="text-red-400 text-xs hover:underline">del</button>
                                  )}
                                </div>
                              </div>
                              {a.body && <p className="text-xs text-gray-400 mt-1">{a.body}</p>}
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>

        {/* Recent submissions */}
        {submissions.length > 0 && (
          <div>
            <h2 className="text-lg font-semibold mb-3">Recent Submissions</h2>
            <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg overflow-hidden">
              <table className="w-full text-sm">
                <thead className="bg-[#252525] text-gray-400">
                  <tr>
                    <th className="px-4 py-2 text-left">Assignment</th>
                    <th className="px-4 py-2 text-left">Language</th>
                    <th className="px-4 py-2 text-left">Status</th>
                    <th className="px-4 py-2 text-left">Score</th>
                  </tr>
                </thead>
                <tbody>
                  {submissions.slice(0, 10).map((s) => (
                    <tr key={s.submission_id} className="border-t border-gray-800 hover:bg-[#252525]">
                      <td className="px-4 py-2 text-gray-300">{s.assignment_id.slice(0, 8)}...</td>
                      <td className="px-4 py-2 text-gray-400">{s.language}</td>
                      <td className="px-4 py-2">
                        <span className={`text-xs px-2 py-0.5 rounded ${
                          s.status === 'graded' ? 'bg-green-900/40 text-green-300' :
                          s.status === 'submitted' ? 'bg-blue-900/40 text-blue-300' :
                          'bg-yellow-900/40 text-yellow-300'
                        }`}>
                          {s.status}
                        </span>
                      </td>
                      <td className="px-4 py-2 text-gray-300">
                        {s.marks_awarded != null ? `${s.tests_passed}/${s.tests_total}` : '-'}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* Quick actions */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="bg-[#1e1e1e] p-4 rounded-lg border border-gray-800">
            <h3 className="font-semibold mb-2">Workspace</h3>
            <p className="text-sm text-gray-400 mb-3">Write and execute code in the interactive IDE.</p>
            <button onClick={() => navigate('/workspace')} className="w-full bg-[#aa3bff] hover:bg-[#912ee6] py-1.5 rounded text-sm font-semibold transition-colors">
              Open
            </button>
          </div>
          {isStudent && (
            <>
              <div className="bg-[#1e1e1e] p-4 rounded-lg border border-gray-800">
                <h3 className="font-semibold mb-2">Exams</h3>
                <p className="text-sm text-gray-400 mb-3">Take or manage exams.</p>
                <button onClick={() => navigate('/exams')} className="w-full bg-[#aa3bff] hover:bg-[#912ee6] py-1.5 rounded text-sm font-semibold transition-colors">
                  View Exams
                </button>
              </div>
              <div className="bg-[#1e1e1e] p-4 rounded-lg border border-gray-800">
                <h3 className="font-semibold mb-2">Browse Courses</h3>
                <p className="text-sm text-gray-400 mb-3">Find and enroll in available courses.</p>
                <button onClick={() => navigate('/student/courses')} className="w-full bg-[#aa3bff] hover:bg-[#912ee6] py-1.5 rounded text-sm font-semibold transition-colors">
                  Browse
                </button>
              </div>
              <div className="bg-[#1e1e1e] p-4 rounded-lg border border-gray-800">
                <h3 className="font-semibold mb-2">My Grades</h3>
                <p className="text-sm text-gray-400 mb-3">View your grades across all courses.</p>
                <button onClick={() => navigate('/student/grades')} className="w-full bg-[#aa3bff] hover:bg-[#912ee6] py-1.5 rounded text-sm font-semibold transition-colors">
                  View Grades
                </button>
              </div>
              <div className="bg-[#1e1e1e] p-4 rounded-lg border border-gray-800">
                <h3 className="font-semibold mb-2">My Progress</h3>
                <p className="text-sm text-gray-400 mb-3">Track your progress across all enrolled courses.</p>
                <button onClick={() => navigate('/student/progress')} className="w-full bg-[#aa3bff] hover:bg-[#912ee6] py-1.5 rounded text-sm font-semibold transition-colors">
                  View Progress
                </button>
              </div>
            </>
          )}
          {!isStudent && (
            <div className="bg-[#1e1e1e] p-4 rounded-lg border border-gray-800">
              <h3 className="font-semibold mb-2">Exams</h3>
              <p className="text-sm text-gray-400 mb-3">Take or manage exams.</p>
              <button onClick={() => navigate('/exams')} className="w-full bg-[#aa3bff] hover:bg-[#912ee6] py-1.5 rounded text-sm font-semibold transition-colors">
                Manage Exams
              </button>
            </div>
          )}
          {isFaculty && (
            <div className="bg-[#1e1e1e] p-4 rounded-lg border border-gray-800">
              <h3 className="font-semibold mb-2">Student Progress</h3>
              <p className="text-sm text-gray-400 mb-3">Track progress across all your courses.</p>
              <button onClick={() => navigate('/teacher/progress')} className="w-full bg-[#aa3bff] hover:bg-[#912ee6] py-1.5 rounded text-sm font-semibold transition-colors">
                View Progress
              </button>
            </div>
          )}
          <div className="bg-[#1e1e1e] p-4 rounded-lg border border-gray-800">
            <h3 className="font-semibold mb-2">Course Catalog</h3>
            <p className="text-sm text-gray-400 mb-3">Browse and manage course catalog entries.</p>
            <button onClick={() => navigate('/catalog')} className="w-full bg-[#aa3bff] hover:bg-[#912ee6] py-1.5 rounded text-sm font-semibold transition-colors">
              Open Catalog
            </button>
          </div>
          <div className="bg-[#1e1e1e] p-4 rounded-lg border border-gray-800">
            <h3 className="font-semibold mb-2">Semesters</h3>
            <p className="text-sm text-gray-400 mb-3">Manage academic semesters and terms.</p>
            <button onClick={() => navigate('/admin/semesters')} className="w-full bg-gray-700 hover:bg-gray-600 py-1.5 rounded text-sm font-semibold transition-colors">
              Manage
            </button>
          </div>
          <div className="bg-[#1e1e1e] p-4 rounded-lg border border-gray-800">
            <h3 className="font-semibold mb-2">Admin Panel</h3>
            <p className="text-sm text-gray-400 mb-3">Manage credits, force-WASM, and billing.</p>
            <button onClick={() => navigate('/admin')} className="w-full bg-gray-700 hover:bg-gray-600 py-1.5 rounded text-sm font-semibold transition-colors">
              Open
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

function AssignmentsList({ courseId, assignments, submissions, isFaculty }: {
  courseId: string;
  assignments: Assignment[];
  submissions: any[];
  isFaculty?: boolean;
}) {
  const navigate = useNavigate();

  if (assignments.length === 0) {
    return (
      <div className="text-center py-2">
        <p className="text-gray-500 text-sm">No assignments yet for this course.</p>
        {isFaculty && (
          <div className="mt-2 flex items-center justify-center gap-3">
            <button onClick={() => navigate(`/teacher/courses/${courseId}`)} className="text-xs text-[#aa3bff] hover:underline">Manage Course</button>
            <button onClick={() => navigate(`/teacher/courses/${courseId}/gradebook`)} className="text-xs text-blue-400 hover:underline">View Gradebook</button>
          </div>
        )}
      </div>
    );
  }

  return (
    <div className="space-y-1">
      {isFaculty && (
        <div className="flex justify-end mb-2 gap-3">
          <button onClick={() => navigate(`/teacher/courses/${courseId}`)}
            className="text-xs text-[#aa3bff] hover:underline">
            Manage Course
          </button>
          <button onClick={() => navigate(`/teacher/courses/${courseId}/gradebook`)}
            className="text-xs text-blue-400 hover:underline">
            View Full Gradebook
          </button>
        </div>
      )}
      {assignments.map((a) => {
        const sub = submissions.find(s => s.assignment_id === a.id);
        return (
          <div key={a.id} className="flex items-center justify-between py-1.5">
            <div>
              <span className="text-sm">{a.title}</span>
              {a.due_date && (
                <span className="ml-2 text-xs text-gray-500">
                  Due: {new Date(a.due_date).toLocaleDateString()}
                </span>
              )}
              <span className="ml-2 text-xs text-gray-600">
                {a.max_marks} pts
              </span>
            </div>
            <div className="flex items-center gap-2">
              {sub ? (
                <span className={`text-xs ${
                  sub.tests_passed === sub.tests_total && sub.tests_total > 0
                    ? 'text-green-400' : 'text-yellow-400'
                }`}>
                  {sub.marks_awarded != null ? `${sub.marks_awarded}/${a.max_marks}` : 'Submitted'}
                </span>
              ) : (
                <span className="text-xs text-gray-600">Not submitted</span>
              )}
              <button
                onClick={() => navigate('/workspace')}
                className="text-xs text-[#aa3bff] hover:underline"
              >
                {sub ? 'Resubmit' : 'Solve'}
              </button>
            </div>
          </div>
        );
      })}
    </div>
  );
}
