import subprocess
import sys

from llm import ask_llm

prompt = """
The user wants to update the source registry.

Available actions:
- run: check files and prepare a registry update for human approval
- stop: use only if the user asked to stop

Which action matches the user's request?
Reply with only: run or stop.
"""

action = ask_llm(prompt).strip().lower()
print("Agent chose: ", action)

if action == "run":
    subprocess.run([sys.executable, "workflow.py"], check=True)
elif action == "stop":
    print("Agent stopped.")
else:
    print("Guard: Invalid action. Agent stopped.")