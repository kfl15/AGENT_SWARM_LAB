# Intent Agent — Plan and progress

[Lab plan](../plan&progress.md) · [Bank inputs](../0_DATA/planandprogress.md) · [Router contract](../3_Router/planandprogress.md#plan-contract)

## Resume here

**2026-12-22 · Design recorded.** No Intent Agent code has been written. The learner wants to explain and demonstrate how the system understands unfamiliar wording in an interview. Start with a semantic experiment. A keyword classifier is useful only as a comparison. Preserve the learner's hands-on approach, one small Python lesson at a time.

**First lesson I1** — Contrast a borrowing limit with an amount people actually requested. Write two examples of each meaning, then embed a third paraphrase of each using local Ollama and `qwen3-embedding:0.6b`. Print the nearest examples and the gap between competing meanings. Have the learner predict the result first. This works without the chat model, PDF ingestion or SQL.

## What the agent owns

The Intent Agent answers “What does this person need to know?” The [Router](../3_Router/planandprogress.md) answers “Which available specialists can supply the evidence?” A question keeps its meaning when a database goes offline. The execution plan may change.

Use a question in English, Bangla, transliterated Bangla or a mixture. Return the original question, ranked interpretations, entities, requested operations, missing information and reasons. Keep a comparison or second question intact. Never execute SQL, calculate eligibility, grant permissions or claim that a policy is true in this step.

### Initial meaning labels

| Proposed label | Example | Distinction to preserve |
| --- | --- | --- |
| `policy_lookup` | How much can I borrow for business expansion? | Permitted amount for a purpose. D03 suggests a product, subject to verification. |
| `record_lookup` | How much did applicant 1022 request? | A value stored for one application |
| `record_aggregate` | What is the maximum requested amount? | Maximum over records, with any filters preserved |
| `loan_calculation` | আবেদনকারী ১০০৭ এর মাসিক কিস্তি কত? | Compute an installment for ID 1007. A stored existing EMI is a different fact. |
| `policy_comparison` | Does applicant 1022 need a guarantor given the amount on file? | Compare a record with a rule. Keep both evidence needs. |
| `portfolio_comparison` | Is 1022's income above the average for this branch? | Two related record operations can use the same database. |
| `conversation` | ধন্যবাদ | A social message alone requires no bank lookup. |

These are starting labels for annotation. Split or merge them based on repeated errors. An eligibility calculation is a subtype of `loan_calculation`. Represent independent requests as separate goals. “Hi, what fee applies?” still contains a policy question. “What about the limit?” may need clarification. A missing ID is a missing field, not a new intent label.

## Why embeddings alone are insufficient

The Periscope reference at `a228c71` uses five broad route labels for its example bank. This lab will label meaning separately so two questions about the same applicant can lead to different plans.

**Local diagnostic, 2026-12-22.** I sent the 36 unmodified reference examples and six existing fixture questions to the local Ollama `/api/embed` endpoint using `qwen3-embedding:0.6b` (1,024 dimensions). I normalized the vectors and averaged the two largest cosine similarities per reference label, matching the scoring idea in `SemanticRouter._match`. No phrase, schema, passage, reranker or chat signal was used.

| Reference case | Highest example score | Expected route and score | What to investigate |
| --- | --- | --- | --- |
| R1 · explicit SME ceiling | documents 0.6568 | documents 0.6568 | Explicit product |
| R2 · business expansion | documents 0.7007 | documents 0.7007 | Implicit product |
| R3 · maximum requested amount | documents 0.6464 | database 0.6270 | Database ranked third, behind hybrid 0.6395 |
| V167 · mandatory collateral | loan 0.5988 | hybrid 0.5876 | Threshold comparison |
| V169 · guarantor given amount on file | loan 0.5783 | hybrid 0.5468 | Need both a record and a rule |
| V172 · guarantee rule | loan 0.5480 | hybrid 0.5205 | Same failure in different words |

These six cases were deliberately selected for debugging. They measure a single retrieval step. They do not estimate accuracy or reproduce the full Periscope decision. R3 shows why returning just the nearest label can discard the correct candidate. V169 shows why a small score gap alone cannot reliably detect every comparison.

## Proposed processing steps

### 1. Build a versioned example collection

- Store a stable example ID, language, wording, intent, subgoals, expected entities, family and split. Include informal Banglish, spelling errors and code switching. Use the approved catalog to learn product names, document terms and schema descriptions. Exclude application rows from the index.
- Write contrasting examples with the same words and different meanings. Pair “existing monthly repayments” with “work out the new installment”, and “highest amount permitted” with “highest amount on file”. Pair eligibility with collateral and guarantor questions for the same ID.
- Separate example, calibration and blind test families **before** adding paraphrases or translations. Keep versions of one underlying question together. Reserve the published Periscope cases for regression checks.
- Cache example vectors by example content, preprocessing version and embedding model revision. Rebuild affected indexes after changes. Reject empty, nonfinite, zero-length or mismatched vectors.

### 2. Preserve the question and extract entities

Keep the original text. Create a separate Unicode-normalized search view, preserving Bengali combining marks, words that negate a condition, comparison direction and time references. Normalize Bengali digits for matching. Record raw text spans and normalized values for IDs, dates, currencies, percentages, durations and product mentions. Distinguish “application ১০০৭” from “BDT ১০০৭” and “July 2026”. Keep multiple IDs separate. Mark inferred products as candidates until supported.

If a follow-up refers to “that application”, resolve it only against unambiguous, authorized session context supplied by the Supervisor. Otherwise ask which application the user means.

### 3. Retrieve candidate meanings in parallel

| Channel | How it works | What to inspect |
| --- | --- | --- |
| Semantic | Reuse a normalized question embedding and rank examples by cosine similarity. Start with exact search over the small collection. | Nearest examples per meaning, including alternatives |
| Lexical | Use BM25 on examples and short intent descriptions. It rewards distinctive matching terms. | Exact bank terms such as DBR and guarantor |
| Phrase | Match ordered contiguous tokens in the original normalized word stream before removing stop words. Try curated bilingual aliases as a separate signal. | Spans such as “amount requested”, “allowed to borrow” and “মোট কতটি আবেদন” |

BM25 term overlap alone does not guarantee word order. Preserve phrase spans and negation separately. A phrase can support a candidate but cannot decide the result alone. Keep a trace of the original words, any expansions and which channel retrieved each example.

### 4. Combine and rerank candidates

1. Keep separate ranked lists. As a first experiment take up to ten examples per channel and retain the best semantic neighbors per label. Union by example ID. These are trial sizes.
2. Try reciprocal rank fusion for the example lists. A matching example gets `sum(1 / (60 + rank))` across lists where it appears, with ranks starting at one. Compare to semantic-only retrieval. Avoid adding raw cosine, BM25 and phrase counts because their scales differ.
3. Group by meaning. Compare the mean of the two strongest example scores per label with a best-example baseline. Cap examples per label so a large label cannot dominate by count. Preserve competing labels and the score gap. Keep distinct goals separate from mutually exclusive alternatives.
4. Test a multilingual cross-encoder reranker on a small shortlist. It reads the question and a candidate description or example together. Include a competing example with a similar ID or vocabulary. Compare ordering before and after reranking. A reranker cannot recover a candidate missing from its input.
5. Measure improvement in difficult pairs, Bangla and transliteration alongside latency and memory. Keep it only if the measured benefit justifies the cost. No reranker model has been selected or installed for this lab. On failure retain the original shortlist and record the degraded mode.

### 5. Resolve uncertainty and stop

Calibrate score floors and winner margins on labeled development questions for each scoring method. Similarity is a ranking signal, not a probability. A high score cannot hide an unexplained clause. For a clear, complete interpretation return the result immediately. If two readings remain plausible, pass both to the Router for source checks. If only the user can supply a missing detail, ask one specific question. Report unsupported requests explicitly.

Use one shared budget for optional chat-based disambiguation in the Router. The Intent Agent can propose alternatives without invoking a second chat planner. During an embedding outage expose lexical and phrase results as degraded. Abstain if meaning depends on unresolved semantic evidence.

## Intent contract

Proposed handoff for V169, with ranking scores omitted until the lab has a working scorer. The raw question stays in request state. Match references and score details belong in a separate diagnostic trace.

```json
{
  "request_id": "demo-169",
  "question": "Does applicant 1022 need a guarantor given the amount on their file?",
  "language": "en",
  "status": "ready",
  "goals": [
    {
      "intent": "policy_comparison",
      "operation": "test_guarantor_requirement",
      "needs": ["record.product", "record.requested_amount", "policy.guarantor_rule"]
    }
  ],
  "entities": {"application_ids": [1022]},
  "alternatives": ["loan_calculation"],
  "missing": [],
  "reason": "The user asks whether the recorded amount triggers a specific requirement."
}
```

Validate the schema, original question, every ID and the goal list before handoff. Status options are `ready`, `ambiguous`, `needs_input` and `unsupported`. Record degraded retrieval separately. The Router may use an alternative only when the request is ambiguous and the alternative covers the question.

## Agent loop and lessons

The harness exposes only read-only example search, phrase matching, catalog vocabulary and optional reranking. Start with Python functions, then wrap the same contracts as MCP tools. Track which searches already ran. Allow a single retrieval round, one optional rerank and a final validation step. Stop repeated calls and return the best validated result or an explicit reason to abstain.

- [ ] **I1** Run the two-meaning embedding exercise. Explain cosine similarity and inspect a wrong neighbor.
- [ ] **I2** Create grouped examples and entity tests, including amounts that look like IDs.
- [ ] **I3** Add BM25 and phrase retrieval. Print the top examples and the words responsible for each match.
- [ ] **I4** Compare semantic search, fusion and optional reranking with the same candidate pool and held-out families.
- [ ] **I5** Produce structured goals, ambiguity and missing information. Validate the V169 contract and a two-question request.
- [ ] **I6** Add bounded tool use, timeouts, trace output and a simulated embedding failure. Hand results to the Router.

## How to evaluate and explain it

Record candidate recall at 3, top intent accuracy, macro F1, multi-goal exact match, entity accuracy, unnecessary clarifications, unsupported requests answered incorrectly and median and p95 latency. Break down results by language and contrast pair. Compare phrase-only, embedding-only, combined and reranked variants on identical splits. Inspect candidate recall first when a reranker fails.

**Interview demonstration** — Show one paraphrase with little word overlap, one misleading exact match and one request needing two evidence types. For each, display the retrieved examples, entity spans, competing interpretations and the final handoff. Explain which component changed the result and where it can still fail. Only claim capabilities demonstrated by the running lab.

## Progress log

- **2026-12-22** — Reviewed Periscope's `app/intent_examples.py`, `app/semantic_router.py`, `app/schema_index.py` and the regression and challenge fixtures. Ran the six-question local embedding diagnostic above. No classifier, reranking or end-to-end lab evaluation yet. Next module task is I1.
