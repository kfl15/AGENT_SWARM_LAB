# Router Agent — Plan and progress

[Lab plan](../plan&progress.md) · [Intent handoff](../2_Intent/planandprogress.md#intent-contract) · [Supervisor](../4_Supervisor/planandprogress.md) · [Specialists](../5_Swarmp/planandprogress.md)

## Resume here

**2026-12-22 · Designed, awaiting implementation.** Build an evidence-based semantic router using the latest local Periscope V3 as the reference. Preserve the user's question and every goal. Produce an executable proposal that the Supervisor validates. The design must handle novel wording and mixed requests. A keyword switch or a fixed route per intent would miss the point of this exercise.

**First lesson RT1** — Take the Intent Agent's sample V169 result and write down the evidence that would prove each part. Compare it with “Calculate the monthly installment for application 1022.” Use the same ID. Predict the tools and the conditions that would make each plan impossible. Then repeat with the document index unavailable.

## What Periscope already does

Reference snapshot at `/mnt/data/2027/1_PERISCOPE_LAB_ASSESMENT`, branch `feature/semantic-router-v3`, revision `a228c71`. Read the local code before assuming the GitHub default branch contains V3.

| Component | Behavior inspected in the reference |
| --- | --- |
| `app/router.py` · adaptive V2 | Default mode. Weights phrases, explicit IDs, filenames and schema matches. Can use a validated model rewrite for uncertainty. |
| `app/semantic_router.py` · opt-in V3 | Embeds 36 multilingual examples and schema descriptions, caches them and embeds a question once. Uses the average of its two nearest examples per route, the strongest schema match and document hits. |
| `app/vector_store.py` | Combines Chroma cosine retrieval and BM25 passage ranks using reciprocal rank fusion with constant 60. Keeps lexical retrieval available when dense lookup fails. |
| `app/router.py` · `_semantic_plan` | Ranks available routes using example similarity, bounded lexical and passage-versus-schema adjustments, ID checks and mixed-source signals. Applies a special conversation check. |
| `app/query_planner.py` | For an uncertain supported question, offers an optional model a fixed selection of available plans plus clarification. Validates the returned choice. |
| `app/agent.py` | Executes direct, restricted or mixed paths. Semantic mode prevents a fallback from silently expanding permissions. Checks evidence types and returned citations. |

V3's reference uncertainty test includes a best score below 0.42, a top-two margin below 0.025 or strong support for an unavailable source. Those values were attached to that implementation's scoring scale. Recalibrate after changing the labels, embedding model, fusion method or reranker. None of these scores is a calibrated probability.

### The failure to fix first

The saved Periscope report `docs/v3-baseline-2026-12-22.json` records first-route matches on a 200-question challenge. The chat planner or resolver was available in the following comparison.

| Reference mode | All cases | Mixed cases | Planner or resolver calls |
| --- | ---: | ---: | ---: |
| V2 adaptive | 55/200 | 10/20 | 167 |
| V3 semantic | 138/200 | 6/20 | 64 |

V3 routed V167, V169 and V172 to a loan calculation alone. The questions ask whether recorded facts trigger specific rules. An eligibility result can be internally correct and still fail to answer them. The 30 original routing cases scored 30/30 in both modes on the recorded run. Use the harder cases to reveal failure patterns. The figures describe Periscope routing only. No swarm benchmark has run.

**Lab improvement** — Identify the evidence each subgoal requires before selecting the winning route. Discard plans that cannot supply all the required facts, even if they have the highest semantic score. Validate the evidence actually returned after execution too.

## Route vocabulary

| Route | When it fits | Minimum proposed authority |
| --- | --- | --- |
| `conversation` | Pure greeting or thanks | No bank tool |
| `documents` | Product terms, policy rules, instructions or circulars | Document Search Agent with approved passage search |
| `database` | Stored facts, aggregates or comparisons available entirely in records | Database Agent with constrained read-only queries and schema inspection if needed |
| `loan` | An identified calculation or eligibility request covered by tested loan logic | Loan Agent with a validated calculation tool and scoped input access |
| `hybrid` | Several specialists must supply distinct evidence | Only the specific agents and tools required by the subgoals |

Clarification, unsupported questions and unavailable sources are separate outcomes. A comparison between a row and a database average may stay within the Database Agent. A hybrid search inside one document index is still a documents route. An application ID identifies an entity. It does not establish that a loan calculation is requested.

## Decision procedure

### 1. Validate the handoff and snapshot

Check request ID, question, entities, goal structure and catalog version against Supervisor state. Reject mismatched evidence from another request. Ask for missing details when the user can resolve them. Keep the original meaning when a source is missing. Snapshot authorized specialists, approved documents, searchable index versions, schema and supported calculation types.

A clear greeting with no bank subgoal can finish without retrieval. For multi-part questions, keep each subgoal even when one is easier or has a higher score. If the intent is ambiguous, retain plausible interpretations for comparison.

### 2. Gather routing evidence

- **Intent evidence** — Use the ranked meanings, examples, phrase spans, entities and alternatives from Intent. Reuse the question embedding via request state when the model, preprocessing and text match. Do not embed the same input once per agent.
- **Document evidence** — Ask the Document Search Agent for a small preview of approved passages. Retrieve dense and BM25 candidates separately, preserve phrase hits and merge passage ranks by stable chunk ID. Test reranking the shortlist against the proposed subgoal. Keep document IDs, sections, effective dates, matched text and rank provenance. Preview hits can be reused if the query, access scope and index version still match.
- **Schema evidence** — Match against descriptions of approved tables and columns, including exact names and aliases. Compare “earnings” with `monthly_income` and “sum asked for” with `requested_amount`. Check the table supports the operation and filters. A matching column establishes a possible lookup only. It supplies no answer value.
- **Capability evidence** — Ask the registry or Supervisor what each specialist can actually return. A loan calculator may return EMI or eligibility without explaining an independent policy rule. Exclude capabilities that are offline, unauthorized or unsupported.

Document and schema previews can run concurrently under the Supervisor's budget. Use approved read-only search and metadata tools for this stage. Actual row reads and loan calculations occur only after delegation. Track evidence that conflicts with a candidate as well as evidence that supports it.

### 3. Build and compare candidate plans

1. Convert each goal into named evidence needs, such as a product, requested amount and applicable guarantor clause. Include the required comparison or calculation.
2. Construct a small set of plans from registered capabilities. Map every need to a producing step. Reject plans with an uncovered need, unavailable source, invented tool, changed ID, dependency cycle or excessive cost for the remaining budget.
3. For each surviving interpretation, compare support from intent retrieval, exact phrases, relevant passages, schema matches and capability fit. Record the strongest competing explanation. Avoid adding raw BM25 scores to cosine similarities or directly comparing two indexes with different score distributions.
4. Start with a transparent comparison of ranked candidates within each evidence channel. One experiment is reciprocal rank fusion over **plan rankings**, with absent signals contributing nothing. Keep this separate from example fusion in Intent and chunk fusion in Search. An optional question–plan reranker can score the remaining descriptions. Test it independently. Never let a score override missing evidence or permissions.
5. If plans cover the same goal equally well, prefer the one requiring fewer privileges and calls. Learn uncertainty thresholds from a calibration split and measure errors at different answer rates. A close tie between plans that answer different questions needs resolution.

### 4. Handle uncertainty without expanding access

| Situation | Response |
| --- | --- |
| One supported interpretation with complete coverage | Return the validated plan. |
| Plausible alternatives remain after evidence checks | Optionally ask the chat planner once to choose an existing plan ID or clarify. Give it the original question and compact evidence summaries. |
| Missing ID, unresolved product or ambiguous reference | Ask one focused question. A planner cannot supply a missing user fact. |
| Known intent but unavailable required source | Report the missing capability. Keep the goal intact. |
| Embedding failure or stale index | In strict tests stop and report the failure. In normal mode expose degraded retrieval and proceed only when remaining evidence supports every goal. |
| Invalid planner output, changed facts, timeout or exhausted budget | Reject the proposal. Clarify or report the failure with no extra tools. |

The model may only return an offered plan ID or a clarification choice. Resolve the ID against the original validated server-side plan. Reject extra fields, raw SQL, rewritten questions and supplied arguments. Use a maximum of one evidence collection round and one optional planner call for this initial design. A new question or revised catalog needs fresh validation.

## Plan contract

Proposed V169 output. Tool names are design examples. The Supervisor will compare them with registered tools before dispatch.

```json
{
  "request_id": "demo-169",
  "catalog_version": "demo-v1",
  "status": "ready",
  "route": "hybrid",
  "application_ids": [1022],
  "steps": [
    {
      "id": "record",
      "agent": "database",
      "allowed_tools": ["read_application_fields"],
      "inputs": {"application_id": 1022, "fields": ["product", "requested_amount"]},
      "provides": ["record.product", "record.requested_amount"],
      "depends_on": []
    },
    {
      "id": "rule",
      "agent": "document_search",
      "allowed_tools": ["search_documents"],
      "inputs": {"topic": "guarantor requirement", "product_from": "record.product"},
      "provides": ["policy.guarantor_rule"],
      "depends_on": ["record"]
    }
  ],
  "verify": {
    "operation": "test_guarantor_requirement",
    "required_evidence": ["record.product", "record.requested_amount", "policy.guarantor_rule"],
    "required_citations": ["record", "rule"]
  },
  "reason": "The applicable guarantor requirement depends on product and amount. A calculation alone cannot establish the clause."
}
```

The status vocabulary for a proposal is `ready`, `clarify`, `unsupported`, `unavailable` or `failed`. Only ready plans can dispatch. Keep the original question in Supervisor state keyed by request ID. Record candidate plans, evidence references, rejection reasons, retrieval mode, elapsed time and planner use in the diagnostic trace.

### Follow V169 all the way to verification

1. The Database Agent returns only the product and requested amount for the specified ID, with a source reference. The current fictional snapshot for 1022 contains PERSONAL and BDT 750,000.
2. The Document Search Agent retrieves the applicable clause from [D07 section 3](../0_DATA/documents/D07_Collateral_and_Guarantor_Guidelines.md). The Personal Loan rule applies above BDT 500,000. Check product, effective date and comparison direction. Test equality separately because “above” is strict.
3. The Verification Agent checks the actual returned ID, typed amount, applicable product and both citations. The Answer Agent explains that the requirement applies. Whether a guarantor has already been supplied is a separate question.
4. If D07 is missing, the supplied record cannot prove the rule. If only a calculation returns, mark the evidence incomplete. An invented citation, unrelated passage or wrong applicant must fail validation.

Only the Supervisor grants permissions. It intersects a proposed tool list with the agent's registered tools and the current task scope. The answer must cover each requested claim. A tool call that returned no qualifying evidence does not count as success.

## Regression pairs and acceptance checks

| Test | Expected behavior |
| --- | --- |
| R1 explicit SME ceiling and R2 business expansion | Both use documents. Show the D03 purpose match for R2. |
| R3 maximum requested amount | Find the recorded field and aggregate in SQLite. Do not use the product ceiling. |
| EMI for 1022 versus guarantor requirement for 1022 | Loan calculation versus record plus product-specific rule |
| V167, V169, V172 | Preserve the applicant ID and require both record and D07 evidence. Reject loan-only results. |
| Existing EMI versus EMI on a new loan | Stored field versus calculation |
| “Hello, how many applications are there?” | Preserve the question after the greeting. |
| Query containing a date, currency or multiple IDs | No invented applicant ID. Preserve all requested entities. |
| Missing table, failed embedding, malformed plan, misleading D08 text | A visible limitation or validated degraded path. No permission expansion. |

Use these examples for diagnosis. Build new paired cases in English, Bangla and Banglish with separate families for calibration and blind evaluation. Compare plans using both correct hand-written intent inputs and actual Intent Agent outputs to isolate upstream errors.

## Lessons and measurement

- [ ] **RT1** Map the two application 1022 questions to evidence needs. Use test capabilities and hand-written Intent results.
- [ ] **RT2** Load approved schema descriptions and passage previews. Inspect R1–R3 from Periscope's `tests/fixtures/semantic_regressions.json`. Measure which source appears in the top five passages.
- [ ] **RT3** Build, rank and validate bounded plans. Verify missing-source behavior and tool restrictions. Test the V169 JSON contract.
- [ ] **RT4** Compare semantic retrieval alone, added phrase and schema evidence, reranking and the optional planner. Record both successes and new failures.
- [ ] **RT5** Connect to the Supervisor. Force missing evidence, a wrong citation, a timeout, an unavailable index and an unauthorized tool request.
- [ ] **RT6** Evaluate first-route accuracy, macro F1, mixed-source coverage, unnecessary tool access, clarification rate, citation support, latency and model calls. Report final answer quality separately from routing.

For each run save the revision, dataset split, model and index versions, thresholds, degradation status, failures by ID and trace locations. Compare Periscope's 30 route cases, three regressions, 200 challenge questions and 11 answer cases separately. Document any route-label differences for equivalent plans. An accurate label with missing required evidence still fails the coverage check.

## Progress log

- **2026-12-22** — Inspected adaptive and semantic routing, planner permissions and citation validation in the local reference. Checked the saved results and the fictional V169 row and policy clause. Recorded the proposed handoff, evidence requirements, diagnostics and failure tests. No routing code written. Next module task is RT1.
