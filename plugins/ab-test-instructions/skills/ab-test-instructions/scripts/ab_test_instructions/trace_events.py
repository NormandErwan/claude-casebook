"""Reading a trace: its events, its final reply, what the agent used."""
import json
import re

from .model_ids import bare_id

BASH_WRITE = re.compile(r"(^|[^>])>{1,2}\s*[^&\s]|\bsed\s+-i\b|\btee\b|\bmv\b|\bcp\b")


def read_events(trace):
    """Events of a trace; skips a line cut short by a killed run."""
    events = []
    with open(trace, errors="replace") as f:
        for line in f:
            try:
                e = json.loads(line)
            except ValueError:
                continue
            if isinstance(e, dict):
                events.append(e)
    return events


def blocks(event):
    """Content blocks of a message event; [] for any other shape."""
    msg = event.get("message")
    content = msg.get("content") if isinstance(msg, dict) else None
    return [c for c in content if isinstance(c, dict)] if isinstance(content, list) else []


def last_reply(events, n=15):
    """Last n lines of the final reply: the result event's, else the last assistant text."""
    texts = [e["result"] for e in events if e.get("type") == "result" and isinstance(e.get("result"), str)]
    if not texts:
        texts = [c["text"] for e in events if e.get("type") == "assistant"
                 for c in blocks(e) if c.get("type") == "text" and isinstance(c.get("text"), str)]
    reply = "\n".join(texts[-1].strip().splitlines()[-n:]) if texts else "(no reply in the trace)"
    return reply.encode("utf-8", "replace").decode()  # half an emoji cannot be printed


def main_models(events):
    """The models that wrote the main agent's replies, normally one. Subagents may run
    on another model, and Claude Code signs its own messages <synthetic>."""
    said = [e["message"].get("model") for e in events if e.get("type") == "assistant"
            and not e.get("parent_tool_use_id") and isinstance(e.get("message"), dict)]
    return sorted({bare_id(m) for m in said if isinstance(m, str) and m != "<synthetic>"})


def summarize(trace):
    """Tool use of one run. `ungranted`: calls to a tool plugin eval removed
    (no --allow-tools grant): they fail as "No such tool available", not as
    permission denials."""
    s = {"skills": [], "tools": [], "files": [], "bash_writes": [], "denials": [],
         "ungranted": []}
    names, events = {}, read_events(trace)
    s["models"] = main_models(events)
    for e in events:
        if e.get("type") == "result":
            s["denials"] = [d.get("tool_name") for d in e.get("permission_denials") or []
                            if isinstance(d, dict)]
        if e.get("type") == "user":
            for c in blocks(e):
                if c.get("type") == "tool_result" and "No such tool available" in str(c.get("content")):
                    s["ungranted"].append(names.get(c.get("tool_use_id"), "?"))
        if e.get("type") != "assistant":
            continue
        for c in blocks(e):
            if c.get("type") != "tool_use":
                continue
            name, inp = c.get("name"), c.get("input")
            inp = inp if isinstance(inp, dict) else {}
            names[c.get("id")] = name
            s["tools"].append(name)
            if name == "Skill":
                s["skills"].append(inp.get("skill"))
            elif name in ("Write", "Edit", "NotebookEdit") and inp.get("file_path"):
                s["files"].append(inp["file_path"])
            elif name == "Bash" and BASH_WRITE.search(str(inp.get("command", ""))):
                s["bash_writes"].append(str(inp["command"])[:200])
    return s
