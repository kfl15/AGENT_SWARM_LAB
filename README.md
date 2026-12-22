# Agent Swarm Lab

Rebuild the Nodi Bank Loan Desk Assistant as a supervised team of agents. Learn each agent separately, then trace one question through the team and check its answer against the bank sources.

Start with the [lab plan and progress](plan&progress.md). Each numbered folder has a learning plan and a checkpoint.

| Folder | Responsibility |
| --- | --- |
| [0_DATA](0_DATA/planandprogress.md) | Shared fictional bank documents and SQLite records |
| [1_SourceRegistry](1_SourceRegistry/planandprogress.md) | Discover sources and maintain an approved catalog |
| [2_Intent](2_Intent/planandprogress.md) | Understand English and Bangla questions |
| [3_Router](3_Router/planandprogress.md) | Choose specialists and tools using available evidence |
| [4_Supervisor](4_Supervisor/planandprogress.md) | Delegate tasks, enforce limits and verify results |
| [5_Swarmp](5_Swarmp/planandprogress.md) | Build specialist agents and test the full team |

## Continuing in a new chat

Read the [lab checkpoint](plan&progress.md) and the active folder plan. For semantic intent and routing, follow the [Intent Agent handoff](2_Intent/planandprogress.md#intent-contract) into the [Router Agent plan](3_Router/planandprogress.md#plan-contract). Both use the same fictional application to illustrate why a record and a policy can be needed together.

## Shared environment

From the repository root, activate the same environment for every lesson.

```bash
source .venv/bin/activate
python -m pip check
```

For a fresh checkout, first create the environment with Python 3.12 and install the lab requirements.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

The current MCP exercise uses relative paths. Run this from the root with the environment active.

```bash
(cd 1_SourceRegistry && python mcp_client.py)
```

This lists the contents of `sample_files/`. The bank integration is planned. Model-backed lessons also need Ollama and the model selected in [llm.py](1_SourceRegistry/llm.py). Check availability with `ollama list`.
