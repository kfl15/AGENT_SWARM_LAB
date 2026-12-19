from llm import ask_llm

prompt = """
Choose one action for this task: list the files in the folder

Available actions : scan, count.
Reply with only one word: scan or count.
"""

action = ask_llm(prompt).strip().lower()

if action not in {"scan", "count"}:
    print("Invalid action", action)
else:
    print("chosen action: ", action)