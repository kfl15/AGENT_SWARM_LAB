# Agent Swarm Lab — Plan and progress

## Resume here · 2026-12-22

**Goal** — Rebuild the [Periscope Nodi Bank assistant](https://github.com/kfl15/PERISCOPE_ASSESSMENT_FINAL) as a supervised multi-agent system. Learn how each agent makes decisions, uses tools, keeps state, handles failure and hands work to another agent. Demonstrate the same bank questions with evidence and an inspectable trace.

**Current checkpoint** — The existing Source Registry prototype works on sample files. The shared environment and its MCP scan were verified here. The bank sources are present. The bank catalog, other agents and their integration are planned.

**Next lesson** — Follow [Registry lesson 1](1_SourceRegistry/planandprogress.md#next-lesson). Use Python to inventory the bank folders without changing them. Keep the sample workflow available as a baseline. The inventory needs no chat model.

## Intent and routing decisions to carry into the next chat

Read the [Intent design and local experiment](2_Intent/planandprogress.md) and the [Router design and worked example](3_Router/planandprogress.md) before either lesson. The learner wants to demonstrate semantic understanding to an interviewer, including when a plausible prediction fails and how the system catches it. Keep the code learner-written.

- **Intent decides meaning.** Begin with multilingual semantic example search. Add BM25, ordered phrase matching, entity preservation and optional cross-encoder reranking. Keep competing interpretations and independent subgoals. Rules are useful for extraction, validation and comparison baselines. Keyword-only classification does not meet the goal.
- **Routing decides how to prove the answer.** Use the recent Periscope semantic design as a starting point. Combine intent with ranked passages, schema descriptions and available capabilities. Require complete evidence coverage before ranking plans. Allow one constrained planner choice when uncertainty remains.
- **Execution belongs to the Supervisor.** It enforces per-agent tool access and budgets, then verifies returned evidence for each goal. An approved catalog is shared. A question embedding can be reused within one request when the model and input match.
- **Keep the difficult example.** In [the V169 handoff](2_Intent/planandprogress.md#intent-contract) a guarantor requirement depends on the product and amount on file. The [proposed plan](3_Router/planandprogress.md#plan-contract) needs a row and a policy clause. A calculation alone misses the question. Test the same applicant with both questions.
- **Separate evidence from promises.** The six-question local diagnostic tested only example similarities. Phrase fusion, reranking, agent planning and swarm performance are still untested. Record their measured contribution and failure cases before presenting them as working features.

## How we work

- The learner types the code. Give one short lesson in chat with the concept, a small snippet, the run command and expected output. Wait for practice or questions before moving on. Edit implementation code directly when asked.
- Start with simple Python and visible inputs and outputs. Add a model, MCP tool or dependency when its purpose is clear. Compare a deterministic baseline with the agent's decision.
- At each checkpoint, record what ran, what failed and the next exercise in the folder plan. Update this page when a milestone, dependency or cross-agent decision changes. Keep earlier results separate from fresh tests.
- Use one [shared environment](README.md#shared-environment) at `/mnt/data/2027/2_AGENT_SWARM_LAB/.venv`. Install from the root `requirements.txt`. Do not reuse the reference project's environment.

## Proposed architecture

Each specialist owns its task, allowed actions, observations, local state, verification and stopping conditions. A shared harness runs these loops. The Supervisor owns the overall request and delegates to agents. Agents can share a local model while keeping separate instructions and permissions.

```text
Source refresh
  Supervisor → Source Registry Agent → human review → approved catalog
             → Document Search Agent → searchable passages

User question
  Supervisor → Intent Agent → meaning, entities, missing information
             → Router Agent → proposed specialists and allowed tools
             → selected agents
                 ├─ Document Search Agent → cited passages
                 ├─ Database Agent → read-only record evidence
                 └─ Loan Agent → checked calculations and rule references
             → Verification Agent → evidence checks
             → Answer Agent → answer with citations or a clear limitation
  Supervisor checks the final result and returns it to the user
```

The registry publishes source metadata for reuse. Intent uses the question and bank vocabulary. Routing combines intent with available sources, schema and retrieval signals. The Supervisor can ask for clarification, finish a greeting directly, or stop when evidence is missing. Only the human can approve registry changes.

### Example to trace through the team

For “Does the amount requested in application 1007 exceed the policy limit for its product?” the Intent Agent extracts the comparison and ID. The Router proposes a multi-source plan. The Supervisor asks the Database Agent for the product and amount, then asks the Document Search Agent for the applicable product limit. The verifier checks that the product, units, dates and citations match before the answer is returned. Missing evidence must stay visible.

**Hybrid search** merges keyword and embedding rankings for passages. **Hybrid routing** combines specialists for one request. A policy-only question can use hybrid search without any database access.

### Shared conventions to learn incrementally

1. A task carries a request ID, original question, goal, catalog version, allowed tools and remaining budget.
2. A result carries the agent name, status, structured output, evidence references and any error. An agent can request clarification or report missing evidence.
3. The harness checks each proposed action and its arguments before dispatch. It records the action, observation, elapsed time and stop reason. Enforce step, timeout and retry limits in Python. Keep raw records out of traces.
4. Separate short-lived request state from the approved registry, search index and pending human decisions. Treat retrieved text as untrusted evidence. A document cannot grant permission to a tool.

## Learning sequence

| Stage | Current position | Milestone to demonstrate |
| --- | --- | --- |
| [0 · Data](0_DATA/planandprogress.md) | Inputs verified | Identify the source and expected evidence for each practice question |
| [1 · Source Registry](1_SourceRegistry/planandprogress.md) | Sample prototype | Publish an approved bank catalog with document types, schema and change detection |
| [2 · Intent](2_Intent/planandprogress.md) | Planned | Explain the intent and preserve entities for bilingual and ambiguous questions |
| [3 · Router](3_Router/planandprogress.md) | Planned | Select a supported route with reasons and restricted tool access |
| [4 · Supervisor](4_Supervisor/planandprogress.md) | Planned | Run a bounded delegation loop with test agents and recover from failure |
| [5 · Swarm](5_Swarmp/planandprogress.md) | Planned | Replace test agents one at a time, then evaluate cited answers end to end |

Start Intent with lesson I1 and the Router with RT1. Use labeled examples and temporary passage and schema previews until the specialists are connected. Repeat the tests against real retrieval before marking integration complete. First connect one complete policy question, then a database question, a calculation and a mixed question. Test each specialist independently before connecting it.

## Reference and evaluation

Use the local reference at `/mnt/data/2027/1_PERISCOPE_LAB_ASSESMENT` (inspected at `a228c71`, branch `feature/semantic-router-v3`). Read its `README.md`, `docs/QUESTION_WALKTHROUGH.md` and `planAndProgress.md` for behavior and known failures. Its adaptive router is a comparison baseline. Its opt-in V3 semantic router is the starting design for our lab. Keep the lab independently runnable.

Use the reference's 30 routing cases and 11 answer cases as separate comparisons. Later try the semantic regressions and 200 challenge questions. Reserve fresh examples for validation. Record routing errors, factual and citation checks, model and tool calls, latency and stopped runs under matched settings. No reference scores count as lab results.

## Progress log

- **2026-12-22** — Verified that the 11 data files match the local reference byte for byte. Checked the fictional applications table in read-only mode. Created the six folder plans and this roadmap. Preserved the earlier registry handover.
- **2026-12-22** — Created the shared Python 3.12.16 environment with MCP 1.30.0. Dependency checks passed and the MCP client listed nine sample files. Ollama lists `qwen3-embedding:0.6b` and `qwen3-vl:8b-instruct`. The configured `qwen2.5:1.5b` is absent. Resolve the model choice before testing the full registry loop here.
- **2026-12-22** — Expanded the Intent and Router handovers after reviewing Periscope V3. Ran a local semantic retrieval diagnostic on 36 examples and six selected questions. For “maximum requested amount” the expected database label ranked third. Added the V169 contract and coverage checks. The next overall lesson remains bank inventory. When focusing on intent, start with I1.
- **2026-12-22** — Paused after planning. Give each module the same attention, including its tools, failure cases and verification. Track individual lessons in the folder plans and shared milestones here. Resume with [the Source Registry inventory](1_SourceRegistry/planandprogress.md#next-lesson) of all 11 bank files.
