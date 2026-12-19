import json
from pathlib import Path

state_file  = Path("state.json")

if state_file.exists():
    state = json.loads(state_file.read_text())
else:
    state = {"task": "Create a source registry", "step": 1}
print("Current state: ", state)
print("\n")

if input("Move to next step? (y/n): ").lower() == 'y':
    state["step"] += 1
    state_file.write_text(json.dumps(state, indent=2))
    print("state saved")