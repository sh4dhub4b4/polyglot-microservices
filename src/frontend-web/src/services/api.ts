import { useAuthStore } from '../store/authStore';

const BASE = '/api/v1';

class ApiClient {
  private async request<T>(path: string, options: RequestInit = {}): Promise<T> {
    const { getAuthHeaders } = useAuthStore.getState();
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
      ...getAuthHeaders(),
      ...(options.headers as Record<string, string> || {}),
    };

    const res = await fetch(`${BASE}${path}`, { ...options, headers });

    if (res.status === 401) {
      useAuthStore.getState().logout();
      window.location.href = '/login';
      throw new Error('Session expired');
    }

    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(err.detail || `Request failed: ${res.status}`);
    }

    return res.json();
  }

  // ─── Student ───
  getStudentCourses() {
    return this.request<any[]>('/academic/student/courses');
  }

  getStudentAssignments(courseOfferingId: string) {
    return this.request<any[]>(`/academic/student/courses/${courseOfferingId}/assignments`);
  }

  submitAssignment(assignmentId: string, sourceCode: string, language: string) {
    return this.request<any>(`/academic/student/assignments/${assignmentId}/submit`, {
      method: 'POST',
      body: JSON.stringify({ source_code: sourceCode, language }),
    });
  }

  getMySubmissions() {
    return this.request<any[]>('/academic/student/my-submissions');
  }

  // ─── Teacher ───
  getTeacherCourses() {
    return this.request<any[]>('/academic/teacher/courses');
  }

  createCourse(sectionNumber: string, maxCapacity: number) {
    return this.request<any>('/academic/teacher/courses', {
      method: 'POST',
      body: JSON.stringify({ section_number: sectionNumber, max_capacity: maxCapacity }),
    });
  }

  createCourseBody(body: any) {
    return this.request<any>('/academic/teacher/courses', {
      method: 'POST',
      body: JSON.stringify(body),
    });
  }

  createAssignment(body: any) {
    return this.request<any>('/academic/teacher/assignments', {
      method: 'POST',
      body: JSON.stringify(body),
    });
  }

  getSubmissions(assignmentId: string) {
    return this.request<any[]>(`/academic/teacher/assignments/${assignmentId}/submissions`);
  }

  gradeSubmission(submissionId: string, marksAwarded: number, feedback: string) {
    return this.request<any>(`/academic/teacher/submissions/${submissionId}/grade`, {
      method: 'PATCH',
      body: JSON.stringify({ marks_awarded: marksAwarded, feedback }),
    });
  }

  // ─── Billing ───
  getBillingCredits() {
    return this.request<any>('/academic/billing/credits');
  }

  // ─── Gradebook & Analytics ───
  getGradebook(courseId: string) {
    return this.request<any>(`/academic/teacher/courses/${courseId}/gradebook`);
  }

  getCourseAnalytics(courseId: string) {
    return this.request<any>(`/academic/teacher/courses/${courseId}/analytics`);
  }

  // ─── Course Catalog ───
  listCatalog() {
    return this.request<any[]>('/academic/catalog');
  }

  createCatalogEntry(body: any) {
    return this.request<any>('/academic/catalog', {
      method: 'POST',
      body: JSON.stringify(body),
    });
  }

  updateCatalogEntry(id: string, body: any) {
    return this.request<any>(`/academic/catalog/${id}`, {
      method: 'PATCH',
      body: JSON.stringify(body),
    });
  }

  deleteCatalogEntry(id: string) {
    return this.request<any>(`/academic/catalog/${id}`, {
      method: 'DELETE',
    });
  }

  // ─── Semesters ───
  listSemesters() {
    return this.request<any[]>('/academic/semesters');
  }

  createSemester(body: any) {
    return this.request<any>('/academic/semesters', {
      method: 'POST',
      body: JSON.stringify(body),
    });
  }

  // ─── Announcements ───
  getTeacherAnnouncements(courseId: string) {
    return this.request<any[]>(`/academic/teacher/courses/${courseId}/announcements`);
  }

  getStudentAnnouncements(courseId: string) {
    return this.request<any[]>(`/academic/student/courses/${courseId}/announcements`);
  }

  postAnnouncement(courseId: string, title: string, body: string) {
    return this.request<any>(`/academic/teacher/courses/${courseId}/announcements`, {
      method: 'POST',
      body: JSON.stringify({ title, body }),
    });
  }

  deleteAnnouncement(annId: string) {
    return this.request<any>(`/academic/teacher/announcements/${annId}`, {
      method: 'DELETE',
    });
  }

  // ─── Student Enrollment ───
  enrollInCourse(courseOfferingId: string) {
    return this.request<any>('/academic/student/enroll', {
      method: 'POST',
      body: JSON.stringify({ course_offering_id: courseOfferingId }),
    });
  }

  dropEnrollment(enrollmentId: string) {
    return this.request<any>(`/academic/student/enroll/${enrollmentId}`, {
      method: 'DELETE',
    });
  }

  getStudentGrades() {
    return this.request<any>('/academic/student/grades');
  }

  // ─── Teacher Roster ───
  getCourseRoster(courseId: string) {
    return this.request<any>(`/academic/teacher/courses/${courseId}/roster`);
  }

  enrollStudentInCourse(courseId: string, studentId: string) {
    return this.request<any>(`/academic/teacher/courses/${courseId}/enroll`, {
      method: 'POST',
      body: JSON.stringify({ student_id: studentId }),
    });
  }

  // ─── Teacher Assignments (all) ───
  getTeacherAssignments() {
    return this.request<any[]>('/academic/teacher/assignments');
  }

  updateAssignment(assignmentId: string, body: any) {
    return this.request<any>(`/academic/teacher/assignments/${assignmentId}`, {
      method: 'PATCH',
      body: JSON.stringify(body),
    });
  }

  deleteAssignment(assignmentId: string) {
    return this.request<any>(`/academic/teacher/assignments/${assignmentId}`, {
      method: 'DELETE',
    });
  }

  // ─── Course Modules ───
  getTeacherModules(courseId: string) {
    return this.request<any[]>(`/academic/teacher/courses/${courseId}/modules`);
  }

  createModule(courseId: string, body: any) {
    return this.request<any>(`/academic/teacher/courses/${courseId}/modules`, {
      method: 'POST', body: JSON.stringify(body),
    });
  }

  updateModule(courseId: string, moduleId: string, body: any) {
    return this.request<any>(`/academic/teacher/courses/${courseId}/modules/${moduleId}`, {
      method: 'PATCH', body: JSON.stringify(body),
    });
  }

  deleteModule(courseId: string, moduleId: string) {
    return this.request<any>(`/academic/teacher/courses/${courseId}/modules/${moduleId}`, {
      method: 'DELETE',
    });
  }

  getStudentModules(courseId: string) {
    return this.request<any[]>(`/academic/student/courses/${courseId}/modules`);
  }

  // ─── Exams ───
  getTeacherExams() { return this.request<any[]>('/academic/teacher/exams'); }
  createExam(body: any) { return this.request<any>('/academic/teacher/exams', { method: 'POST', body: JSON.stringify(body) }); }
  getExamDetail(examId: string) { return this.request<any>(`/academic/teacher/exams/${examId}`); }
  updateExam(examId: string, body: any) { return this.request<any>(`/academic/teacher/exams/${examId}`, { method: 'PATCH', body: JSON.stringify(body) }); }
  deleteExam(examId: string) { return this.request<any>(`/academic/teacher/exams/${examId}`, { method: 'DELETE' }); }
  addExamQuestion(examId: string, body: any) { return this.request<any>(`/academic/teacher/exams/${examId}/questions`, { method: 'POST', body: JSON.stringify(body) }); }
  getExamQuestions(examId: string) { return this.request<any[]>(`/academic/teacher/exams/${examId}/questions`); }
  updateExamQuestion(examId: string, qid: string, body: any) { return this.request<any>(`/academic/teacher/exams/${examId}/questions/${qid}`, { method: 'PATCH', body: JSON.stringify(body) }); }
  deleteExamQuestion(examId: string, qid: string) { return this.request<any>(`/academic/teacher/exams/${examId}/questions/${qid}`, { method: 'DELETE' }); }
  getExamSessions(examId: string) { return this.request<any[]>(`/academic/teacher/exams/${examId}/sessions`); }
  getStudentExams() { return this.request<any[]>('/academic/student/exams'); }
  startExam(examId: string) { return this.request<any>(`/academic/student/exams/${examId}/start`, { method: 'POST' }); }
  getExamSession(examId: string) { return this.request<any>(`/academic/student/exams/${examId}/session`); }
  submitExamAnswer(examId: string, body: any) { return this.request<any>(`/academic/student/exams/${examId}/submit`, { method: 'POST', body: JSON.stringify(body) }); }
  finishExam(examId: string) { return this.request<any>(`/academic/student/exams/${examId}/finish`, { method: 'POST' }); }
  getExamResults(examId: string) { return this.request<any>(`/academic/student/exams/${examId}/results`); }

  // ─── Progress ───
  getStudentProgress() { return this.request<any>('/academic/student/progress'); }
  getCourseProgress(courseId: string) { return this.request<any>(`/academic/teacher/courses/${courseId}/progress`); }
  getFacultyProgressOverview() { return this.request<any[]>('/academic/teacher/progress/overview'); }

  // ─── Advanced Analytics ───
  getAtRiskStudents(courseId: string) { return this.request<any>(`/academic/teacher/courses/${courseId}/analytics/at-risk`); }
  getQuestionDifficulty(courseId: string) { return this.request<any>(`/academic/teacher/courses/${courseId}/analytics/difficulty`); }

  // ─── Resources ───
  getTeacherResources(courseId: string) { return this.request<any[]>(`/academic/teacher/courses/${courseId}/resources`); }
  addResource(courseId: string, body: any) { return this.request<any>(`/academic/teacher/courses/${courseId}/resources`, { method: 'POST', body: JSON.stringify(body) }); }
  deleteResource(courseId: string, resourceId: string) { return this.request<any>(`/academic/teacher/courses/${courseId}/resources/${resourceId}`, { method: 'DELETE' }); }
  getStudentResources(courseId: string) { return this.request<any[]>(`/academic/student/courses/${courseId}/resources`); }

  // ─── Admin ───
  setTenantCredits(credits: number) {
    return this.request<any>('/academic/admin/tenant/credits', {
      method: 'PATCH',
      body: JSON.stringify({ credits }),
    });
  }

  getBurnRate() {
    return this.request<any>('/academic/admin/tenant/burn-rate');
  }

  toggleForceWasm(enabled: boolean) {
    return this.request<any>('/academic/admin/tenant/force-wasm', {
      method: 'POST',
      body: JSON.stringify({ enabled }),
    });
  }

  // ─── Arena / CTF ───
  getChallenges(params?: { category?: string; difficulty?: string }) {
    const q = new URLSearchParams();
    if (params?.category) q.append('category', params.category);
    if (params?.difficulty) q.append('difficulty', params.difficulty);
    const qs = q.toString() ? `?${q.toString()}` : '';
    return this.request<any[]>(`/arena/challenges${qs}`);
  }

  deployTarget(challengeId: string) {
    return this.request<any>(`/arena/challenges/${challengeId}/deploy`, { method: 'POST' });
  }

  terminateTarget(challengeId: string) {
    return this.request<any>(`/arena/challenges/${challengeId}/terminate`, { method: 'POST' });
  }

  submitFlag(challengeId: string, flag: string) {
    return this.request<any>(`/arena/challenges/${challengeId}/submit-flag`, {
      method: 'POST',
      body: JSON.stringify({ flag }),
    });
  }

  getScoreboard() {
    return this.request<any[]>('/arena/scoreboard');
  }

  // ─── Observability & Audit ───
  getAuditLogs(action?: string) {
    const qs = action ? `?action=${encodeURIComponent(action)}` : '';
    return this.request<any[]>(`/academic/audit-logs${qs}`);
  }

  getExamStrikes(examId?: string) {
    const qs = examId ? `?exam_id=${encodeURIComponent(examId)}` : '';
    return this.request<any[]>(`/academic/audit-logs/exam-strikes${qs}`);
  }
}

export const api = new ApiClient();
