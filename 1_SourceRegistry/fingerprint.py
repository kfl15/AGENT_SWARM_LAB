import hashlib
from pathlib import Path

def fingerprint(path):
    content = path.read_bytes()
    return hashlib.sha256(content).hexdigest()

if __name__ == "__main__":
    file = Path("sample_files/policy.md")
    print("File: ", file.name)
    print("Fingerprint: ", fingerprint(file))