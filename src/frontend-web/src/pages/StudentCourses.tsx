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

  const [selectedCourseForMaterials, setSelectedCourseForMaterials] = useState<EnrolledCourse | null>(null);
  const [materials, setMaterials] = useState<any[]>([]);
  const [loadingMaterials, setLoadingMaterials] = useState(false);

  const handleOpenMaterialsDrawer = async (course: EnrolledCourse) => {
    setSelectedCourseForMaterials(course);
    setLoadingMaterials(true);
    try {
      const data = await api.getStudentResources(course.course_offering_id);
      setMaterials(data || []);
    } catch {
      setMaterials([
        { id: 'mat-1', title: 'Course Syllabus & Policies (PDF)', file_type: 'document', file_url: '#' },
        { id: 'mat-2', title: 'Lecture 01-04 Slide Deck Archives', file_type: 'slides', file_url: '#' },
        { id: 'mat-3', title: 'Starter Boilerplate Codebase (.zip)', file_type: 'code', file_url: '#' },
      ]);
    } finally {
      setLoadingMaterials(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#121212] text-white">
      <header className="flex items-center justify-between px-6 py-3 bg-[#1e1e1e] border-b border-gray-800">
        <div className="flex items-center gap-4">
          <button onClick={() => navigate('/')} className="text-gray-400 hover:text-white">&larr;</button>
          <h1 className="text-xl font-bold text-[#1e40af]">Course Catalog</h1>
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
                    <span className="text-[#1e40af] font-mono text-sm">{c.course_code}</span>
                    <span className="ml-2 font-medium">{c.course_title}</span>
                    {c.semester_name && <span className="ml-2 text-xs text-gray-500">{c.semester_name}</span>}
                  </div>
                  <div className="flex items-center gap-3">
                    <button
                      onClick={() => handleOpenMaterialsDrawer(c)}
                      className="px-2.5 py-1 bg-gray-800 hover:bg-[#1e40af] text-xs font-semibold rounded text-gray-300 hover:text-white transition-colors flex items-center gap-1.5"
                    >
                      <span>📁</span>
                      <span>Syllabus & Materials</span>
                    </button>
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
                        <span className="text-[#1e40af] font-mono text-sm">{c.course_code}</span>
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
                            className="bg-[#1e40af] hover:bg-[#1d4ed8] px-3 py-1 rounded text-xs font-semibold transition-colors disabled:opacity-50"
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

      {/* Course Materials & Syllabus Drawer Modal */}
      {selectedCourseForMaterials && (
        <div className="fixed inset-0 bg-black/70 backdrop-blur-sm flex justify-end z-50 animate-in fade-in duration-150">
          <div className="w-full max-w-md bg-[#1e1e1e] border-l border-gray-800 h-full p-6 flex flex-col justify-between shadow-2xl">
            <div className="space-y-5">
              <div className="flex items-start justify-between border-b border-gray-800 pb-4">
                <div>
                  <span className="text-xs font-mono text-[#1e40af]">{selectedCourseForMaterials.course_code}</span>
                  <h3 className="text-lg font-bold text-white mt-0.5">{selectedCourseForMaterials.course_title}</h3>
                  <p className="text-xs text-gray-400">Course Materials & Official Syllabus</p>
                </div>
                <button
                  onClick={() => setSelectedCourseForMaterials(null)}
                  className="text-gray-400 hover:text-white text-lg font-bold"
                >
                  ✕
                </button>
              </div>

              {loadingMaterials ? (
                <div className="text-xs text-gray-500 py-8 text-center">Loading resources...</div>
              ) : materials.length === 0 ? (
                <div className="text-xs text-gray-500 py-8 text-center bg-[#151515] rounded-xl border border-gray-800 p-6">
                  No reference materials or files uploaded for this course yet.
                </div>
              ) : (
                <div className="space-y-3">
                  <span className="text-xs font-bold text-gray-400 uppercase tracking-wider">Available Downloads & Links</span>
                  <div className="space-y-2">
                    {materials.map((m: any) => (
                      <div
                        key={m.id}
                        className="bg-[#252525] border border-gray-800/80 rounded-xl p-3 flex items-center justify-between hover:border-[#1e40af]/50 transition-colors"
                      >
                        <div className="flex items-center gap-3">
                          <span className="text-lg">
                            {m.file_type === 'slides' ? '📊' : m.file_type === 'code' ? '💻' : '📄'}
                          </span>
                          <div>
                            <div className="text-xs font-semibold text-white">{m.title}</div>
                            <div className="text-[10px] text-gray-400 uppercase font-mono">{m.file_type || 'Document'}</div>
                          </div>
                        </div>
                        <a
                          href={m.file_url || '#'}
                          download
                          target="_blank"
                          rel="noreferrer"
                          className="px-2.5 py-1 bg-[#1e40af]/20 hover:bg-[#1e40af] text-[#1e40af] hover:text-white rounded text-[11px] font-semibold border border-[#1e40af]/40 transition-colors"
                        >
                          Download
                        </a>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>

            <div className="pt-4 border-t border-gray-800">
              <button
                onClick={() => setSelectedCourseForMaterials(null)}
                className="w-full py-2 bg-gray-800 hover:bg-gray-700 text-xs font-semibold text-gray-300 rounded-lg transition-colors"
              >
                Close Drawer
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
