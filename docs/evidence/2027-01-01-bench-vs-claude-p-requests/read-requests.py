"""What the model would have received, per way and per size. usage: read-requests.py REQUESTS_DIR"""
import json
import pathlib
import sys


def parts(request):
    """(role, text) of each block of the conversation, in order."""
    for message in request["messages"]:
        content = message["content"]
        blocks = [{"text": content}] if isinstance(content, str) else content
        for block in blocks:
            yield message["role"], block.get("text", "")


print("| Way and size | Rules received | Last line received | Role of the message | Place | OVERRIDE sentence | Tools | \"enough information to act\" |")
print("|---|---|---|---|---|---|---|---|")
for folder in sorted(pathlib.Path(sys.argv[1]).iterdir(), key=lambda p: (int(p.name.split("-")[1]), p.name)):
    first = folder / "0.json"
    if not first.exists():
        print(f"| {folder.name} | NO REQUEST |")
        continue
    request = json.loads(first.read_text())
    blocks = list(parts(request))
    rules = next((i for i, (_, text) in enumerate(blocks) if "- Rule 0001" in text), None)
    ask = next(i for i, (_, text) in enumerate(blocks) if "Renomme la colonne" in text)
    if rules is None:
        print(f"| {folder.name} | 0 |")
        continue
    role, text = blocks[rules]
    system = "\n".join(block["text"] for block in request["system"])
    print(f"| {folder.name} | {text.count('- Rule ')} | {'yes' if 'LASTRULE' in text else 'NO'} | {role} | "
          f"{'before' if rules < ask else 'after'} the request | {'yes' if 'OVERRIDE' in text else 'no'} | {len(request['tools'])} | "
          f"{'yes' if 'When you have enough information to act' in system else 'no'} |")
