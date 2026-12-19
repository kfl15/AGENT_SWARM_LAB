import json
from pathlib import Path
from llm import ask_llm


folder  = Path("sample_files")
sources = []

for item in sorted (folder.iterdir()):
    if item.is_file() and item.suffix.lower() in {".txt", ".md"}:
        content = item.read_text(encoding="utf-8")

        if content.strip():
            summary = ask_llm("Summarize in one sentence:\n" + content)
        else:
            summary = "Empty file"


        sources.append({
            "name": item.name,
            "type" : item.suffix,
            "path" : str(item),
            "size_bytes": item.stat().st_size,
            "summary": summary,
                               

        })

print(json.dumps(sources, indent=2, ensure_ascii=False))

approval = input("Save this registry? (Y/N): ")
if approval.lower() == "y":
    with open("registry.json", "w", encoding="utf-8") as file:
        json.dump(sources, file, indent=2, ensure_ascii=False)
    print(f"Saved {len(sources)} files to registry.json")
else:
    print("Registry not saved")
