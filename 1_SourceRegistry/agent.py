import asyncio
from mcp_client import scan_files
from llm import ask_llm

prompt = """ 
Task: List the files in the folder.
Choose one action : scan or count.
Reply with only one word.

 """


action = ask_llm(prompt).strip().lower()
print("Action....", action)

for step in range(1,3):
    print(f"\nStep {step}")
    print("Action: ", action)
    with open("trace.log", "a", encoding="utf-8") as log:
        log.write(f"step {step}: action={action}\n")



    if action not in {"scan", "count"}:
        print("Guard: invalid action; using scan")
        action = "scan"
        continue

    files = asyncio.run(scan_files())

    if action == "scan":
        print("Observation", files)
        with open("trace.log", "a", encoding="utf-8") as log:
            log.write(f"observation={files}\n")
        print("Verification: task complete")
        break
    
    print("Observation: ", len(files))
    print("Verification: files were not listed")
    action = "scan"

else:
    print("guard: step limit reached")

