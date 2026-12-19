# Source Registry: findings from the assessment pipeline

## Purpose

`SourceRegistry` is the pipeline's in-memory inventory of local document files and SQLite databases. It discovers available sources and inspects database schemas so the rest of the application can decide which source and tool to use. It does **not** load document contents, build the search index, answer questions, or execute general SQL queries; other components handle those jobs.

The main implementation is [`app/source_registry.py`](/mnt/STUDY/2027/5_Perisope_prep/Nodi_Bank_Loan_Desk_Assistant/ASSESMENT_PIPELINE/app/source_registry.py). The wider context comes from the pipeline's [README](/mnt/STUDY/2027/5_Perisope_prep/Nodi_Bank_Loan_Desk_Assistant/ASSESMENT_PIPELINE/README.md), [design note](/mnt/STUDY/2027/5_Perisope_prep/Nodi_Bank_Loan_Desk_Assistant/ASSESMENT_PIPELINE/DESIGN_NOTE.md), and [architecture and runbook](/mnt/STUDY/2027/5_Perisope_prep/Nodi_Bank_Loan_Desk_Assistant/ASSESMENT_PIPELINE/ARCHITECTURE_AND_RUNBOOK.md). The design note primarily describes Router V2; the registry is part of the existing foundation it uses.

## Where it fits

```text
Configured document and database folders
                 |
       SourceRegistry.refresh()
         /                  \
Document paths        Database IDs, paths, schemas
     |                   /          \
Load and index      Router       SQLite/loan tools
     \                   |           /
      ------> agent produces a grounded answer
```

The defaults are `data/documents/` and `data/databases/`, configurable through `DOCUMENTS_DIR` and `DATABASES_DIR` in [`app/config.py`](/mnt/STUDY/2027/5_Perisope_prep/Nodi_Bank_Loan_Desk_Assistant/ASSESMENT_PIPELINE/app/config.py). The registry itself is not persisted; it is rebuilt from the filesystem. The Chroma document index is a separate persistent component.

## Data held by the registry

| Field | Type | Contents |
| --- | --- | --- |
| `documents_dir`, `databases_dir` | `Path` | Directories to scan. |
| `documents` | `list[Path]` | Sorted paths of discovered, supported document files. |
| `databases` | `dict[str, DatabaseSource]` | Database ID mapped to its path and inspected schema. |

`DatabaseSource` is a frozen dataclass with `source_id`, `path`, and `schema`. The schema maps each table or view name to a list of dictionaries with `name` and `type` for each column. The frozen dataclass prevents reassignment of its fields, but its nested dictionary and lists remain mutable.

## Discovery and schema inspection

Calling `refresh()`:

1. Creates the two configured directories if needed.
2. Uses `discover_documents()` in [`app/loaders.py`](/mnt/STUDY/2027/5_Perisope_prep/Nodi_Bank_Loan_Desk_Assistant/ASSESMENT_PIPELINE/app/loaders.py) to recursively find supported files, with case-insensitive extension matching and sorted paths. Supported extensions are PDF, TXT, MD, LOG, CSV, TSV, JSON, HTML/HTM, DOCX/DOC, XLSX/XLS, PPTX, PNG, JPG/JPEG, and WEBP. Discovery does not guarantee that a file can be loaded; some formats need optional software or vision configuration.
3. Clears the database inventory and recursively scans for `.db`, `.sqlite`, and `.sqlite3` files in sorted path order.
4. Builds a database ID from the filename stem: replace runs of characters other than ASCII letters, digits, `_`, and `-` with `_`, trim leading/trailing underscores, lowercase, and use `database` if the result is empty. When an ID is already used, append `_2`, `_3`, and so on until unique.
5. Opens each database using SQLite URI `mode=ro`. It reads non-internal tables and views from `sqlite_master`, ordered by name, and uses `PRAGMA table_info` to capture column names and declared types. `quote_identifier()` doubles embedded double quotes and quotes the identifier for the PRAGMA. The connection closes in a `finally` block.

For example, `Business Loans.db` gets the ID `business_loans`; a subsequent file with the same normalized stem may get `business_loans_2`. IDs are assigned based on the current sorted set of paths, so adding or removing colliding filenames can change which file receives a suffix.

## Registry interface

| Method | Result |
| --- | --- |
| `refresh()` | Rescans documents and databases and inspects database schemas. |
| `get_database(source_id)` | Returns the matching `DatabaseSource`; raises `KeyError` listing available IDs if unknown. |
| `database_catalog()` | Returns JSON-friendly entries containing `database_id`, `filename`, and `tables` with their column metadata. |
| `schema_prompt()` | Returns readable schema text for all databases, or `No SQLite databases are loaded.` |
| `DatabaseSource.schema_text()` | Formats one database's ID, filename, tables, and columns for humans or a model. |

A minimal use looks like this:

```python
from pathlib import Path
from app.source_registry import SourceRegistry

registry = SourceRegistry(Path("data/documents"), Path("data/databases"))
registry.refresh()
print(registry.documents)
print(registry.database_catalog())
print(registry.schema_prompt())
```

Run this from the assessment pipeline root with its environment configured. The constructor only records the paths; discovery starts when `refresh()` is called.

## How the pipeline uses it

- [`AssistantService`](/mnt/STUDY/2027/5_Perisope_prep/Nodi_Bank_Loan_Desk_Assistant/ASSESMENT_PIPELINE/app/service.py) creates and refreshes the registry at initialization, again during ingestion, and before answering a question. Ingestion uses discovered document paths to load, chunk, and index content. Health information exposes discovered document names and database IDs.
- [`QueryRouter`](/mnt/STUDY/2027/5_Perisope_prep/Nodi_Bank_Loan_Desk_Assistant/ASSESMENT_PIPELINE/app/router.py) uses database availability, schema terms, and document filenames as routing evidence. For an unclear question, its optional resolver also receives document names and `schema_prompt()`. The router then determines the strategy and allowed tools.
- [`AssessmentAgent`](/mnt/STUDY/2027/5_Perisope_prep/Nodi_Bank_Loan_Desk_Assistant/ASSESMENT_PIPELINE/app/agent.py) exposes `database_catalog()` through the database inspection tool and passes the registry to other components.
- [`ReadOnlySQLiteTool`](/mnt/STUDY/2027/5_Perisope_prep/Nodi_Bank_Loan_Desk_Assistant/ASSESMENT_PIPELINE/app/sqlite_tools.py) resolves a database ID with `get_database()`, validates SQL, opens the selected database read-only, and applies row and time limits. Those query protections belong to the tool, not to the registry.
- [`LoanDomainService`](/mnt/STUDY/2027/5_Perisope_prep/Nodi_Bank_Loan_Desk_Assistant/ASSESMENT_PIPELINE/app/loan_domain.py) refreshes the inventory and prefers a database named `loans` with an `applications` table, otherwise selecting the first registered database with that table.
- [`preflight.py`](/mnt/STUDY/2027/5_Perisope_prep/Nodi_Bank_Loan_Desk_Assistant/ASSESMENT_PIPELINE/preflight.py) uses the registry to report discovered source counts.

A newly added database can be discovered on the next answer without rebuilding document embeddings. A newly discovered or changed document, however, still needs ingestion to update the separate search index; refreshing the registry alone does not index it.

## Practical limitations and observations

- It handles local files and SQLite, not remote services, APIs, other database engines, or a persistent central catalog.
- Discovery is based on filename extensions; it does not verify document content at discovery time. A corrupt or unreadable SQLite file can cause `refresh()` to raise because schema inspection has no per-file error handling. The database dictionary is cleared and populated during the scan, so a failed refresh can leave it partially rebuilt.
- Database schema metadata contains table/view and column names and declared types, but not keys, relationships, constraints, descriptions, or row counts. This limits the context available for routing and SQL generation.
- Database IDs derive from filenames and collision order, rather than durable identifiers. Document entries are paths and have no separate registry ID or source metadata record.
- Each refresh rescans directories and reinspects every database. The service refreshes on each answer, and the loan service may refresh again, which is simple but can become costly as the source collection grows.
- Read-only SQLite opening protects schema inspection from writing through that connection. It is not a complete authorization or access-control system for sources.

## Tests and evidence

[`tests/test_sqlite_tools.py`](/mnt/STUDY/2027/5_Perisope_prep/Nodi_Bank_Loan_Desk_Assistant/ASSESMENT_PIPELINE/tests/test_sqlite_tools.py) creates a temporary database, refreshes the registry, and verifies a read with citation plus rejection of mutation and multiple statements. Other agent, router, and loan-domain tests exercise or mock the registry. I did not find a dedicated `test_source_registry.py`; the findings above are based on reading the implementation and its call sites, not on a new test run.
