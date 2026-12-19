import json
from pathlib import Path
from fingerprint import fingerprint

def trace(message):
    with open("trace.log", "a", encoding="utf-8") as log:
        log.write(message + "\n")

state_file = Path("workflow_state.json")
pending_file = Path("pending_registry.json")

state = json.loads(state_file.read_text(encoding="utf-8"))

if state["status"] != "awaiting approval":
    print("There is no interrupted approval to resume")
else:
    proposal = json.loads(pending_file.read_text(encoding="utf-8"))
    
    folder = Path("sample_files")
    current = {
        file.name: fingerprint(file)
        for file in folder.iterdir()
        if file.is_file() and file.suffix.lower() in {".txt", ".md"}
    }
    proposed = {item["name"]: item.get("fingerprint") for item in proposal  }

    if current != proposed:
        print("Files changed since the proposal. Run workflow.py again")
        state["status"] = "stale proposal"
        state_file.write_text(json.dumps(state, indent=2), encoding="utf-8")
        trace("Resume stopped: porposal is stale")
        raise SystemExit

    print(json.dumps(proposal, indent=2, ensure_ascii=False))

    if input("Save this porposal? (y/n): ").lower() == "y":
        Path("registry.json").write_text(
            json.dumps(proposal, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        state["status"] = "saved"
        print("Registry saved")

    else:
        state["status"] = "not saved"
        print("registry not saved")

    state_file.write_text(json.dumps(state, indent=2), encoding="utf-8")
    trace(f"Resume result: {state['status']}")