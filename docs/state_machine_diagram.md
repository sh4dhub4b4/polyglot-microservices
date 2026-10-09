# State Machine Diagram: Exam Lifecycle

This diagram maps the lifecycles and state transitions of an examination, moving from the setup phase (Pre-Exam) to active assessment (Active Exam) and finally to grading and review (Post-Exam).

```mermaid
stateDiagram-v2
    [*] --> Pre_Exam : Create Exam

    state Pre_Exam {
        [*] --> Draft
        Draft --> Configuration : Add Questions & Constraints
        Configuration --> Published : Finalize Details
        Published --> Scheduled : Set Start/End Times
    }

    Pre_Exam --> Active_Exam : Candidate Begins / Start Time Reached

    state Active_Exam {
        [*] --> In_Progress
        In_Progress --> Paused : Admin/Proctor Intervention
        Paused --> In_Progress : Admin/Proctor Resumes
        In_Progress --> Disconnected : Network/Client Issue
        Disconnected --> In_Progress : Client Reconnects within Grace Period
        Disconnected --> Terminated : Grace Period Expires
    }

    Active_Exam --> Post_Exam : Candidate Submits / Time Expires / Terminated

    state Post_Exam {
        [*] --> Awaiting_Grading
        Awaiting_Grading --> Auto_Grading : System evaluates Code & MCQs
        Auto_Grading --> Manual_Review : Requires Instructor Feedback
        Auto_Grading --> Graded : No manual review needed
        Manual_Review --> Graded : Instructor completes review
        Graded --> Results_Published : Admin Approves Release
    }

    Post_Exam --> [*] : Archival
```

## Lifecycle Phases

1. **Pre-Exam (Setup)**:
   - **Draft**: Initial creation state.
   - **Configuration**: Defining parameters, allowed languages, and coding questions.
   - **Published/Scheduled**: Exam is ready to be taken but waiting for the designated start time.

2. **Active Exam (Execution)**:
   - **In Progress**: Candidate is actively interacting with the WebSocket and submitting code.
   - **Paused/Disconnected**: Temporary halt states for handling technical issues or proctor interventions.
   - **Terminated**: Forced end due to violations or timeouts.

3. **Post-Exam (Grading)**:
   - **Awaiting Grading**: Submissions are queued for evaluation.
   - **Auto Grading**: Backend services automatically check code against hidden test cases.
   - **Manual Review**: Instructors review subjective or partially correct code submissions.
   - **Results Published**: Final scores are available to the candidate.
