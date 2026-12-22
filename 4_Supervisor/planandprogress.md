# Supervisor Agent — Plan and progress

[Lab plan](../plan&progress.md) · [Router](../3_Router/planandprogress.md) · [Swarm](../5_Swarmp/planandprogress.md)

## Goal

Own the user's task from request to verified answer. Delegate to individual agents and decide what happens after each observation. Learn to separate model decisions from the Python harness that enforces them.

## First exercise

Use a test Intent Agent and Router Agent for “How many applications are recorded?” Let a test Database Agent return a count with a source reference. Inspect the delegation order and stop condition. Repeat with a timeout. Label simulated outputs clearly.

## Handoff test for application 1022

Use the [Intent result](../2_Intent/planandprogress.md#intent-contract) and [Router proposal](../3_Router/planandprogress.md#plan-contract) as paired fixtures. Load the original question and approved catalog version into request state. Confirm the plan covers the original goals and IDs before dispatch. Only a ready plan can run. Keep the one optional chat planner call inside the request budget.

For the guarantor question, run the record step first and bind its product to the policy search. Require both sources before verifying the comparison. Remove the rule, swap the applicant ID and inject an unauthorized tool in three separate tests. Each must fail at the relevant check. Then change the request to an EMI calculation for the same applicant and verify the plan changes.

## Lessons

- [ ] Create request state with a task ID, objective, catalog version, plan, completed steps, outstanding evidence, errors and remaining budget.
- [ ] Implement a short loop that selects the next agent, dispatches a task, validates its result and updates state. Start with a fixed order. Compare with bounded model-assisted planning.
- [ ] Build the harness around the loop. Check each tool against the agent's permissions and the task's narrower permissions. Enforce argument checks, timeouts, step limits, retry limits and repeated-action detection. Expose only approved MCP tools.
- [ ] Track dependencies. A product-specific lookup can depend on a record lookup. Independent searches can run concurrently later. Merge by task ID and keep source references attached.
- [ ] Pause registry writes for human review. Test rejection, stale approval and restart. Keep catalog maintenance separate from ordinary questions.
- [ ] Delegate verification and answer preparation. Check the final response against verified evidence. Handle clarification, missing evidence, failed tools and conflicting results explicitly.

## Checkpoint

**Done when** a trace shows who chose each action, what tools were available, what came back and why the run ended. Test success, unknown action, denied tool, bad result, timeout, duplicate call and exhausted budget. Every run must stop or enter a documented waiting state.

**Reference** — Study request handling in Periscope's `app/service.py` and `app/agent.py`. Compare its single-agent loop with a supervisor delegating a limited task to a specialist.

- **2026-12-22** — Defined the supervisor and harness responsibilities. No orchestration code implemented. Next, draw the successful count trace and its timeout variant.
