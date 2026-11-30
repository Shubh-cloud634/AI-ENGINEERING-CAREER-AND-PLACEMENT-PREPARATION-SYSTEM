# Conversation continuity record

This is a curated decision-relevant record, not a complete chat export. `CHAT_RECORD.jsonl` distinguishes verbatim user messages visible in the current conversation from reconstructed summaries. Earlier turns were compacted; unavailable messages/tool output are not fabricated. Dates without a reliable original date are null; times are not invented. Existing user-provided reference chats remain in ../references/architecture-chat.txt and ../references/project-report-chat.txt. Those files are requirements references, not a verbatim export of this development chat.

Do not store passwords, cookie tokens, private resume text, model credentials, device recordings or hidden reasoning here. Record decisions, requested outcomes, implementation facts and evidence instead. This filesystem record helps future sessions recover context but does not guarantee that every future assistant automatically reads it. Root AGENTS.md explicitly points future project work to the handoff.

Append new decision-relevant requests and outcomes, preserving previous entries. Mark corrections explicitly instead of silently rewriting history. Use PROJECT_CONTEXT.md for current truth, DECISIONS.md for decision IDs, DECISION_EVIDENCE.md for rationale, and validation reports for observed results.
