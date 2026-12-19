task = "ceate a source registry"

plan = [
    "Scan files",
    "Read and summarize files",
    "Ask for approval",
    "Save registry",
]

print("Task: ", task)
print("Plan: ")

for number, step in enumerate(plan, start = 1):
    print(f"{number}.{step}")