# Voice interview and timed coding validation

Date: 25 November 2026 (Asia/Calcutta).

## Delivered behavior

Mock interviews now have browser read-aloud, automatic listening after the question finishes, interim speech display, final transcript insertion, editable review and submission to the existing local Qwen feedback pipeline. English (India) and Hindi speech settings are available. Interview language is validated and retained server-side. Recognition stops on submission, disabled voice, question change or navigation; a capture is capped at two minutes. Stop listening never intentionally submits an answer. A new recognition cycle appends only its final segments; replay aborts recognition first to avoid transcribing the interviewer.

Start and Resume request fullscreen directly from the user click before waiting on network requests. Browser permission/activation restrictions still apply; Escape works. The shared PracticeEnvironment composes camera/microphone preview, optional local recording and deduplicated focus events into interview and coding pages. Pending device requests can be cancelled. Controlled session completion/expiry blocks new device starts and rejects late permission results. Device availability and browser speech support have explicit recovery paths.

Coding has **322 runnable questions** across 11 topics: 32 original algorithm families x 10 labelled parameter variants, plus the existing two-sum and balanced-brackets exercises. This is not 322 distinct algorithms. There are 2,389 server-side test cases. Public export: data/coding-practice/questions.json; manifest includes count, categories, hash and review scope. Raw unreviewed fine-tuning packs were not promoted into graded practice.

Choose a topic and Start random challenge. Server selection prefers problems absent from the last 100 attempts. One active attempt is reused, including repeated starts; a process lock serializes start requests for the supported single-process local server. Deadline and problem identity are persisted and owner checked. Typical limits are Easy 12, Medium 22, Hard 35 minutes; the two original exercises have 15 minutes. Active attempts and tab-local code drafts survive refresh. At expiry new runs are blocked server-side and the editor stays available while the page remains open. A run admitted before deadline can finish afterward. Attempts can be deliberately ended and replaced. This is practice, not invigilated examination enforcement.

## Validation evidence

- Backend: 15 tests passed. Checks cover auth/CSRF, ownership, wrong-problem submissions, deadline rejection before Docker access, active attempt reuse, answer-key absence, independent reference edge cases, Hindi prompt and language validation, and existing interview lifecycle.
- Frontend: 20 tests passed (final run recorded in VERIFICATION.md). Includes speech then recognition ordering, final transcript submission through the actual Interviews component, stale speech callbacks, missing speech API, cancellation, StrictMode auto-start, late permission after completion, random-start double clicks, restored expired deadline, existing passwords/auth and media tests.
- TypeScript/Vite production build passed.
- Real browser acceptance: all 322 questions and topic counts appeared. Random Arrays challenge selected Partition into chunks, parameter 5. Correct solution passed 7/7 in the real Docker runner. Refresh restored identical problem and solution; timer continued from 12:00 to 9:20 rather than resetting. Cancelling a pending device request returned usable controls.
- Docker initially was stopped; started installed Docker Desktop and built placement-runner:local. Image ID a24d47c5c7e950e46146ebd1cb9d72c2b20874730827cd1000af784dc8d0e9bf. Backend now distinguishes unavailable engine from missing image.
- Real Qwen interview generated a backend debugging question, processed a synthetic typed answer and saved coaching feedback. The browser showed the completed session. Voice transport itself was tested with deterministic speech mocks, not a human spoken-answer accuracy study.
- In-app fullscreen was initially denied; a later start reported fullscreen through the UI. Camera initially reported busy/pending, then browser showed live preview and detected microphone input. Devices were explicitly stopped after checking. Physical device and speech behavior can vary; no end-to-end human speech transcription accuracy or recording quality claim is made.
- Browser acceptance screenshot: validation/voice-interview-acceptance.jpg (taken with devices stopped, before the final disabled-start label refinement).

## Limits and follow-up conditions

Browser recognition may send audio to a browser provider and require internet. Read-aloud locality also depends on the selected voice. The application does not upload media to its backend; it submits reviewed transcript text to local Qwen and stores the interview record. Monitor mute only mutes the local preview/recording track: use Stop listening to stop the separate recognition stream. Local/offline ASR is not installed by this change. Unsupported speech remains usable as a text interview.

Question families are parameter variants with reference-generated tests and selected independent edge checks, not independently expert-reviewed questions. Real Docker acceptance exercised one representative generated problem; it is not a real-container run of all 2,389 cases. Existing Docker restrictions remain a local development boundary, not proof against hostile code. Start serialization is process-local; multiple API workers would require a transactional active-attempt constraint. A stale run lock can be retried after five minutes; ending an attempt remains possible. Browser drafts are sessionStorage and can be lost if the tab/browser clears them.

Do not infer cheating, emotion, identity, confidence or hiring suitability from camera/audio/focus events. This work does not alter training datasets' approval status, the frozen-layer training profile or the rejected model pilot.

## Primary platform references

- https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognition — browser support and server-based recognition caveat.
- https://developer.mozilla.org/en-US/docs/Web/API/Element/requestFullscreen — fullscreen permission and transient user activation.
