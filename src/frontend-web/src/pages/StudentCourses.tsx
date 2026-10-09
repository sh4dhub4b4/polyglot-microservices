import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../services/api';

interface CourseOffering {
  id: string;
  section_number: string;
  max_capacity: number;
  faculty_id: string;
  course_code: string;
  course_title: string;
  semester_name: string;
  enrolled_count: number;
}

interface EnrolledCourse {
  enrollment_id: string;
  course_offering_id: string;
  course_code: string;
  course_title: string;
  semester_name: string;
}

export const StudentCourses: React.FC = () => {
  const navigate = useNavigate();
  const [available, setAvailable] = useState<CourseOffering[]>([]);
  const [enrolled, setEnrolled] = useState<EnrolledCourse[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [enrolling, setEnrolling] = useState<string | null>(null);

  const loadData = async () => {
    setLoading(true);
    setError('');
    try {
      const [courses, myCourses] = await Promise.all([
        api.getTeacherCourses().catch(() => []),
        api.getStudentCourses().catch(() => []),
      ]);
      const availableCourses: CourseOffering[] = [];
      for (const c of courses) {
        try {
          const roster = await api.getCourseRoster(c.id).catch(() => ({ total: 0 }));
          availableCourses.push({
            id: c.id,
            section_number: c.section_number,
            max_capacity: c.max_capacity,
            faculty_id: c.faculty_id,
            course_code: c.course_code,
            course_title: c.course_title,
            semester_name: c.semester_name,
            enrolled_count: roster.total,
          });
        } catch {
          availableCourses.push({
            id: c.id,
            section_number: c.section_number,
            max_capacity: c.max_capacity,
            faculty_id: c.faculty_id,
            course_code: c.course_code,
            course_title: c.course_title,
            semester_name: c.semester_name,
            enrolled_count: 0,
          });
        }
      }
      setAvailable(availableCourses);
      setEnrolled(myCourses);
    } catch (err: any) {
      setError(err.message);
    }
    setLoading(false);
  };

  useEffect(() => { loadData(); }, []);

  const handleEnroll = async (courseId: string) => {
    setEnrolling(courseId);
    try {
      await api.enrollInCourse(courseId);
      await loadData();
    } catch (err: any) {
      setError(err.message);
    }
    setEnrolling(null);
  };

  const handleDrop = async (enrollmentId: string) => {
    if (!confirm('Drop this course?')) return;
    try {
      await api.dropEnrollment(enrollmentId);
      await loadData();
    } catch (err: any) {
      setError(err.message);
    }
  };

  const enrolledIds = new Set(enrolled.map(c => c.course_offering_id));

  return (
    <div className="min-h-screen bg-[#121212] text-white">
      <header className="flex items-center justify-between px-6 py-3 bg-[#1e1e1e] border-b border-gray-800">
        <div className="flex items-center gap-4">
          <button onClick={() => navigate('/')} className="text-gray-400 hover:text-white">&larr;</button>
          <h1 className="text-xl font-bold text-[#aa3bff]">Course Catalog</h1>
        </div>
      </header>

      <div className="p-6 max-w-5xl mx-auto space-y-6">
        {error && (
          <div className="bg-red-900/30 border border-red-700 text-red-300 px-4 py-2 rounded text-sm">{error}</div>
        )}

        {loading && <div className="text-gray-500 text-sm">Loading courses...</div>}

        {/* My Enrolled Courses */}
        {!loading && enrolled.length > 0 && (
          <div>
            <h2 className="text-sm font-semibold text-gray-400 uppercase tracking-wide mb-3">My Courses</h2>
            <div className="space-y-2">
              {enrolled.map((c) => (
                <div key={c.course_offering_id} className="bg-[#1e1e1e] border border-gray-800 rounded-lg px-4 py-3 flex items-center justify-between">
                  <div>
                    <span className="text-[#aa3bff] font-mono text-sm">{c.course_code}</span>
                    <span className="ml-2 font-medium">{c.course_title}</span>
                    {c.semester_name && <span className="ml-2 text-xs text-gray-500">{c.semester_name}</span>}
                  </div>
                  <div className="flex items-center gap-3">
                    <span className="text-xs text-green-400">Enrolled</span>
                    <button onClick={() => handleDrop(c.enrollment_id)} className="text-xs text-red-400 hover:underline">Drop</button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Available Courses */}
        {!loading && (
          <div>
            <h2 className="text-sm font-semibold text-gray-400 uppercase tracking-wide mb-3">Available Courses</h2>
            {available.length === 0 ? (
              <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-8 text-center">
                <p className="text-gray-500">No courses available. Ask your faculty to create course offerings.</p>
              </div>
            ) : (
              <div className="space-y-2">
                {available.map((c) => {
                  const isEnrolled = enrolledIds.has(c.id);
                  const isFull = c.enrolled_count >= c.max_capacity;
                  return (
                    <div key={c.id} className="bg-[#1e1e1e] border border-gray-800 rounded-lg px-4 py-3 flex items-center justify-between">
                      <div>
                        <span className="text-[#aa3bff] font-mono text-sm">{c.course_code}</span>
                        <span className="ml-2 font-medium">{c.course_title}</span>
                        {c.semester_name && <span className="ml-2 text-xs text-gray-500">{c.semester_name}</span>}
                        <span className="ml-2 text-xs text-gray-600">
                          {c.enrolled_count}/{c.max_capacity} seats
                        </span>
                      </div>
                      <div>
                        {isEnrolled ? (
                          <span className="text-xs text-green-400">Enrolled</span>
                        ) : isFull ? (
                          <span className="text-xs text-gray-500">Full</span>
                        ) : (
                          <button
                            onClick={() => handleEnroll(c.id)}
                            disabled={enrolling === c.id}
                            className="bg-[#aa3bff] hover:bg-[#912ee6] px-3 py-1 rounded text-xs font-semibold transition-colors disabled:opacity-50"
                          >
                            {enrolling === c.id ? 'Joining...' : 'Enroll'}
                          </button>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};
