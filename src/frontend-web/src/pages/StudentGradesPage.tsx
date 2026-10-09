import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../services/api';

interface CourseGrade {
  course_offering_id: string;
  course_code: string;
  course_title: string;
  semester_name: string;
  enrollment_status: string;
  total_assignments: number;
  submitted_count: number;
  marks_earned: number;
  marks_possible: number;
  average_pct: number;
}

export const StudentGradesPage: React.FC = () => {
  const navigate = useNavigate();
  const [courses, setCourses] = useState<CourseGrade[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    api.getStudentGrades()
      .then((data) => setCourses(data.courses || []))
      .catch((err: any) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  const totalCourses = courses.length;
  const activeCourses = courses.filter(c => c.enrollment_status === 'active');
  const avgGrade = activeCourses.length > 0
    ? Math.round(activeCourses.reduce((sum, c) => sum + c.average_pct, 0) / activeCourses.length)
    : 0;
  const totalSubmissions = courses.reduce((sum, c) => sum + c.submitted_count, 0);

  if (loading) return <div className="min-h-screen bg-[#121212] text-white p-6"><p className="text-gray-500">Loading grades...</p></div>;

  return (
    <div className="min-h-screen bg-[#121212] text-white">
      <header className="flex items-center justify-between px-6 py-3 bg-[#1e1e1e] border-b border-gray-800">
        <div className="flex items-center gap-4">
          <button onClick={() => navigate('/')} className="text-gray-400 hover:text-white">&larr;</button>
          <h1 className="text-xl font-bold text-[#aa3bff]">My Grades</h1>
        </div>
      </header>

      <div className="p-6 max-w-4xl mx-auto space-y-6">
        {error && <div className="bg-red-900/30 border border-red-700 text-red-300 px-4 py-2 rounded text-sm">{error}</div>}

        {/* Summary cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4">
            <div className="text-2xl font-bold text-[#aa3bff]">{totalCourses}</div>
            <div className="text-sm text-gray-400">Total Courses</div>
          </div>
          <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4">
            <div className="text-2xl font-bold text-green-400">{avgGrade}%</div>
            <div className="text-sm text-gray-400">Average Grade</div>
          </div>
          <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4">
            <div className="text-2xl font-bold text-blue-400">{totalSubmissions}</div>
            <div className="text-sm text-gray-400">Total Submissions</div>
          </div>
          <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4">
            <div className="text-2xl font-bold text-yellow-400">{activeCourses.length}</div>
            <div className="text-sm text-gray-400">Active Enrollments</div>
          </div>
        </div>

        {/* Course grades table */}
        <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-[#252525] text-gray-400">
              <tr>
                <th className="px-4 py-2 text-left">Course</th>
                <th className="px-4 py-2 text-left">Semester</th>
                <th className="px-4 py-2 text-center">Submitted</th>
                <th className="px-4 py-2 text-center">Score</th>
                <th className="px-4 py-2 text-center">Grade</th>
              </tr>
            </thead>
            <tbody>
              {courses.map((c) => (
                <tr key={c.course_offering_id} className="border-t border-gray-800 hover:bg-[#252525]">
                  <td className="px-4 py-3">
                    <span className="text-[#aa3bff] font-mono text-sm">{c.course_code}</span>
                    <span className="ml-2 font-medium">{c.course_title}</span>
                  </td>
                  <td className="px-4 py-3 text-gray-400">{c.semester_name || '-'}</td>
                  <td className="px-4 py-3 text-center text-gray-400">{c.submitted_count}/{c.total_assignments}</td>
                  <td className="px-4 py-3 text-center">{c.marks_earned}/{c.marks_possible}</td>
                  <td className="px-4 py-3 text-center">
                    <span className={`font-semibold ${c.average_pct >= 60 ? 'text-green-400' : 'text-red-400'}`}>
                      {c.average_pct}%
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>

          {courses.length === 0 && (
            <div className="p-8 text-center text-gray-500">No courses found. Enroll in courses to see your grades.</div>
          )}
        </div>
      </div>
    </div>
  );
};
