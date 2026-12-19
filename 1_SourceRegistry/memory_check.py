import json 
from pathlib import Path

from fingerprint import fingerprint

def check_changes():
    registry = Path("registry.json")

    if registry.exists():
        saved = json.loads(registry.read_text(encoding ="utf-8"))
    else:
        saved = []

    memory = {item["name"]: item for item in saved}
    changes = []

    for file in sorted(Path("sample_files").iterdir()):
        if file.is_file() and file.suffix.lower() in {".txt", ".md"}:
            if file.name not in memory:
                changes.append(f"{file.name} : new")
            elif fingerprint(file) != memory[file.name].get("fingerprint"):
                changes.append(f"{file.name} : changed")


    current_names = {
        file.name for file in Path("sample_files").iterdir()
        if file.is_file() and file.suffix.lower() in {".txt", ".md"}
    }

    for name in memory:
        if name not in current_names:
            changes.append(f"{name}: deleted")


    return changes


if __name__ == "__main__":
    print("changes: ", check_changes())