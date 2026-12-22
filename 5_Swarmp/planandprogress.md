# Supervised swarm — Plan and progress

[Lab plan](../plan&progress.md) · [Supervisor](../4_Supervisor/planandprogress.md) · [Bank data](../0_DATA/planandprogress.md)

## Goal

Connect the Registry, Intent, Router and Supervisor agents to individual specialists. Build each specialist as a small independent agent with its own task, tools, loop, evidence and stop condition. Use this folder for integration and specialist lessons as they are introduced.

## Specialists to build

| Agent | Tools and lessons | Output to verify |
| --- | --- | --- |
| Document Search | Extract approved text and PDFs, add OCR for scans, chunk with source IDs and page references, index and retrieve | Ranked passages with document IDs, pages or sections and effective dates |
| Database | Inspect approved schema and use constrained read-only SQLite tools with row and time limits | Requested fields or aggregates with table and filter references |
| Loan | Request necessary application fields and use tested Python rules for EMI, debt burden ratio and eligibility | Inputs, calculation, rule references and missing fields |
| Verification | Check evidence coverage, identity, units, dates, arithmetic and conflicting sources | Supported claims and specific gaps |
| Answer | Compose from verified claims in the user's language | Concise answer with citations, clarification or a clear evidence gap |

## Integration lessons

- [ ] **Policy question.** Start with D03 and a keyword lookup. Trace one English question through the Supervisor, Intent, Router, Document Search, Verification and Answer agents. Confirm zero SQL calls.
- [ ] **Semantic and hybrid search.** Compare BM25 keyword ranking, embedding search and reciprocal rank fusion on the same passages. Try a Bangla paraphrase and an exact document ID. Introduce persistent Chroma indexing, invalidation after approved changes and visible lexical fallback if embeddings fail.
- [ ] **Difficult documents.** Test PDF pages, the D09 scan and the D08 embedded instruction. Match the applicable circular to the question date. A passage can supply evidence but cannot change the agent's task.
- [ ] **Database question.** Replace the test count with the read-only Database Agent. Verify the supplied snapshot returns 50 applications. Reject writes and avoid exposing irrelevant rows.
- [ ] **Loan question.** Reproduce a known calculation with fixed inputs. Test an unknown ID and missing inputs. Link the answer to the rules used.
- [ ] **Mixed question.** Compare application 1007's requested amount to the applicable product limit. Join evidence by product and ID. Repeat with one missing source and with a failed specialist.
- [ ] **Mixed-source regression.** Execute the [V169 proposal](../3_Router/planandprogress.md#plan-contract) and a calculation for the same applicant. Record the first route, planned steps, executed tools, evidence returned and claims supported. A missing policy cannot be replaced with a general eligibility result.
- [ ] **Evaluation.** Compare first route, retrieved evidence, correct claims, citation quality, tool access, latency and call counts with Periscope. Run the same fixtures and record model settings. Keep an independent set of new questions for final validation.

## Checkpoint

**Done when** a bilingual demonstration covers a greeting, policy, database, loan and mixed request, plus clarification and missing evidence. The trace must show bounded delegation, tool permissions and a source for every bank claim. Reproduce the results from the shared environment.

**Reference** — Periscope's `app/loaders.py`, `app/chunking.py`, `app/vector_store.py`, `app/sqlite_tools.py`, `app/loan_domain.py`, `evaluate_router.py` and `evaluate.py`.

- **2026-12-22** — Specialist roles and integration sequence planned. No swarm code or benchmarks yet. Next, sketch the evidence expected for a D03 policy question before implementing the first specialist.
