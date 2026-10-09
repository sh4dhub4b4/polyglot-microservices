import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../services/api';

const LANGUAGES = ['python', 'cpp-basic', 'java', 'go', 'rust', 'node', 'csharp'];

export const ExamCreatePage: React.FC = () => {
  const navigate = useNavigate();
  const [step, setStep] = useState<'create' | 'questions'>('create');
  const [courses, setCourses] = useState<any[]>([]);
  const [examId, setExamId] = useState<string | null>(null);
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [courseOfferingId, setCourseOfferingId] = useState('');
  const [startTime, setStartTime] = useState('');
  const [endTime, setEndTime] = useState('');
  const [maxAttempts, setMaxAttempts] = useState('1');
  const [error, setError] = useState('');

  const [questions, setQuestions] = useState<any[]>([]);
  const [qTitle, setQTitle] = useState('');
  const [qDesc, setQDesc] = useState('');
  const [qLang, setQLang] = useState('python');
  const [qMarks, setQMarks] = useState('100');
  const [qTests, setQTests] = useState('');
  const [qStarter, setQStarter] = useState('');

  useEffect(() => {
    api.getTeacherCourses().then(setCourses).catch(() => {});
  }, []);

  const handleCreate = async () => {
    if (!title.trim() || !courseOfferingId) {
      setError('Title and course are required.');
      return;
    }
    setError('');
    try {
      const body: any = {
        course_offering_id: courseOfferingId,
        title: title.trim(),
        description: description.trim(),
        max_attempts: parseInt(maxAttempts) || 1,
      };
      if (startTime) body.start_time = new Date(startTime).toISOString();
      if (endTime) body.end_time = new Date(endTime).toISOString();
      const res = await api.createExam(body);
      setExamId(res.id);
      setStep('questions');
    } catch (err: any) {
      setError(err.message);
    }
  };

  const handleAddQuestion = async () => {
    if (!qTitle.trim() || !examId) return;
    let tests;
    try {
      tests = qTests.trim() ? JSON.parse(qTests) : [];
    } catch {
      setError('Invalid JSON in test cases.');
      return;
    }
    try {
      await api.addExamQuestion(examId, {
        title: qTitle.trim(),
        description: qDesc.trim(),
        language: qLang,
        max_marks: parseFloat(qMarks) || 100,
        hidden_test_cases: tests,
        starter_code: qStarter,
        sort_order: questions.length,
      });
      const updated = await api.getExamQuestions(examId);
      setQuestions(updated);
      setQTitle(''); setQDesc(''); setQTests(''); setQStarter('');
      setError('');
    } catch (err: any) {
      setError(err.message);
    }
  };

  const handleDeleteQuestion = async (qid: string) => {
    if (!examId) return;
    await api.deleteExamQuestion(examId, qid);
    setQuestions(questions.filter(q => q.id !== qid));
  };

  if (step === 'questions' && examId) {
    return (
      <div className="min-h-screen bg-[#121212] text-white">
        <header className="flex items-center justify-between px-6 py-3 bg-[#1e1e1e] border-b border-gray-800">
          <div className="flex items-center gap-4">
            <button onClick={() => navigate('/exams')} className="text-gray-400 hover:text-white text-sm">
              ← Exams
            </button>
            <h1 className="text-xl font-bold text-[#aa3bff]">Add Questions</h1>
          </div>
          <button
            onClick={() => navigate('/exams')}
            className="bg-green-700 hover:bg-green-600 px-4 py-1.5 rounded text-sm font-semibold transition-colors"
          >
            Done
          </button>
        </header>
        <div className="p-6 max-w-3xl mx-auto space-y-6">
          {error && <div className="bg-red-900/30 border border-red-700 text-red-300 px-4 py-2 rounded text-sm">{error}</div>}

          <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4 space-y-3">
            <h3 className="text-sm font-semibold">Add Question</h3>
            <div className="grid grid-cols-2 gap-3">
              <input value={qTitle} onChange={e => setQTitle(e.target.value)} placeholder="Question title"
                className="bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none" />
              <select value={qLang} onChange={e => setQLang(e.target.value)}
                className="bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none">
                {LANGUAGES.map(l => <option key={l} value={l}>{l}</option>)}
              </select>
            </div>
            <textarea value={qDesc} onChange={e => setQDesc(e.target.value)} placeholder="Description"
              className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none min-h-[60px]" />
            <textarea value={qStarter} onChange={e => setQStarter(e.target.value)} placeholder="Starter code"
              className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none min-h-[80px] font-mono" />
            <div className="grid grid-cols-2 gap-3">
              <input value={qMarks} onChange={e => setQMarks(e.target.value)} placeholder="Max marks" type="number"
                className="bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none" />
              <button onClick={handleAddQuestion} className="bg-[#aa3bff] hover:bg-[#912ee6] rounded text-sm font-semibold transition-colors">
                Add Question
              </button>
            </div>
            <textarea value={qTests} onChange={e => setQTests(e.target.value)}
              placeholder='Hidden test cases JSON, e.g. [{"stdin":"1","expected_stdout":"1"}]'
              className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none min-h-[60px] font-mono" />
          </div>

          {questions.length > 0 && (
            <div className="space-y-2">
              {questions.map((q, i) => (
                <div key={q.id} className="bg-[#1e1e1e] border border-gray-800 rounded-lg px-4 py-3 flex items-center justify-between">
                  <div>
                    <span className="text-sm font-medium">{i + 1}. {q.title}</span>
                    <span className="ml-2 text-xs text-gray-500">{q.language} · {q.max_marks} pts</span>
                  </div>
                  <button onClick={() => handleDeleteQuestion(q.id)} className="text-red-400 text-xs hover:underline">Remove</button>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#121212] text-white">
      <header className="flex items-center justify-between px-6 py-3 bg-[#1e1e1e] border-b border-gray-800">
        <div className="flex items-center gap-4">
          <button onClick={() => navigate('/exams')} className="text-gray-400 hover:text-white text-sm">
            ← Exams
          </button>
          <h1 className="text-xl font-bold text-[#aa3bff]">Create Exam</h1>
        </div>
      </header>
      <div className="p-6 max-w-2xl mx-auto space-y-4">
        {error && <div className="bg-red-900/30 border border-red-700 text-red-300 px-4 py-2 rounded text-sm">{error}</div>}
        <div className="bg-[#1e1e1e] border border-gray-800 rounded-lg p-4 space-y-3">
          <input value={title} onChange={e => setTitle(e.target.value)} placeholder="Exam title"
            className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none" />
          <textarea value={description} onChange={e => setDescription(e.target.value)} placeholder="Description"
            className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none min-h-[60px]" />
          <select value={courseOfferingId} onChange={e => setCourseOfferingId(e.target.value)}
            className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none">
            <option value="">— Select Course —</option>
            {courses.map(c => <option key={c.id} value={c.id}>{c.course_code} — {c.course_title} ({c.section_number})</option>)}
          </select>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="text-xs text-gray-400 mb-1 block">Start Time</label>
              <input value={startTime} onChange={e => setStartTime(e.target.value)} type="datetime-local"
                className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none" />
            </div>
            <div>
              <label className="text-xs text-gray-400 mb-1 block">End Time</label>
              <input value={endTime} onChange={e => setEndTime(e.target.value)} type="datetime-local"
                className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none" />
            </div>
          </div>
          <input value={maxAttempts} onChange={e => setMaxAttempts(e.target.value)} placeholder="Max attempts" type="number"
            className="w-full bg-[#2d2d2d] border border-gray-700 rounded px-3 py-1.5 text-sm text-white outline-none" />
          <button onClick={handleCreate}
            className="w-full bg-[#aa3bff] hover:bg-[#912ee6] py-2 rounded text-sm font-semibold transition-colors">
            Create Exam
          </button>
        </div>
      </div>
    </div>
  );
};
