"""Dry runs: what the model would receive, seen by a stand-in for its API."""
import http.server
import json
import os
import subprocess
import tempfile
import threading

from .claude_process import end_group
from .trace_events import blocks


class StandIn(http.server.BaseHTTPRequestHandler):
    """Keeps each request, answers with an error."""

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if self.path.split("?")[0].endswith("/v1/messages"):
            self.server.bodies.append(body)
        said = b'{"type":"error","error":{"type":"invalid_request_error","message":"delivery check: no model here"}}'
        self.send_response(400)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(said)))
        self.end_headers()
        self.wfile.write(said)

    def log_message(self, *_):
        pass


def conversation(body):
    """[(role, text) of each block] of a request to the model; [] for any other body."""
    try:
        messages = json.loads(body)["messages"]
    except (ValueError, KeyError, TypeError):
        return []
    talk = []
    for m in messages:
        content = m.get("content")
        texts = [content] if isinstance(content, str) else [c.get("text") or "" for c in blocks({"message": m})]
        talk += [(m.get("role"), text) for text in texts]
    return talk


def dry_run(argv, cwd=None, more_env=None):
    """([`conversation` of each request that `argv` sends], its last lines). `more_env`: variables to add.
    No model is called: it talks to a server of this script and has no credential."""
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), StandIn)
    server.bodies = []
    threading.Thread(target=server.serve_forever, args=(0.05,), daemon=True).start()
    p = None
    with tempfile.TemporaryDirectory(prefix="delivery-check-") as home, tempfile.TemporaryFile("w+", errors="replace") as output:
        env = {k: v for k, v in os.environ.items() if not k.startswith(("ANTHROPIC", "CLAUDE", "CCR_", "AI_AGENT"))}
        env.update(HOME=home, TMPDIR=home, CLAUDE_CONFIG_DIR=os.path.join(home, "config"), ANTHROPIC_API_KEY="delivery-check",
                   ANTHROPIC_BASE_URL=f"http://127.0.0.1:{server.server_port}",
                   CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", NO_PROXY="127.0.0.1", no_proxy="127.0.0.1", **(more_env or {}))
        try:
            p = subprocess.Popen(argv, env=env, cwd=cwd, stdin=subprocess.DEVNULL, stdout=output, stderr=output,
                                 start_new_session=True)
            try:
                p.wait(180)
            except subprocess.TimeoutExpired:
                print("stopped after 180 s", file=output, flush=True)
        finally:
            if p:
                end_group(p)
            server.shutdown()
            server.server_close()
        output.seek(0)
        said = "\n  ".join(output.read().strip().splitlines()[-5:])
    return [talk for talk in map(conversation, server.bodies) if talk], said
