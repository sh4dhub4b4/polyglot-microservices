# Loaded Skill: agency-api-tester
Source: C:\Users\adnan\.gemini\config\skills\agency-api-tester\SKILL.md

## Core Directives for Test Writer
1. Security-first & Contract compliance: Validate authentication, authorization, role boundaries, input sanitization, error responses.
2. Boundary & Corner Cases: Test empty fields, excessive payload lengths, malformed structures, unexpected types, boundary integers.
3. Performance & Resource metrics: Auto-grader metrics must accurately verify memory usage (RAM KB), runtime (ms), and exit codes.
4. Independent & Isolated: Each test manages its state, leaves no permanent side effects, and avoids test order dependency.
5. Authoritative Expected Output: Match documented interface contracts in PROJECT.md and ORIGINAL_REQUEST.md.
