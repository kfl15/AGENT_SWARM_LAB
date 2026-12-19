from pathlib import Path

plan = ["scan", "count"]

for step in plan:
    print("Action: ", step)

    if step == "scan":
        files = [item for item in Path("sample_files").iterdir() if item.is_file()]
        observation = [item.name for item in files]

    elif step == "count":
        observation = len(files)

    print("Observation: ", observation)
    
