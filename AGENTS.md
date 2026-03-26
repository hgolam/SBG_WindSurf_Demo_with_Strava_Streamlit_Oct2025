# AGENTS.md

This file documents how to work with Codex agents in this repo.
Use it as a living guide for what the agent can do, how to ask, and
what standards to follow.

## What an agent can do
- Read and explain code, including dependencies and data flow.
- Review code for bugs, risks, and missing tests.
- Make targeted changes with clear explanations.
- Add or improve tests and test coverage.
- Draft plans for refactors, new features, and quality improvements.
- Summarize large files or flows without dumping full content.

## What to ask for (examples)
- "Review the test coverage and propose improvements."
- "Explain how GetAthleteDetails.py authenticates with Strava."
- "Add unit tests for get_recent_activities error handling."
- "Refactor X to make Y easier to test."

## How to work with the agent effectively
- State the goal, then constraints (time, scope, style).
- Point to files or functions when possible.
- Say whether you want a plan first or direct edits.
- If you want tests or coverage reports, say so explicitly.

## Repository conventions (starter)
- Prefer small, reviewable changes.
- Keep tests isolated and deterministic (mock external APIs).
- Avoid embedding secrets in code or docs.

## Future additions (optional)
- Project-specific test commands.
- Coverage targets and thresholds.
- CI expectations.
