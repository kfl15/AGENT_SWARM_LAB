import asyncio
import subprocess
import sys
import json
from pathlib import Path



from llm import ask_llm
from mcp_client import scan_files

task = "List the files in the sample folder"
observation = None
state = {
    "status": "started", 
    "step":0,
    "plan": ["scan files", "finish"],
    "completed": []
    }

for step in range(1,4):
    state["step"] = step
    prompt = f"""
    Task: {task}
    Plan: {state["plan"]}
    Completed steps: {state["completed"]}
Latest observation: {observation}

choose one action:
- scan: get the files using the MCP tool
- finish: finish after the files have been scanned

reply with one word: scan or finish

    """
    action = ask_llm(prompt).strip().lower()
    print(f"\nStep {step}: {action}")

    if action == "scan" and observation is not None:
        print("Guard: files already scanned. finishing. ")
        action = "finish"

    if action == "scan":
        try:
            observation = asyncio.run(scan_files())
            if not isinstance(observation, list):
                raise ValueError("MCP scan did not return a list")
            
            if not all(isinstance(name, str) for name in observation):
                            raise ValueError("MCP scan returned an invalid filename")



            print("Observation: ", observation)
            state["completed"].append("scan files")

        except Exception as error:
            print("MCP error:", error)
            break

    elif action == "finish":
        if observation is None:
            print("Verification failed: scan has not run. ")
        else:
            print("Verification passed: scan completed. ")
            state["status"] = "completed"
            state["completed"].append("finish")
            break

    else:
        print("Guard: invalid action. Stopping.")
        state["status"] = "stopped by guard"
        break
else:
    print("Guard: step limit reached.")

print("\nFinal state: ", state , "\n")
if state["status"] == "completed":
     print("Starting the registry workflow.")
     subprocess.run([sys.executable, "workflow.py"], check=True)
     workflow_state = json.loads(
          Path("workflow_state.json").read_text(encoding="utf-8")
     )
     print("Registry workflow status: ", workflow_state["status"])