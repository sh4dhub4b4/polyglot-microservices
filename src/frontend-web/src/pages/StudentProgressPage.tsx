import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../services/api';

interface CourseProgress {
  course_offering_id: string;
  course_code: string;
  course_title: string;
  total_modules: number;
  total_assignments: number;
  assignments_submitted: number;
  completion_pct: number;
}

export const StudentProgressPage: React.FC = () => {
  const navigate = useNavigate();
  const [courses, setCourses] = useState<CourseProgress[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    api.getStudentProgress()
      .then((data) => setCourses(data.courses || []))
      .catch((err: any) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  const totalCourses = courses.length;
  const avgCompletion = totalCourses > 0
    ? Math.round(courses.reduce((sum, c) => sum + c.completion_pct, 0) / totalCourses)
    : 0;
  const totalSubmitted = courses.reduce((sum, c) => sum + c.assignments_submitted, 0);
  const totalAssignments = courses.reduce((sum, c) => sum + c.total_assignments, 0);

  if (loading) return <div className="min-h-screen bg-[#121212] text-white p-6"><p className="text-gray-500">Loading progress...</p></div>;

  return (
    <div className="min-h-screen bg-[#121212] text-white">
      <header className="flex items-center justify-between px-6 py-3 bg-[#1e1e1e] border-b border-gray-800">
        <div className="flex items-center gap-4">
          <button onClick={() => navigate('/')} className="text-gray-400 hover:text-white">&larr;</button>
          <h1 className="text-xl font-bold text-[#aa3bff]">My Progress</h1>
        </div>
      </header>

      <div className="p-6 max-w-4xl mx-auto space-y-6">
        {error && <div className="bg-red-900/30 border border-red-700 text-red-300 px-4 py-2 rounded text-sm">{error}</div>}

        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4">
            <div className="text-2xl font-bold text-[#aa3bff]">{totalCourses}</div>
            <div className="text-sm text-gray-400">Enrolled Courses</div>
          </div>
          <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4">
            <div className="text-2xl font-bold text-green-400">{avgCompletion}%</div>
            <div className="text-sm text-gray-400">Average Completion</div>
          </div>
          <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4">
            <div className="text-2xl font-bold text-blue-400">{totalSubmitted}</div>
            <div className="text-sm text-gray-400">Submitted</div>
          </div>
          <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4">
            <div className="text-2xl font-bold text-yellow-400">{totalAssignments - totalSubmitted}</div>
            <div className="text-sm text-gray-400">Remaining</div>
          </div>
        </div>

        <div className="space-y-3">
          {courses.map((c) => (
            <div key={c.course_offering_id} className="bg-[#1e1e1e] border border-gray-800 rounded-lg px-4 py-4">
              <div className="flex items-center justify-between mb-3">
                <div>
                  <span className="text-[#aa3bff] font-mono text-sm">{c.course_code}</span>
                  <span className="ml-2 font-medium">{c.course_title}</span>
                </div>
                <span className={`font-semibold text-sm ${c.completion_pct >= 75 ? 'text-green-400' : c.completion_pct >= 50 ? 'text-yellow-400' : 'text-red-400'}`}>
                  {c.completion_pct}%
                </span>
              </div>
              <div className="w-full bg-[#2d2d2d] rounded-full h-2">
                <div
                  className={`h-2 rounded-full transition-all ${c.completion_pct >= 75 ? 'bg-green-500' : c.completion_pct >= 50 ? 'bg-yellow-500' : 'bg-red-500'}`}
                  style={{ width: `${Math.min(c.completion_pct, 100)}%` }}
                />
              </div>
              <div className="flex items-center justify-between mt-2 text-xs text-gray-500">
                <span>{c.assignments_submitted}/{c.total_assignments} assignments submitted</span>
                <span>{c.total_modules} modules</span>
              </div>
            </div>
          ))}
          {courses.length === 0 && (
            <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-8 text-center text-gray-500">
              No courses enrolled. Visit the course catalog to enroll.
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
