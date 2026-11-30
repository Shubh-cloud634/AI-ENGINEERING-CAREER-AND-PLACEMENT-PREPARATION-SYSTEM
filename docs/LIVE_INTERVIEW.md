# Live interview and coding controls

## Starting an interview

Choose role, type, question count and speech language. Voice mode is enabled by default and disclosed before Start: browser speech services may send audio/text to their provider and may require internet. Disable it for a text-only session. Start AI interview requests fullscreen and camera/microphone access. These permissions remain controlled by the browser.

The interviewer reads its question, then listening begins. Speak for up to two minutes per capture, choose Stop listening, review/edit the transcript, and Send answer for feedback. Qwen processes the reviewed text locally and produces feedback and the next question. Replay question stops the previous speech capture first. Missing browser speech support, permission errors and network errors leave the text box available. English and Hindi speech settings are included; Hinglish recognition quality is browser-dependent.

## Shared monitoring

Both interview and coding sessions use PracticeEnvironment and InterviewMonitor. Live camera preview and microphone volume are local. Choose device mode and inputs before starting; stop devices before switching. Camera/mic tracks, Web Audio contexts and voice capture are cleaned up when the session ends or the page unmounts. A pending permission request can be cancelled; late permission results are discarded. Devices cannot be restarted from an ended controlled session.

Preview mute affects only the monitoring track. Speech recognition uses its own capture: Stop listening stops that stream. No emotion, identity, confidence or hiring inference is performed. Recording is separately opt-in, browser-local, bounded at ten minutes/about 40 MB, and can be replayed/downloaded/discarded. Leaving the page clears it.

Fullscreen is requested on Start/Resume and can be retried from Enter fullscreen. Browser restrictions may reject it; Escape remains available. Tab/window focus changes and fullscreen events appear in local session activity. They are neutral self-review events, not evidence of cheating. The browser cannot inspect other windows' contents. The older standalone InterviewSessionTools module remains in source; the composed session UI now uses PracticeEnvironment.

## Timed coding

Choose one of 11 topics and Start random challenge. The bank has 322 challenges, including explicitly labelled parameter variants; see ../data/coding-practice/manifest.json. Easy/medium/hard variants get 12/22/35 minutes; the two foundational exercises get 15. The backend owns the deadline, checks ownership and problem ID, and refuses late runs. The timer continues during refresh/navigation, with active attempt and tab-local draft restoration. Ending an attempt allows another topic. Code stays editable at expiry in the current page but Run tests is disabled. Docker must be running; errors explain whether the engine or runner image is missing.

## Verification and privacy

See VOICE_CODING_VALIDATION.md for exact tests, actual browser/Docker acceptance, platform limitations and remaining physical speech checks. Camera recordings/focus events are not sent to the backend. Reviewed interview transcripts and selected resume context are sent to local Ollama and saved as private application records. Browser speech-provider transmission is a separate, disclosed boundary. These records are never automatically approved for training.
