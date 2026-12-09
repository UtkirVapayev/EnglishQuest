# EnglishQuest — Quality Gates

A phase is not complete until its checks pass.

## Build gate
- ZIP passes `unzip -t`.
- Expected Gradle and Android manifest files exist after extraction.
- `gradle assembleDebug` succeeds on Java 17.
- APK artifact is uploaded; missing APK is a failure.

## Learning correctness gate
- Opening a lesson does not mark it complete.
- XP is awarded once, only after a valid completion condition.
- Incorrect answers do not count as correct.
- App restart preserves progress and review schedule.
- A repeated submission cannot award duplicate XP.

## Offline gate
- Course navigation, lesson content, quizzes and saved progress work in airplane mode.
- Network-dependent features show an explicit availability state.
- No core lesson silently fails when offline.

## Content gate
- Each lesson has a learning objective, instruction, practice, feedback and answer rationale.
- Reading/listening tasks have comprehension questions and answer keys.
- Speaking/writing tasks have clear rubrics or self-assessment guidance.
- Content has been reviewed for language accuracy and appropriate CEFR difficulty.

## Release gate
- No known crash in the core learner journey.
- Database migrations are tested.
- Text scaling and accessibility labels are checked.
- Release signing and privacy disclosures are reviewed.

## Persistence gate
- Complete a course-unit quiz, close the app, reopen it, and confirm the unit remains completed.
- Confirm the selected CEFR level is restored after app restart.
- Repeat a completed unit quiz: attempt count increases, best score is retained, and XP is not awarded a second time.
- Confirm first completion records the submitted score, completion timestamp and one XP reward.
- Confirm the app can read an empty progress database on first launch.

## Current implementation note
Course-unit progress and quiz-attempt history are stored in Room. The selected course level and daily study goal are stored in DataStore. The older five-section demo still uses SharedPreferences and is scheduled for migration in a later phase.
