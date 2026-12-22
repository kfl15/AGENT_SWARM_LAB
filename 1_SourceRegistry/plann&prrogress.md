# Source Registry Agent — Plan and Progress

> **Archived on 2026-12-22.** Continue in the [current Source Registry plan](planandprogress.md) and [lab roadmap](../plan&progress.md). The paths and checkpoints below describe the original sample project.

## Purpose of this file

This is the handover and progress record for the Source Registry Agent learning project. Read this file and [SOURCE_REGISTRY_NOTES.md](SOURCE_REGISTRY_NOTES.md) when continuing in a new chat. Update the progress here as work proceeds, including decisions, completed lessons, problems, and the next step.

## Project goal

Build a small Source Registry Agent that discovers files, identifies their types, reads supported content, and keeps a useful registry of the sources. Develop it gradually to learn how an agent works, eventually including a local LLM, tasks, planning, state, an agent loop, MCP, observations, memory management, verification, guardrails, a human approval gate, and a result.

The project folder is `/mnt/STUDY/2027/8_AGENTS_SWARMP/1_SourceRegistry`.

## How the user wants to learn

- **The user will type the code by hand.** Provide code in chat, one short module or lesson at a time. Do not build the whole project for them.
- Explain each basic concept in simple language, how the code works, how to run it, and what output to expect.
- Let the user understand and try each step before moving on. Answer questions and help debug their code.
- Keep the first versions simple. Add complexity and dependencies only when the relevant concept is being learned.
- The user wants to finish today: proceed quickly, precisely, and concisely, with minimal digressions. They type code by hand unless they ask for a fix.

## Starting decisions

- Start with Python's standard library and simple local files.
- Begin with a **JSON registry** because it is easy to read and write from Python. Add an Excel export later if useful; consider SQLite later for a larger collection.
- Initially store information *about* files, such as their path, name, type, size, and eventually a short description. Do not automatically copy all contents into the registry. Decide separately later whether to store summaries or extracted text.
- Start reading plain text and Markdown, then add other formats one at a time.
- Require a human to review and approve proposed registry changes before the agent saves them when that gate is introduced.
- Use small, bounded steps. Keep the LLM's suggestions subject to code checks and guardrails.

These are starting decisions and may change when the user chooses a different direction.

## Intended architecture

```text
User task
   ↓
Planner → task state and memory
   ↓
Agent loop
   ├─ LLM step
   ├─ choose and call an MCP tool
   ├─ observe the result
   ├─ verify and apply guardrails
   └─ repeat if needed, within a step limit
   ↓
Human reviews proposed registry changes
   ↓
Save approved changes → report result
```

This is the intended later architecture, not a requirement to introduce all components at once. The execution harness will eventually bring configuration, execution, limits, logging, and checks together.

## Learning plan and progress

Status: `[ ]` not started, `[~]` in progress, `[x]` complete.

- [x] **1. File scanner:** Find files in a chosen folder and show their names and extensions using Python only.
- [x] **2. Registry:** Save and read file information in JSON; learn how to avoid duplicate entries.
- [~] **3. File readers:** Read plain text and Markdown first; add PDF and other formats one at a time.
- [x] **4. Ollama connection:** Send a small piece of text to a local model and receive a description.
- [~] **5. Task and state:** Represent the user's goal and track completed work, remaining work, and errors.
- [~] **6. Simple planner:** Break a request into a few clear steps. Start with fixed steps, then experiment with model-assisted planning.
- [~] **7. Agent loop:** Choose an action, run it, observe its result, and decide what comes next. Include a maximum step count.
- [~] **8. MCP:** Learn clients, servers, and tools. Expose one simple file-related tool through MCP and connect it to the agent.
- [ ] **9. Memory:** Separate temporary task state from saved registry information; check for changed or stale files and update deliberately.
- [ ] **10. Verification and guardrails:** Check tool results, handle errors, limit folder access, and validate proposed entries.
- [ ] **11. Human gate and result:** Present proposed registry changes for approval before saving; report registered files and failures.
- [ ] **12. Harness:** Bring configuration, execution, limits, logging, and a few behavior checks together.
- [ ] **13. Excel export:** Add spreadsheet output after the JSON version and its basics are understood.

## Environment checked on 2026-12-17

- Ollama is installed at `/usr/local/bin/ollama`; `ollama --version` reported `0.22.1`.
- The Ollama server responded at `http://127.0.0.1:11434/api/tags` and listed several models, including `qwen2.5:1.5b`, `qwen2.5:0.5b`, `llama3.2:1b`, and vision and embedding models. `qwen2.5:1.5b` is the proposed starting model.
- The server and installed model list were checked; **a model generation was not yet tested**.
- `python3 --version` reported Python 3.14.4. A shared virtual environment was created at `/mnt/STUDY/2027/8_AGENTS_SWARMP/.venv` for the sibling learning projects. Activate it with `source /mnt/STUDY/2027/8_AGENTS_SWARMP/.venv/bin/activate`. Check dependency compatibility when MCP or other packages become necessary; shared packages can conflict between projects.
- These are observations from that date, not guarantees about the environment in a future session. Recheck when needed.

## Prior investigation

The user asked for an investigation of a source registry in another project. Findings are in [SOURCE_REGISTRY_NOTES.md](SOURCE_REGISTRY_NOTES.md). The original implementation is at `/mnt/STUDY/2027/5_Perisope_prep/Nodi_Bank_Loan_Desk_Assistant/ASSESMENT_PIPELINE/app/source_registry.py`. It discovers document files and SQLite databases and inspects database schemas. It is background context, not code that must be copied into this learning project.

## Progress log

- **2026-12-17:** Read the previous assessment pipeline's README, design note, source registry, and relevant call sites; saved findings in `SOURCE_REGISTRY_NOTES.md`.
- **2026-12-17:** Discussed the learning approach, checked local Ollama and Python, and agreed on the staged plan above. No project code has been written yet.
- **2026-12-17:** Created this plan and handover file.
- **2026-12-17:** Started lesson 1, the basic file scanner; awaiting the user’s practice and feedback.
- **2026-12-17:** Created a shared Python 3.14 virtual environment in the parent `8_AGENTS_SWARMP/.venv` directory.
- **2026-12-17:** The user ran the scanner successfully after syntax fixes. Starting JSON registry. User wants to finish today and prefers concise, focused lessons.

- **2026-12-17:** Verified the user’s JSON registry contains two valid entries. Started Ollama connection; file readers remain to be introduced.

- **2026-12-17:** Fixed a missing comma in `llm.py`; the user ran it successfully and received a local Ollama response. Starting file reading.

- **2026-12-17:** The user successfully read `policy.md` and summarized its content with local Ollama. The text/Markdown basics work; other formats remain.

- **2026-12-17:** Added summaries and an approval prompt to the registry; verified preview without saving. The user ran a fixed-step planner. Starting a state persistence demonstration.

- **2026-12-17:** Demonstrated saving and loading a state counter; corrected the input condition. Explained that state is overwritten and history requires a separate log. Starting an action-and-observation loop.

- **2026-12-17:** The fixed scan/count loop ran successfully. The LLM action-selection demo returned `count` for a list-files task; action validation alone does not establish correctness.

- **2026-12-17:** Introduced bounded retries and an append-only action log; user reports proceeding. Installed MCP 1.30.0 and starting an MCP server.

- **2026-12-17:** The agent successfully called the MCP scanner after a guard fallback. MCP client/server and LLM action selection are connected; registry ingestion remains separate.

- **2026-12-17:** User wants to finish a basic working agent within one hour. Prioritize connecting change detection, MCP scanning, summaries, human approval and registry save; defer additional formats and LangGraph. The current memory check compares filenames and sizes only.

- **2026-12-17:** User paused to sleep. The combined workflow was suggested but not yet written; do not claim it is complete.

- **2026-12-18:** User created the combined workflow. Fixed the approval block to run after all files are processed and tested a rejected save with temporary sample files. The workflow does not yet use the trace or real task state.

- **2026-12-18:** Verified workflow tracing and removed extra newlines. Provided the `save_state()` lesson; user paused before starting it and plans to continue tonight. Do not assume the code has been added.

- **2026-12-19:** Added workflow status and a pending proposal, then a separate approval resume script. User added filename/size freshness check; the guard has not yet been tested.

- **2026-12-19:** Verified stale-proposal handling using an isolated test; memory detects new, size-changed and deleted supported files. Added a file-count guard, basic proposal verification, result trace, and summary reuse. User ran the workflow and saved the registry.

- **2026-12-19:** Connected `run_agent.py` to the workflow; LLM selected run in a successful test. Added content fingerprints to workflow, memory check, and resume; registry was migrated and saved. An isolated same-size change test passed.

- **2026-12-19:** Added direct summaries for short texts, a 5,000-character guard in the workflow, and tracing of resume decisions. The user tested the size guard; resume rejection tracing was tested in an isolated directory. The user requested a handover for a new chat.

## Next step

The user prefers short lessons and normally types code by hand. The new `real_agent.py` runs a bounded LLM scan/finish loop with MCP scanning, basic result type checks, a repeated-scan guard, and in-memory plan/task state. After the scan task completes, it starts `workflow.py`, which scans again. The model repeatedly chose scan and the guard selected finish; the plan does not control workflow execution.

The user tested both the no-change path and a new-file proposal rejected at the human gate. `sample_files/agent_loop_test.txt` remains unregistered as of that test. Next, test approval/save through this entry point if the user chooses, then distinguish scan state from the outcome of the registry workflow. Invalid-result and error paths also need testing. The workflow still has the limitations recorded above: LLM summaries require review, resume covers approval only, and the planner is not integrated with workflow execution. Continue one small lesson at a time.

Repository root: `/mnt/STUDY/2027/8_AGENTS_SWARMP`; remote: `https://github.com/kfl15/AGENT_SWARM_LAB.git`. Generated state, trace and registry files are ignored by Git.

- **2026-12-19:** Inspected current code and started the bounded MCP agent-loop lesson.
- **2026-12-19:** User created and tested `real_agent.py` and connected it to the workflow. A new-file proposal was rejected successfully; approval/save through this entry point remains untested.
- **2026-12-19:** Pushed commit `f159e80`. Later the user added workflow status reporting and tested a rejected proposal, then added an invalid-action state; a simulated invalid action confirmed the guard reports `stopped by guard` and does not launch the workflow. These later edits and the modified sample file were not included in that push. Approval/save through `real_agent.py` remains untested; other error paths can still leave scan status `started`.
- **2026-12-19:** Moved the standalone learning scripts and older `run_agent.py` entry point into `exercises/`. The current agent and workflow dependencies remain at the project root. Exercise scripts retain their original code and relative-path assumptions; run them from the project root with `PYTHONPATH=.` when needed.
