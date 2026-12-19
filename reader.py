from pathlib import Path
from llm import ask_llm

file = Path("sample_files/policy.md")
content = file.read_text(encoding="utf-8")

summary = ask_llm("Summarize this file in one sentence: \n" + content)

print("File: ", file.name)
print("Content: ", content)
print("Summary: ", summary)

