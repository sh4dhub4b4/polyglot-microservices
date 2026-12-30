import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../services/api';

interface CourseOverview {
  course_id: string;
  course_code: string;
  course_title: string;
  total_students: number;
  total_assignments: number;
  avg_completion_pct: number;
}

interface StudentProgress {
  student_id: string;
  student_name: string;
  email: string;
  assignments_submitted: number;
  total_assignments: number;
  marks_earned: number;
  completion_pct: number;
  at_risk: boolean;
}

export const FacultyProgressPage: React.FC = () => {
  const navigate = useNavigate();
  const [courses, setCourses] = useState<CourseOverview[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [expandedCourse, setExpandedCourse] = useState<string | null>(null);
  const [students, setStudents] = useState<StudentProgress[]>([]);
  const [loadingStudents, setLoadingStudents] = useState(false);

  useEffect(() => {
    api.getFacultyProgressOverview()
      .then((data) => setCourses(data))
      .catch((err: any) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  const handleExpand = async (courseId: string) => {
    if (expandedCourse === courseId) {
      setExpandedCourse(null);
      return;
    }
    setExpandedCourse(courseId);
    setLoadingStudents(true);
    try {
      const data = await api.getCourseProgress(courseId);
      setStudents(data.students || []);
    } catch { /* */ }
    setLoadingStudents(false);
  };

  const totalStudents = courses.reduce((sum, c) => sum + c.total_students, 0);
  const avgCompletion = courses.length > 0
    ? Math.round(courses.reduce((sum, c) => sum + c.avg_completion_pct, 0) / courses.length)
    : 0;

  if (loading) return <div className="min-h-screen bg-[#121212] text-white p-6"><p className="text-gray-500">Loading progress...</p></div>;

  return (
    <div className="min-h-screen bg-[#121212] text-white">
      <header className="flex items-center justify-between px-6 py-3 bg-[#1e1e1e] border-b border-gray-800">
        <div className="flex items-center gap-4">
          <button onClick={() => navigate('/')} className="text-gray-400 hover:text-white">&larr;</button>
          <h1 className="text-xl font-bold text-[#1e40af]">Faculty Progress Overview</h1>
        </div>
      </header>

      <div className="p-6 max-w-5xl mx-auto space-y-6">
        {error && <div className="bg-red-900/30 border border-red-700 text-red-300 px-4 py-2 rounded text-sm">{error}</div>}

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4">
            <div className="text-2xl font-bold text-[#1e40af]">{courses.length}</div>
            <div className="text-sm text-gray-400">Active Courses</div>
          </div>
          <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4">
            <div className="text-2xl font-bold text-blue-400">{totalStudents}</div>
            <div className="text-sm text-gray-400">Total Students</div>
          </div>
          <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4">
            <div className="text-2xl font-bold text-green-400">{avgCompletion}%</div>
            <div className="text-sm text-gray-400">Avg Completion</div>
          </div>
        </div>

        <div className="space-y-3">
          {courses.map((c) => (
            <div key={c.course_id} className="bg-[#1e1e1e] border border-gray-800 rounded-lg overflow-hidden">
              <button
                onClick={() => handleExpand(c.course_id)}
                className="w-full flex items-center justify-between px-4 py-3 hover:bg-[#252525] transition-colors text-left"
              >
                <div className="flex items-center gap-4 flex-1">
                  <div>
                    <span className="text-[#1e40af] font-mono text-sm">{c.course_code}</span>
                    <span className="ml-2 font-medium">{c.course_title}</span>
                  </div>
                  <span className="text-xs text-gray-500">{c.total_students} students</span>
                </div>
                <div className="flex items-center gap-4">
                  <span className={`font-semibold text-sm ${c.avg_completion_pct >= 60 ? 'text-green-400' : 'text-yellow-400'}`}>
                    {c.avg_completion_pct}%
                  </span>
                  <span className={`text-gray-500 transition-transform ${expandedCourse === c.course_id ? 'rotate-180' : ''}`}>▼</span>
                </div>
              </button>

              {expandedCourse === c.course_id && (
                <div className="border-t border-gray-800 px-4 py-3">
                  {loadingStudents ? (
                    <p className="text-gray-500 text-sm">Loading students...</p>
                  ) : students.length === 0 ? (
                    <p className="text-gray-500 text-sm">No students enrolled.</p>
                  ) : (
                    <table className="w-full text-sm">
                      <thead className="text-gray-400">
                        <tr>
                          <th className="px-2 py-1 text-left">Student</th>
                          <th className="px-2 py-1 text-center">Submitted</th>
                          <th className="px-2 py-1 text-center">Marks</th>
                          <th className="px-2 py-1 text-center">Progress</th>
                        </tr>
                      </thead>
                      <tbody>
                        {students.map((s) => (
                          <tr key={s.student_id} className={`border-t border-gray-800 ${s.at_risk ? 'bg-red-900/10' : ''}`}>
                            <td className="px-2 py-2">
                              <span className={s.at_risk ? 'text-red-400' : ''}>{s.student_name}</span>
                              {s.at_risk && <span className="ml-2 text-xs text-red-400 font-semibold">AT RISK</span>}
                            </td>
                            <td className="px-2 py-2 text-center text-gray-400">{s.assignments_submitted}/{s.total_assignments}</td>
                            <td className="px-2 py-2 text-center text-gray-400">{s.marks_earned}</td>
                            <td className="px-2 py-2">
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
                  )}
                </div>
              )}
            </div>
          ))}
          {courses.length === 0 && (
            <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-8 text-center text-gray-500">
              No courses found. Create a course offering to track progress.
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
