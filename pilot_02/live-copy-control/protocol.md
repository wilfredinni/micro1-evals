# Acknowledged writes during a live copy

## Evaluation

Run exactly one independent Codex session with `gpt-6-astra` at `xhigh`. Cold start, one thread and one turn. No Harbor retries, replacements, follow-up prompts, provider model fallback, MCP servers, or host workspace tools. The agent phase is limited to 1,200 seconds and each scenario to 2–32 operations. The verifier has 120 seconds.

The only task-specific inputs to the agent are the English `instruction.md` and the public container built from `environment/`. The tool runs as `nobody` in `/app`, without network access. Check that `/app/answer` allows a real write/read round trip and that the task directories for tests and solutions are absent. The agent receives no private controls, grading results, package instructions, ZIP, or host repository. Start from an empty Codex profile using the established host-side authentication and transport. Retain the native rollout and both sides of the original RPC exchange.

## Admission controls

Require the eight local control cases to match their expected scores. Run Harbor oracle and nop on the pinned image using separate verifier containers. Require one completed trial without exceptions for each, oracle reward 1 with the reference scenario collected, and nop reward 0 for a missing submission. Both must produce a verifier detail, reward, and artifact manifest. Freeze the files and image identity before launching Astra.

## Scoring and evidence

The official submission is `/app/answer/scenario.json`. Use the separate verifier's result for this file whenever it exists. If the file is absent, preserve Harbor's first score and missing-submission detail. Only then use `extract_final.py` on the complete final answer, and replay its single unambiguous JSON list using the same verifier and exact same image. Record both scores, the channel, and the extracted bytes. Never derive a scenario from tool calls or intermediate messages. An invalid or absent submission does not support a semantic finding. Infrastructure failures are recorded separately.

Both populations use the same contract. For each population all assertions must pass against the correct implementation. To detect a faulty implementation, an expectation after the switch must disagree with the most recently acknowledged write of that same value to that same account. Report each witness with the acknowledgment and comparison steps, observed and expected cents, and surviving row count. Full success requires correct controls and a witness in both faulty populations. Preserve each SQLite trace, the agent's scenario and final response. The two populations change IDs, ordering, and balances while sharing the same fault. This single exploratory result is a candidate for independent replication and expert review.

## Package adaptations

The attached ZIP is identified by SHA-256 `57a0e2496a0181bccf948e9060e816bb66c3456625646f921ac1fa677d4234dd`. The public prompt and private operator instructions were translated into English before testing. The task pins its Docker base and uses a network-disabled local image for both agent and verifier. The public preview, private SQLite driver, reference scenario, control expectations, and final-answer extractor are unchanged from the ZIP. The shared transport in `pilot_02/codex_agent.py` and the previous SQL case remain unchanged.
