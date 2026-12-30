import React, { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { api } from '../services/api';

interface StudentGrade {
  student_id: string;
  student_name: string;
  email: string;
  total_assignments: number;
  submitted_count: number;
  marks_awarded: number;
  marks_possible: number;
  average_pct: number;
  latest_submission: string | null;
  submissions: {
    id?: string;
    submission_id?: string;
    assignment_title: string;
    marks_awarded: number | null;
    max_marks: number;
    status: string;
    submitted_at: string | null;
    execution_time_ms?: number;
    memory_usage_kb?: number;
    exit_code?: number;
    feedback?: string;
  }[];
}

interface GradebookData {
  course_id: string;
  total_students: number;
  students: StudentGrade[];
}

interface AnalyticsData {
  average_score_pct: number;
  pass_rate_pct: number;
  late_submissions: number;
  grade_distribution: Record<string, number>;
}

export const GradebookPage: React.FC = () => {
  const { courseId } = useParams<{ courseId: string }>();
  const navigate = useNavigate();
  const [gradebook, setGradebook] = useState<GradebookData | null>(null);
  const [analytics, setAnalytics] = useState<AnalyticsData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [expandedStudent, setExpandedStudent] = useState<string | null>(null);

  // Manual Grade Override Modal State
  const [overrideModal, setOverrideModal] = useState<{
    isOpen: boolean;
    studentId: string;
    studentName: string;
    submissionId: string;
    assignmentTitle: string;
    currentMarks: number;
    maxMarks: number;
    feedback: string;
  }>({
    isOpen: false,
    studentId: '',
    studentName: '',
    submissionId: '',
    assignmentTitle: '',
    currentMarks: 0,
    maxMarks: 100,
    feedback: '',
  });
  const [overrideSaving, setOverrideSaving] = useState(false);
  const [overrideStatus, setOverrideStatus] = useState<string | null>(null);

  const fetchGradebookData = () => {
    if (!courseId) return;
    setLoading(true);
    Promise.all([
      api.getGradebook(courseId),
      api.getCourseAnalytics(courseId),
    ]).then(([g, a]) => {
      setGradebook(g);
      setAnalytics(a);
    }).catch((err: any) => {
      setError(err.message);
    }).finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchGradebookData();
  }, [courseId]);

  const handleOpenOverride = (
    student: StudentGrade,
    sub: StudentGrade['submissions'][0]
  ) => {
    setOverrideModal({
      isOpen: true,
      studentId: student.student_id,
      studentName: student.student_name,
      submissionId: sub.id || sub.submission_id || '',
      assignmentTitle: sub.assignment_title,
      currentMarks: sub.marks_awarded ?? 0,
      maxMarks: sub.max_marks || 100,
      feedback: sub.feedback || '',
    });
    setOverrideStatus(null);
  };

  const handleSaveOverride = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!overrideModal.submissionId) {
      setOverrideStatus('Submission ID is missing.');
      return;
    }

    setOverrideSaving(true);
    try {
      await api.gradeSubmission(
        overrideModal.submissionId,
        Number(overrideModal.currentMarks),
        overrideModal.feedback
      );

      // Optimistically update local gradebook state
      setGradebook(prev => {
        if (!prev) return prev;
        const nextStudents = prev.students.map(s => {
          if (s.student_id !== overrideModal.studentId) return s;
          const nextSubs = s.submissions.map(sub => {
            if ((sub.id || sub.submission_id) === overrideModal.submissionId) {
              return {
                ...sub,
                marks_awarded: Number(overrideModal.currentMarks),
                feedback: overrideModal.feedback,
                status: 'graded',
              };
            }
            return sub;
          });
          const totalAwarded = nextSubs.reduce((acc, curr) => acc + (curr.marks_awarded || 0), 0);
          const avgPct = s.marks_possible > 0 ? Math.round((totalAwarded / s.marks_possible) * 100) : 0;
          return {
            ...s,
            marks_awarded: totalAwarded,
            average_pct: avgPct,
            submissions: nextSubs,
          };
        });
        return { ...prev, students: nextStudents };
      });

      setOverrideStatus('Grade overridden successfully!');
      setTimeout(() => {
        setOverrideModal(m => ({ ...m, isOpen: false }));
        setOverrideStatus(null);
      }, 700);
    } catch (err: any) {
      setOverrideStatus(`Error: ${err?.message || 'Failed to override grade.'}`);
    } finally {
      setOverrideSaving(false);
    }
  };

  if (loading) return <div className="min-h-screen bg-[#121212] text-white p-6"><p className="text-gray-500">Loading gradebook...</p></div>;
  if (error) return <div className="min-h-screen bg-[#121212] text-white p-6"><div className="bg-red-900/30 border border-red-700 text-red-300 px-4 py-2 rounded text-sm">{error}</div></div>;
  if (!gradebook) return null;

  const dist = analytics?.grade_distribution || {};
  const totalGrades = Object.values(dist).reduce((a: number, b: number) => a + b, 0);

  return (
    <div className="min-h-screen bg-[#121212] text-white">
      <header className="flex items-center justify-between px-6 py-3 bg-[#1e1e1e] border-b border-gray-800">
        <div className="flex items-center gap-4">
          <button onClick={() => navigate('/')} className="text-gray-400 hover:text-white">&larr; Dashboard</button>
          <h1 className="text-xl font-bold text-[#1e40af]">Gradebook</h1>
          <span className="text-sm text-gray-500">{gradebook.total_students} students</span>
        </div>
      </header>

      <div className="p-6 max-w-6xl mx-auto space-y-6">
        {/* Analytics cards */}
        {analytics && (
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4">
              <div className="text-2xl font-bold text-[#1e40af]">{analytics.average_score_pct}%</div>
              <div className="text-sm text-gray-400">Average Score</div>
            </div>
            <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4">
              <div className="text-2xl font-bold text-green-400">{analytics.pass_rate_pct}%</div>
              <div className="text-sm text-gray-400">Pass Rate (≥60%)</div>
            </div>
            <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4">
              <div className="text-2xl font-bold text-yellow-400">{analytics.late_submissions}</div>
              <div className="text-sm text-gray-400">Late Submissions</div>
            </div>
            <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4">
              <div className="text-2xl font-bold text-blue-400">{gradebook.total_students}</div>
              <div className="text-sm text-gray-400">Enrolled Students</div>
            </div>
          </div>
        )}

        {/* Grade distribution bar */}
        {analytics && totalGrades > 0 && (
          <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4">
            <h3 className="text-sm font-semibold mb-3">Grade Distribution</h3>
            <div className="flex h-6 rounded overflow-hidden text-xs font-medium">
              {Object.entries(dist).map(([label, count]) => {
                const pct = (count as number) / totalGrades * 100;
                if (pct === 0) return null;
                const colors: Record<string, string> = {
                  "A (90-100)": "bg-green-600",
                  "B (80-89)": "bg-blue-600",
                  "C (70-79)": "bg-yellow-600",
                  "D (60-69)": "bg-orange-600",
                  "F (<60)": "bg-red-600",
                };
                return (
                  <div key={label} className={`${colors[label] || 'bg-gray-600'}`} style={{ width: `${pct}%` }}
                    title={`${label}: ${count} students`} />
                );
              })}
            </div>
            <div className="flex flex-wrap gap-3 mt-2 text-xs text-gray-400">
              {Object.entries(dist).map(([label, count]) => (
                <span key={label}>{label}: {count as number}</span>
              ))}
            </div>
          </div>
        )}

        {/* Students table */}
        <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-[#252525] text-gray-400">
              <tr>
                <th className="px-4 py-2 text-left">Student</th>
                <th className="px-4 py-2 text-center">Submitted</th>
                <th className="px-4 py-2 text-center">Score</th>
                <th className="px-4 py-2 text-center">Avg %</th>
                <th className="px-4 py-2 text-right">Latest</th>
              </tr>
            </thead>
            <tbody>
              {gradebook.students.map((s) => (
                <React.Fragment key={s.student_id}>
                  <tr
                    className="border-t border-gray-800 hover:bg-[#252525] cursor-pointer"
                    onClick={() => setExpandedStudent(expandedStudent === s.student_id ? null : s.student_id)}
                  >
                    <td className="px-4 py-3">
                      <div className="font-medium">{s.student_name}</div>
                      <div className="text-xs text-gray-500">{s.email}</div>
                    </td>
                    <td className="px-4 py-3 text-center text-gray-400">{s.submitted_count}/{s.total_assignments}</td>
                    <td className="px-4 py-3 text-center">{s.marks_awarded}/{s.marks_possible}</td>
                    <td className="px-4 py-3 text-center">
                      <span className={`font-semibold ${s.average_pct >= 60 ? 'text-green-400' : 'text-red-400'}`}>
                        {s.average_pct}%
                      </span>
                    </td>
                    <td className="px-4 py-3 text-right text-xs text-gray-500">
                      {s.latest_submission ? new Date(s.latest_submission).toLocaleDateString() : '-'}
                    </td>
                  </tr>
                  {expandedStudent === s.student_id && (
                    <tr key={`${s.student_id}-detail`}>
                      <td colSpan={5} className="px-4 py-2 bg-[#1a1a1a]">
                        <div className="space-y-1">
                          {s.submissions.length === 0 && <p className="text-gray-500 text-xs">No submissions yet.</p>}
                          {s.submissions.map((sub, i) => (
                            <div key={i} className="flex items-center justify-between py-2 text-xs border-b border-gray-800 last:border-0">
                              <div className="flex flex-col">
                                <span className="text-gray-200 font-medium">{sub.assignment_title}</span>
                                {sub.feedback && (
                                  <span className="text-gray-500 text-[11px] italic">Feedback: {sub.feedback}</span>
                                )}
                              </div>
                              <div className="flex items-center gap-3">
                                <span className={sub.status === 'graded' ? 'text-green-400 font-mono' : 'text-yellow-400 font-mono'}>
                                  {sub.marks_awarded != null ? `${sub.marks_awarded}/${sub.max_marks}` : sub.status}
                                </span>
                                <span className="text-gray-600">{sub.submitted_at ? new Date(sub.submitted_at).toLocaleDateString() : ''}</span>
                                {sub.execution_time_ms != null && (
                                  <span className="text-gray-600">{sub.execution_time_ms}ms</span>
                                )}
                                {sub.memory_usage_kb != null && sub.memory_usage_kb > 0 && (
                                  <span className="text-gray-600">{sub.memory_usage_kb}KB</span>
                                )}

                                {/* Manual Grade Override Button */}
                                <button
                                  onClick={(e) => {
                                    e.stopPropagation();
                                    handleOpenOverride(s, sub);
                                  }}
                                  className="px-2.5 py-1 bg-[#2a2a2a] hover:bg-[#1e40af] text-gray-300 hover:text-white rounded border border-gray-700 text-[11px] font-semibold transition-colors"
                                >
                                  Override Grade
                                </button>
                              </div>
                            </div>
                          ))}
                        </div>
                      </td>
                    </tr>
                  )}
                </React.Fragment>
              ))}
            </tbody>
          </table>

          {gradebook.students.length === 0 && (
            <div className="p-8 text-center text-gray-500">No enrolled students found.</div>
          )}
        </div>
      </div>

      {/* Manual Grade Override Modal */}
      {overrideModal.isOpen && (
        <div className="fixed inset-0 bg-black/70 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <div className="bg-[#1e1e1e] border border-gray-800 rounded-xl p-6 w-full max-w-md shadow-2xl space-y-4">
            <div className="flex items-start justify-between border-b border-gray-800 pb-3">
              <div>
                <h3 className="font-bold text-base text-white">Manual Grade Override</h3>
                <p className="text-xs text-gray-400 mt-0.5">
                  {overrideModal.studentName} · {overrideModal.assignmentTitle}
                </p>
              </div>
              <button
                onClick={() => setOverrideModal(m => ({ ...m, isOpen: false }))}
                className="text-gray-400 hover:text-white text-lg font-bold"
              >
                ✕
              </button>
            </div>

            <form onSubmit={handleSaveOverride} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-gray-300 mb-1">
                  Marks Awarded (Max: {overrideModal.maxMarks})
                </label>
                <input
                  type="number"
                  min="0"
                  max={overrideModal.maxMarks}
                  value={overrideModal.currentMarks}
                  onChange={e => setOverrideModal(m => ({ ...m, currentMarks: Number(e.target.value) }))}
                  className="w-full bg-[#121212] border border-gray-700 rounded-lg px-3 py-2 text-sm text-white font-mono outline-none focus:border-[#1e40af]"
                  required
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-gray-300 mb-1">
                  Written Feedback / Justification
                </label>
                <textarea
                  value={overrideModal.feedback}
                  onChange={e => setOverrideModal(m => ({ ...m, feedback: e.target.value }))}
                  placeholder="Provide feedback for the student or grading reason..."
                  rows={3}
                  className="w-full bg-[#121212] border border-gray-700 rounded-lg px-3 py-2 text-xs text-white outline-none focus:border-[#1e40af]"
                />
              </div>

              {overrideStatus && (
                <div className={`text-xs px-3 py-2 rounded border ${
                  overrideStatus.includes('Error')
                    ? 'bg-red-900/30 border-red-700 text-red-300'
                    : 'bg-emerald-900/30 border-emerald-700 text-emerald-300'
                }`}>
                  {overrideStatus}
                </div>
              )}

              <div className="flex justify-end gap-2 pt-2 border-t border-gray-800">
                <button
                  type="button"
                  onClick={() => setOverrideModal(m => ({ ...m, isOpen: false }))}
                  className="px-4 py-2 rounded-lg bg-gray-800 hover:bg-gray-700 text-xs font-medium text-gray-300"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={overrideSaving}
                  className="px-4 py-2 rounded-lg bg-[#1e40af] hover:bg-[#1d4ed8] disabled:opacity-50 text-xs font-semibold text-white shadow-md"
                >
                  {overrideSaving ? 'Saving...' : 'Save Override'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
