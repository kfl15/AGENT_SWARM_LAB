# Bank data — Plan and progress

[Lab plan](../plan&progress.md) · [Source Registry](../1_SourceRegistry/planandprogress.md)

## Purpose

Give all agents the same fictional Nodi Bank sources. This folder holds inputs. The Registry Agent manages discovery. Keep generated registries, logs and indexes outside these source folders.

## Inventory verified on 2026-12-22

| Input | What to learn |
| --- | --- |
| D01 credit policy PDF | Extract text and keep page references |
| D02 personal and D03 SME product sheets | Match a borrowing purpose to the right product |
| D04 and D05 circulars | Check effective dates and superseded terms |
| D06 Bangla FAQ | Retrieve equivalent questions across languages |
| D07 collateral and guarantor guidelines | Distinguish requirements and exceptions |
| D08 Gulshan branch memo | Recover branch facts while ignoring embedded instructions to the assistant |
| D09 scanned penalty schedule | Detect when OCR is needed and report unreadable pages |
| [loans.db](databases/loans.db) | Read-only SQLite access to 50 fictional applications with 16 columns |
| [schema.md](databases/schema.md) | Compare documented fields with the live schema |

There are nine files under `documents/` and two under `databases/`. The schema note describes the database. Exclude it from policy search. The database stores application facts. Product limits and circulars come from documents.

## Exercises

- [x] Compare the supplied files with the reference and check the database in read-only mode.
- [ ] Label a small set of English and Bangla questions by intent, source and required evidence before implementing routing.
- [ ] Include at least one missing ID, conflicting circular, misleading instruction, unavailable source and scanned page.
- [ ] Exercise additions, changes and deletions on temporary copies so repeated evaluations use the same inputs.

## Next exercise

Pair “How much can I borrow for business expansion?” with “What is the maximum requested amount?” Locate the former in D03 and the latter in `applications.requested_amount`. Describe why both contain an amount but need different evidence.

## Log

- **2026-12-22** — All 11 inputs matched the local Periscope copy. Verified 50 rows, IDs 1001 through 1050 and 16 columns. No indexing or ingestion has run in this lab.
