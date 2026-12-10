# EnglishQuest — Professional Development Roadmap

## Product goal

Build an offline-first Android English-learning app for CEFR A1–C1. The app must teach, assess, retain learning progress reliably, and explain results. A level label or a completed-looking dashboard is not evidence of mastery.

## Working rules

- All development changes are made on the `development` branch first.
- Keep `main` stable; merge only after review and a successful build.
- Never award XP for a task merely being opened or for a hard-coded demo state.
- Persist lesson attempts, answers, mastery and settings locally.
- Core lessons and review must work without a network connection.
- Label device-dependent speech features clearly; do not promise offline speech recognition on every Android device.
- Do not claim CEFR certification. In-app level estimates are learning guidance only.

## Delivery phases

### Phase 0 — Baseline and build reliability
- Validate ZIP integrity and expected Android project structure.
- Build a debug APK in GitHub Actions.
- Record build results and retain the APK artifact.
- Confirm the current source, dependency versions and application ID before refactoring.

### Phase 1 — Learning data and progress foundation
- Introduce Room entities/DAOs for courses, lessons, questions, attempts and vocabulary review.
- Use DataStore for preferences and lightweight settings.
- Define a single source of truth for lesson completion and XP.
- Add migrations and tests for persistence.
- Remove demo completion and hard-coded XP from the learner dashboard.

### Phase 2 — Learning experience
- Add course/level/unit/lesson navigation.
- Implement lesson states: not started, in progress, completed, review due.
- Add answer feedback, explanations, retry and resume.
- Make accessibility, text scaling and small-screen layouts consistent.

### Phase 3 — CEFR content programme
- Define measurable learning outcomes for each level and skill.
- Expand vocabulary, grammar, reading, listening, speaking and writing.
- Add answer keys, rationales, difficulty tags and editorial review.
- Track content provenance/licensing for every external asset.
- Build a content coverage report; do not market a level as complete until its outcomes are covered and reviewed.

### Phase 4 — Assessment and adaptation
- Add placement assessment with transparent scoring.
- Separate practice scores from mastery estimates.
- Add spaced repetition based on recall history.
- Recommend remediation based on repeated errors.
- Avoid presenting app scores as official CEFR certification.

### Phase 5 — Audio and speaking
- Package licensed audio for offline listening.
- Add playback speed, transcript reveal and comprehension checks.
- Add optional speech recognition with capability checks and a clear online/offline indicator.
- Provide self-assessment fallback when recognition is unavailable.

### Phase 6 — Motivation and insights
- Award XP only for validated learning actions, with duplicate-award protection.
- Add streaks, goals and achievements without punitive lockouts.
- Provide weekly progress and skill-level breakdowns.

### Phase 7 — Release quality
- Unit, database migration and UI tests.
- Offline-mode, process-death, upgrade and accessibility checks.
- Signed release build, privacy review and backup/restore validation.
- Publish release notes and a known-limitations list.

## Current status

- Development branch created.
- CI workflow hardened to validate the ZIP archive and expected Android project files before compiling.
- Added a Room database for course-unit progress and quiz-attempt history.
- Added DataStore settings for the selected CEFR level and daily study goal.
- Connected course quiz completion to persistent progress; XP is awarded once per unit and repeat attempts only update the best score/attempt history.
- The CI workflow applies the progress upgrade patch after extracting the current project ZIP.
- User manually verified on an Android device that a completed A1 unit quiz, best score, attempt count and XP survive closing and reopening the app.
- Improved the course catalog list layout so the unit list uses the available screen space and retains bottom scroll padding.
- Added `docs/CONTENT_QUALITY_STANDARD.md` defining CEFR-aligned outcomes and minimum requirements for all seven lesson components.
- The next work is to expand and editorially validate unit content, then separate quiz attempts from mastery/completion decisions.
- The latest UI patch must pass GitHub Actions before a replacement APK is treated as ready.
