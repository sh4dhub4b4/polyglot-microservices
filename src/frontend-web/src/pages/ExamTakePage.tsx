import React, { useEffect, useState, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { api } from '../services/api';

export const ExamTakePage: React.FC = () => {
  const { examId } = useParams<{ examId: string }>();
  const navigate = useNavigate();
  const [session, setSession] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [activeQ, setActiveQ] = useState(0);
  const [codes, setCodes] = useState<Record<string, string>>({});
  const [languages, setLanguages] = useState<Record<string, string>>({});
  const [submitting, setSubmitting] = useState<string | null>(null);
  const [timeLeft, setTimeLeft] = useState<string>('');
  const timerRef = useRef<ReturnType<typeof setInterval> | null>(null);

  useEffect(() => {
    loadSession();
    return () => { if (timerRef.current) clearInterval(timerRef.current); };
  }, [examId]);

  useEffect(() => {
    if (session?.end_time) {
      timerRef.current = setInterval(() => {
        const remaining = new Date(session.end_time).getTime() - Date.now();
        if (remaining <= 0) {
          if (timerRef.current) clearInterval(timerRef.current);
          setTimeLeft('00:00:00');
          api.finishExam(examId!).then(() => navigate('/exams')).catch(() => {});
          return;
        }
        const h = Math.floor(remaining / 3600000);
        const m = Math.floor((remaining % 3600000) / 60000);
        const s = Math.floor((remaining % 60000) / 1000);
        setTimeLeft(`${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`);
      }, 1000);
    }
    return () => { if (timerRef.current) clearInterval(timerRef.current); };
  }, [session?.end_time]);

  const loadSession = async () => {
    try {
      const data = await api.getExamSession(examId!);
      setSession(data);
      const c: Record<string, string> = {};
      const l: Record<string, string> = {};
      data.questions.forEach((q: any) => {
        c[q.id] = q.starter_code || '';
        l[q.id] = q.language || 'python';
      });
      setCodes(c);
      setLanguages(l);
    } catch (err: any) {
      alert(err.message);
      navigate('/exams');
    }
    setLoading(false);
  };

  const handleSubmit = async (questionId: string) => {
    setSubmitting(questionId);
    try {
      const res = await api.submitExamAnswer(examId!, {
        question_id: questionId,
        source_code: codes[questionId] || '',
        language: languages[questionId] || 'python',
      });
      setSession((prev: any) => ({
        ...prev,
        questions: prev.questions.map((q: any) =>
          q.id === questionId
            ? { ...q, submission: { id: res.submission_id, tests_passed: res.tests_passed, tests_total: res.tests_total, marks_awarded: res.marks_awarded, submitted_at: new Date().toISOString() } }
            : q
        ),
      }));
    } catch (err: any) {
      alert(err.message);
    }
    setSubmitting(null);
  };

  const handleFinish = async () => {
    if (!confirm('Are you sure you want to finish this exam?')) return;
    await api.finishExam(examId!);
    navigate('/exams');
  };

  if (loading) return <div className="min-h-screen bg-[#121212] text-white flex items-center justify-center">Loading...</div>;
  if (!session) return null;

  const questions = session.questions || [];
  const current = questions[activeQ];

  return (
    <div className="min-h-screen bg-[#121212] text-white flex flex-col">
      <header className="flex items-center justify-between px-6 py-3 bg-[#1e1e1e] border-b border-gray-800">
        <div className="flex items-center gap-4">
          <button onClick={handleFinish} className="text-gray-400 hover:text-white text-sm">← Exit</button>
          <h1 className="text-xl font-bold text-[#aa3bff]">Exam</h1>
        </div>
        <div className="flex items-center gap-4">
          {timeLeft && (
            <span className={`text-sm font-mono ${timeLeft === '00:00:00' ? 'text-red-400' : 'text-gray-400'}`}>
              {timeLeft}
            </span>
          )}
          <button onClick={handleFinish}
            className="bg-red-700 hover:bg-red-600 px-4 py-1.5 rounded text-sm font-semibold transition-colors">
            Finish Exam
          </button>
        </div>
      </header>

      <div className="flex flex-1 overflow-hidden">
        <div className="w-56 bg-[#1e1e1e] border-r border-gray-800 p-3 overflow-y-auto">
          <div className="text-xs text-gray-500 mb-2 uppercase tracking-wide">Questions</div>
          {questions.map((q: any, i: number) => (
            <button key={q.id} onClick={() => setActiveQ(i)}
              className={`w-full text-left px-3 py-2 rounded text-sm mb-1 transition-colors ${
                activeQ === i ? 'bg-[#aa3bff] text-white' : 'hover:bg-[#252525] text-gray-400'
              }`}>
              <span className="font-medium">{i + 1}.</span> {q.title.slice(0, 20)}
              {q.submission && (
                <span className="ml-1 text-xs text-green-400">✓</span>
              )}
            </button>
          ))}
        </div>

        <div className="flex-1 flex flex-col overflow-hidden">
          {current && (
            <>
              <div className="px-6 py-3 bg-[#1a1a1a] border-b border-gray-800">
                <div className="flex items-center justify-between">
                  <div>
                    <h2 className="font-semibold">{current.title}</h2>
                    {current.description && <p className="text-xs text-gray-400 mt-1">{current.description}</p>}
                  </div>
                  <div className="flex items-center gap-3 text-xs text-gray-500">
                    <span>{current.max_marks} pts</span>
                    <select value={languages[current.id] || 'python'}
                      onChange={e => setLanguages(prev => ({ ...prev, [current.id]: e.target.value }))}
                      className="bg-[#2d2d2d] border border-gray-700 rounded px-2 py-1 text-white outline-none">
                      <option value="python">Python</option>
                      <option value="cpp-basic">C++</option>
                      <option value="java">Java</option>
                      <option value="go">Go</option>
                      <option value="rust">Rust</option>
                      <option value="node">Node.js</option>
                      <option value="csharp">C#</option>
                    </select>
                  </div>
                </div>
                {current.submission && (
                  <div className="mt-2 text-xs">
                    <span className="text-green-400">
                      Last: {current.submission.tests_passed}/{current.submission.tests_total} tests · {current.submission.marks_awarded} pts
                    </span>
                  </div>
                )}
              </div>
              <div className="flex-1 p-4 overflow-hidden">
                <textarea
                  value={codes[current.id] || ''}
                  onChange={e => setCodes(prev => ({ ...prev, [current.id]: e.target.value }))}
                  className="w-full h-full bg-[#1e1e1e] border border-gray-800 rounded p-3 text-sm text-green-400 font-mono outline-none resize-none"
                  spellCheck={false}
                />
              </div>
              <div className="px-6 py-3 bg-[#1a1a1a] border-t border-gray-800 flex justify-end">
                <button onClick={() => handleSubmit(current.id)} disabled={submitting === current.id}
                  className="bg-[#aa3bff] hover:bg-[#912ee6] px-4 py-1.5 rounded text-sm font-semibold transition-colors disabled:opacity-50">
                  {submitting === current.id ? 'Submitting...' : 'Submit'}
                </button>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
};
