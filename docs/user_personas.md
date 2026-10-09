# User Personas

To build a truly impactful EdTech platform, we must deeply understand the goals, frustrations, and workflows of our primary users.

---

## 1. Sarah - The Learner (Student)
**Background:** 24 years old, transitioning careers via a 12-week intensive coding bootcamp.
**Goals:**
*   Learn to code efficiently without wrestling with complex local setups (Docker, environmental variables).
*   Get immediate feedback on her code and understand compilation errors clearly.
*   Build a portfolio of working projects.

**Frustrations:**
*   Spending the first 3 days of a course just configuring her laptop.
*   Cryptic error messages that don't help her learn.
*   Losing work if her browser crashes.

**Ideal Experience:**
Logs in, clicks on the daily assignment, and is instantly presented with a dual-pane view: instructions on the left, an IDE and terminal on the right. Code runs in milliseconds.

---

## 2. Mark - The Instructor
**Background:** 35 years old, Senior Developer turned Bootcamp Lead Instructor.
**Goals:**
*   Create engaging, interactive coding exercises easily.
*   Monitor the class's progress in real-time to identify struggling students.
*   Automate the grading of assignments to focus on 1-on-1 mentoring.

**Frustrations:**
*   Downloading ZIP files of student code to test locally.
*   Students having "It works on my machine" issues.
*   Lack of visibility into *how* a student arrived at a solution (did they struggle for hours?).

**Ideal Experience:**
Creates a lesson with hidden unit tests. Opens a dashboard during class to see a matrix of green/red squares representing the live progress of all students on the current challenge.

---

## 3. Dr. Elena - The Tenant Admin (Bootcamp Director)
**Background:** 45 years old, Director of Operations for a mid-sized tech academy.
**Goals:**
*   Provide a premium, branded learning experience to justify tuition costs.
*   Manage costs (infrastructure and software licenses) predictably.
*   Ensure student data privacy compliance (GDPR, FERPA).

**Frustrations:**
*   Managing multiple fragmented tools (Zoom, Slack, Moodle, Replit) and paying separate subscriptions.
*   Vendors that offer no data isolation.

**Ideal Experience:**
Pays a predictable monthly fee. Configures the platform with the academy's logo. Can easily audit user activity and download compliance reports.

---

## 4. Alex - The Platform SuperAdmin (Internal)
**Background:** 30 years old, DevOps/Support Engineer at our SaaS company.
**Goals:**
*   Ensure platform uptime and high performance.
*   Onboard new large tenants smoothly.
*   Monitor abuse (e.g., users trying to run cryptominers in the sandboxes).

**Frustrations:**
*   Noisy neighbor problems (one tenant using all compute resources).
*   Difficulties debugging cross-tenant data leaks.

**Ideal Experience:**
Access to a global Grafana dashboard showing node health. Automated alerts for suspicious code execution patterns. One-click provisioning of new tenant environments.
