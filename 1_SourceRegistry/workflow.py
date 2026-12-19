import asyncio
import json
from pathlib import Path

from llm import ask_llm
from mcp_client import scan_files
from memory_check import check_changes
from fingerprint import fingerprint


def trace(message):
    with open("trace.log", "a", encoding="utf-8") as log:
        log.write(message + "\n")

def save_state(status):
    state = {"task": "Update source registry", "status": status}
    Path("workflow_state.json").write_text(
        json.dumps(state, indent=2),
        encoding="utf-8"
    )

state_file = Path("workflow_state.json")

if state_file.exists():
    previous_state = json.loads(state_file.read_text(encoding="utf-8"))

    if previous_state["status"] == "awaiting approval":
        print("An approval is pending. Run python resume.py first.")
        raise SystemExit

print("Task: Update the source registry")
trace("task: Update source registry")
save_state("STARTED")

files = asyncio.run(scan_files())
print("MCP Observations: ", files)
trace(f"MCP observation: {files}")

changes = check_changes()
print("Memory Check Changes: ", changes)
trace(f"Memory check changes: {changes}")


supported_files = [
    name for name in files
    if Path(name).suffix.lower() in {".txt", ".md"}
]

if len(supported_files) > 20:
    print("Guard: more than 20 files. Stopping.")
    trace("Gurad: file limit reached")
    save_state("stopped by guard")
    raise SystemExit

if not changes:
    print("No new or size-changed files")
    save_state("no change")
    trace("Result: no changes")

else:
    source = []

    registry = Path("registry.json")
    saved = json.loads(registry.read_text(encoding="utf-8")) if registry.exists() else []
    memory = {item["name"]: item for item in saved }

    for name in files:
        path = Path("sample_files") / name

        if path.suffix.lower() not in {".txt", ".md"}:
            continue

        content = path.read_text(encoding="utf-8")
        if len(content) > 5000:
            print("Guard: File is too long: ", name)
            trace(f"Guard: file too long: {name}")
            save_state("Stopped by guard")
            raise SystemExit

        previous = memory.get(name)

        if previous and previous.get("fingerprint") == fingerprint(path):
            summary = previous["summary"]
            print("Reusing summary: ", name)
        elif content.strip() and len(content.strip()) <= 30:
            summary = content.strip()
            print("Using short text directly: ", name)
        elif content.strip():
            summary = ask_llm(
                "Summarize only the information in this text. "
                "Do not add outside facts:\n" + content
            )
            print("Created summary: ", name)

        else:
            summary = "Empty file"

        source.append({
            "name": name,
            "type": path.suffix,
            "path": str(path),
            "size_bytes": path.stat().st_size,
            "summary": summary,
            "fingerprint" : fingerprint(path),
        })

    print(json.dumps(source, indent=2, ensure_ascii=False))

    for item in source:
        if not item["name"] or not item["summary"].strip():
            print("Verification failed", item["name"])
            raise SystemExit

    print("Verification passed: all entries have names and summaries.")

    Path("pending_registry.json").write_text(
        json.dumps(source, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    save_state("awaiting approval")
    if input("Save registry? (y/n): ").lower() == "y":
        Path("registry.json").write_text(
            json.dumps(source, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        print("Registry saved")
        save_state("saved")
        trace("Result: registry saved")
    else:
        print("Registry not saved")
        save_state("not saved")
        trace("Result: registry not saved")
