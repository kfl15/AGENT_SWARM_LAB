import json
from urllib.request import Request, urlopen


def ask_llm(prompt):
    data = {
        "model" : "qwen2.5:1.5b",
        "prompt" : prompt,
        "stream" : False,

    }

    request = Request(
        "http://127.0.0.1:11434/api/generate",
        data=json.dumps(data).encode("utf-8"),
        headers={"Content-Type" : "application/json"},
    )

    with urlopen(request, timeout=120) as response:
        result = json.load(response)

    return (result["response"])

