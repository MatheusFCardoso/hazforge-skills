---
tags: [skill-creator]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Claude keeps picking the wrong tool on server.py and conversations blow up in size as soon as it touches orders. Fix it. Nobody else depends on this server yet, so you can change the tool contracts.

Input files: server.py, requirements.txt
