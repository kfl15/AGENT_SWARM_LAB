from pathlib import Path

folder = Path("sample_files")


for item in sorted(folder.iterdir()):
    if item.is_file():
        print("name:", item.name)
        print("type:", item.suffix)
        print()
