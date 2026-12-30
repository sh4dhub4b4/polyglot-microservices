import { BrowserRouter, Routes, Route } from 'react-router-dom';

// Core Pillars & Shared Pages
import { Dashboard } from './pages/Dashboard';
import { Workspace } from './pages/Workspace';
import { Login } from './pages/Login';
import { ArenaPage } from './pages/ArenaPage';
import { ExamListPage } from './pages/ExamListPage';

// Role Domains: Admin
import { AdminDashboard, SemesterManage, CatalogPage, AdminObservabilityPage } from './pages/admin';

// Role Domains: Faculty
import {
  TeacherCoursePage,
  GradebookPage,
  CourseModulesPage,
  FacultyProgressPage,
  ExamCreatePage,
} from './pages/faculty';

// Role Domains: Student
import {
  StudentCourses,
  StudentGradesPage,
  StudentProgressPage,
  ExamTakePage,
  ExamResultsPage,
} from './pages/student';

import { ProtectedRoute } from './components/ProtectedRoute';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
        <Route path="/workspace" element={<ProtectedRoute><Workspace /></ProtectedRoute>} />
        <Route path="/catalog" element={<ProtectedRoute><CatalogPage /></ProtectedRoute>} />
        <Route path="/admin/semesters" element={<ProtectedRoute><SemesterManage /></ProtectedRoute>} />
        <Route path="/teacher/courses/:courseId/gradebook" element={<ProtectedRoute><GradebookPage /></ProtectedRoute>} />
        <Route path="/admin" element={<ProtectedRoute><AdminDashboard /></ProtectedRoute>} />
        <Route path="/admin/monitoring" element={<ProtectedRoute><AdminObservabilityPage /></ProtectedRoute>} />
        <Route path="/student/courses" element={<ProtectedRoute><StudentCourses /></ProtectedRoute>} />
        <Route path="/teacher/courses/:courseId" element={<ProtectedRoute><TeacherCoursePage /></ProtectedRoute>} />
        <Route path="/teacher/courses/:courseId/modules" element={<ProtectedRoute><CourseModulesPage /></ProtectedRoute>} />
        <Route path="/student/grades" element={<ProtectedRoute><StudentGradesPage /></ProtectedRoute>} />
        <Route path="/student/progress" element={<ProtectedRoute><StudentProgressPage /></ProtectedRoute>} />
        <Route path="/teacher/progress" element={<ProtectedRoute><FacultyProgressPage /></ProtectedRoute>} />
        <Route path="/exams" element={<ProtectedRoute><ExamListPage /></ProtectedRoute>} />
        <Route path="/teacher/exams/new" element={<ProtectedRoute><ExamCreatePage /></ProtectedRoute>} />
        <Route path="/teacher/exams/:examId/results" element={<ProtectedRoute><ExamResultsPage /></ProtectedRoute>} />
        <Route path="/student/exams/:examId/take" element={<ProtectedRoute><ExamTakePage /></ProtectedRoute>} />
        <Route path="/student/exams/:examId/results" element={<ProtectedRoute><ExamResultsPage /></ProtectedRoute>} />
        <Route path="/arena" element={<ProtectedRoute><ArenaPage /></ProtectedRoute>} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
