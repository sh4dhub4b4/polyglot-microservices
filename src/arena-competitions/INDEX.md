---
domain: arena-competitions
name: arena-competitions-seminars
pillar: 3
status: production-ready
description: "Inter-University Cyber Lab Arena, CTF Portal & Keynote Seminars"
routes:
  - path: /arena
    role: all
    description: "Multi-tab arena with CTF challenges, live scoreboard, and split-screen seminar"
database_tables:
  - challenges
  - challenge_submissions
  - dynamic_targets
  - scoreboard_snapshots
dependencies:
  - src/api-gateway/src/presentation/arena_router.py
tools_provided:
  - target_container_deployer
  - flag_verification_engine
  - live_websocket_scoreboard
---

# Pillar 3: Arena, Seminars & Live Competitions

## 1. Overview
The **Arena Platform** supports inter-university hackathons, cybersecurity CTF competitions, and synchronized technical seminars.

## 2. Key Subsystems
- **Dynamic CTF Portal**: Real-time challenge cards with category tagging (`PWN`, `Crypto`, `Web`, `Algo`, `Reverse`), target pod spinning, flag submission (`ACE{...}`), and interactive WebShell.
- **Live Leaderboard**: Real-time score stream with animated rank shifts, points delta, and category filters.
- **Split-Screen Seminar Mode**: Synchronized keynote slide deck on the left with collaborative audience code scratchpad on the right.
