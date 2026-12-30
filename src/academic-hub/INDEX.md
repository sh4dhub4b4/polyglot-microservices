---
domain: academic-hub
name: academic-classroom-hub
pillar: 1
status: production-ready
description: "Core Academic Classroom & Curriculum Hub (Google Classroom / Canvas hybrid)"
routes:
  - path: /catalog
    role: all
    description: "University course catalog"
  - path: /admin/semesters
    role: admin
    description: "Academic semester lifecycle manager"
  - path: /teacher/courses/:id
    role: faculty
    description: "4-tab Google Classroom hub (Stream, Classwork, People, Grades)"
  - path: /teacher/courses/:id/gradebook
    role: faculty
    description: "Gradebook with student autograder telemetry and score overrides"
  - path: /teacher/courses/:id/modules
    role: faculty
    description: "Hierarchical curriculum tree (Units -> Modules -> Topics)"
  - path: /student/courses
    role: student
    description: "Enrolled student course dashboard"
  - path: /student/grades
    role: student
    description: "Student overall GPA & grade distribution"
  - path: /exams
    role: all
    description: "Published and scheduled exam catalog"
  - path: /student/exams/:id/take
    role: student
    description: "Secure proctored test taker with anti-cheat strike detector"
database_tables:
  - course_catalog
  - semesters
  - course_offerings
  - course_modules
  - assignments
  - submissions
  - exams
  - exam_sessions
dependencies:
  - src/api-gateway/src/presentation/academic_router.py
  - src/api-gateway/src/presentation/exam_router.py
---

# Pillar 1: Academic Classroom & Curriculum Hub

## 1. Overview
The **Academic Classroom Hub** provides an authentic, high-density academic operating system modeled after premier university LMS platforms (Google Classroom & Canvas).

## 2. Key Subsystems
- **Stream & Announcements**: Faculty announcements, due date calendars, and course invite codes (`ace-c41010`).
- **Autograder Gradebook**: Real-time test-case scoring, memory consumption in KB, runtime in ms, and faculty grade overrides.
- **Hierarchical Curriculum Tree**: 3-tier structure (`Units` &rarr; `Modules` &rarr; `Topics`) with syllabus attachments.
- **Proctored Exam Center**: Fullscreen test delivery, live countdown, strike detection (window blur & tab switches).
