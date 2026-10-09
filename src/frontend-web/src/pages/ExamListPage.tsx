import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import { api } from '../services/api';

const STATUS_COLORS: Record<string, string> = {
  draft: 'bg-gray-700 text-gray-300',
  published: 'bg-green-900/40 text-green-300',
  scheduled: 'bg-blue-900/40 text-blue-300',
  active: 'bg-yellow-900/40 text-yellow-300',
  completed: 'bg-purple-900/40 text-purple-300',
};

export const ExamListPage: React.FC = () => {
  const navigate = useNavigate();
  const { user } = useAuthStore();
  const isFaculty = user?.role === 'faculty';
  const isStudent = user?.role === 'student';
  const [exams, setExams] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadExams();
  }, []);

  const loadExams = async () => {
    setLoading(true);
    try {
      const data = isFaculty ? await api.getTeacherExams() : await api.getStudentExams();
      setExams(data);
    } catch { /* ignore */ }
    setLoading(false);
  };

  const handleStart = async (examId: string) => {
    try {
      await api.startExam(examId);
      navigate(`/student/exams/${examId}/take`);
    } catch (err: any) {
      alert(err.message);
    }
  };

  return (
    <div className="min-h-screen bg-[#121212] text-white">
      <header className="flex items-center justify-between px-6 py-3 bg-[#1e1e1e] border-b border-gray-800">
        <div className="flex items-center gap-4">
          <button onClick={() => navigate('/')} className="text-gray-400 hover:text-white text-sm">
            ← Dashboard
          </button>
          <h1 className="text-xl font-bold text-[#aa3bff]">Exams</h1>
        </div>
        {isFaculty && (
          <button
            onClick={() => navigate('/teacher/exams/new')}
            className="bg-[#aa3bff] hover:bg-[#912ee6] px-4 py-1.5 rounded text-sm font-semibold transition-colors"
          >
            + New Exam
          </button>
        )}
      </header>

      <div className="p-6 max-w-4xl mx-auto">
        {loading && <div className="text-gray-500 text-sm">Loading exams...</div>}

        {!loading && exams.length === 0 && (
          <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-8 text-center">
            <p className="text-gray-500">
              {isFaculty ? 'No exams yet. Create your first one!' : 'No exams available.'}
            </p>
          </div>
        )}

        <div className="space-y-2">
          {exams.map((exam) => (
            <div key={exam.id} className="bg-[#1e1e1e] border border-gray-800 rounded-lg px-4 py-3 flex items-center justify-between">
              <div>
                <span className="font-medium">{exam.title}</span>
                {exam.description && (
                  <span className="ml-2 text-xs text-gray-500">{exam.description.slice(0, 60)}</span>
                )}
                <div className="flex items-center gap-2 mt-1">
                  <span className={`text-xs px-2 py-0.5 rounded ${STATUS_COLORS[exam.status] || 'bg-gray-700 text-gray-300'}`}>
                    {exam.status}
                  </span>
                  {exam.start_time && (
                    <span className="text-xs text-gray-500">
                      {new Date(exam.start_time).toLocaleString()} — {exam.end_time ? new Date(exam.end_time).toLocaleString() : 'No end'}
                    </span>
                  )}
                </div>
              </div>
              <div className="flex items-center gap-2">
                {isFaculty && (
                  <button
                    onClick={() => navigate(`/teacher/exams/${exam.id}/results`)}
                    className="text-xs text-blue-400 hover:underline"
                  >
                    Results
                  </button>
                )}
                {isStudent && (exam.status === 'published' || exam.status === 'scheduled' || exam.status === 'active') && (
                  <button
                    onClick={() => handleStart(exam.id)}
                    className="bg-[#aa3bff] hover:bg-[#912ee6] px-3 py-1 rounded text-xs font-semibold transition-colors"
                  >
                    Start
                  </button>
                )}
                {isStudent && (
                  <button
                    onClick={() => navigate(`/student/exams/${exam.id}/results`)}
                    className="text-xs text-gray-400 hover:underline"
                  >
                    Results
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
