import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import { api } from '../services/api';

export const ExamResultsPage: React.FC = () => {
  const { examId } = useParams<{ examId: string }>();
  const navigate = useNavigate();
  const { user } = useAuthStore();
  const isFaculty = user?.role === 'faculty';
  const [sessions, setSessions] = useState<any[]>([]);
  const [results, setResults] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, [examId]);

  const loadData = async () => {
    setLoading(true);
    try {
      if (isFaculty) {
        const data = await api.getExamSessions(examId!);
        setSessions(data);
      } else {
        const data = await api.getExamResults(examId!);
        setResults(data);
      }
    } catch { /* ignore */ }
    setLoading(false);
  };

  if (loading) return <div className="min-h-screen bg-[#121212] text-white flex items-center justify-center">Loading...</div>;

  return (
    <div className="min-h-screen bg-[#121212] text-white">
      <header className="flex items-center justify-between px-6 py-3 bg-[#1e1e1e] border-b border-gray-800">
        <div className="flex items-center gap-4">
          <button onClick={() => navigate('/exams')} className="text-gray-400 hover:text-white text-sm">
            ← Exams
          </button>
          <h1 className="text-xl font-bold text-[#aa3bff]">
            {isFaculty ? 'Exam Sessions' : 'My Results'}
          </h1>
        </div>
      </header>

      <div className="p-6 max-w-4xl mx-auto">
        {isFaculty ? (
          <div className="space-y-2">
            {sessions.length === 0 && (
              <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-8 text-center">
                <p className="text-gray-500">No sessions yet.</p>
              </div>
            )}
            {sessions.map((s) => (
              <div key={s.id} className="bg-[#1e1e1e] border border-gray-800 rounded-lg px-4 py-3 flex items-center justify-between">
                <div>
                  <span className="font-medium">{s.student_name}</span>
                  <div className="flex items-center gap-2 mt-1">
                    <span className={`text-xs px-2 py-0.5 rounded ${
                      s.status === 'submitted' ? 'bg-green-900/40 text-green-300' :
                      s.status === 'in_progress' ? 'bg-yellow-900/40 text-yellow-300' :
                      'bg-gray-700 text-gray-300'
                    }`}>
                      {s.status}
                    </span>
                    <span className="text-xs text-gray-500">
                      {s.total_marks} pts · {s.submissions_count} submissions
                    </span>
                  </div>
                </div>
                {s.started_at && (
                  <span className="text-xs text-gray-500">
                    {new Date(s.started_at).toLocaleString()}
                  </span>
                )}
              </div>
            ))}
          </div>
        ) : (
          results && (
            <div className="space-y-4">
              <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4">
                <div className="text-2xl font-bold text-[#aa3bff]">
                  {results.total_marks} / {results.max_marks}
                </div>
                <div className="text-sm text-gray-400">
                  {results.percentage}% · Submitted {results.submitted_at ? new Date(results.submitted_at).toLocaleString() : ''}
                </div>
              </div>
              {results.results.length === 0 && (
                <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-8 text-center">
                  <p className="text-gray-500">No results yet.</p>
                </div>
              )}
              <div className="space-y-2">
                {results.results.map((r: any, i: number) => (
                  <div key={r.question_id} className="bg-[#1e1e1e] border border-gray-800 rounded-lg px-4 py-3">
                    <div className="flex items-center justify-between">
                      <div>
                        <span className="font-medium">{i + 1}. {r.question_title}</span>
                        <div className="text-xs text-gray-400 mt-1">
                          {r.tests_passed}/{r.tests_total} tests passed
                        </div>
                      </div>
                      <span className={`text-sm font-semibold ${
                        r.marks_awarded === r.max_marks ? 'text-green-400' : 'text-yellow-400'
                      }`}>
                        {r.marks_awarded}/{r.max_marks}
                      </span>
                    </div>
                    {r.feedback && (
                      <div className="mt-2 text-xs text-gray-500 font-mono">{r.feedback}</div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )
        )}
      </div>
    </div>
  );
};
