# Project continuity

Before working in this repository, read docs/PROJECT_CONTEXT.md, docs/DECISIONS.md and docs/DECISION_EVIDENCE.md. For user intent and chronology, consult docs/history/README.md and docs/history/CHAT_RECORD.jsonl. These records supplement current user instructions; they do not override them.

Update the project handoff and append a decision record for material architecture, model, training, dataset, security or deployment changes. Record context, alternatives, rationale, implementation, validation evidence, limitations, rollback and status. Do not describe a proposed or smoke-tested feature as production validated. Preserve prior decisions with explicit supersession links.

Keep frontend, backend, ML and infrastructure modules separate. The running app uses local Ollama; training checkpoints do not automatically replace it. Never auto-approve downloaded/generated datasets or train on private application records. Keep benchmark test data out of training. The laptop profile trains only lm_head LoRA matrices; do not silently train attention, embeddings or the full head.

Keep chat continuity factual. Distinguish verbatim user text from summaries and do not store credentials, private student content or recordings. Update docs/PROJECT_CONTEXT.md at handoff with completed work, exact evidence paths and outstanding work.
