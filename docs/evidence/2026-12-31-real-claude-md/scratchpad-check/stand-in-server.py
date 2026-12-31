import http.server,sys,json,os
d=sys.argv[1]
class H(http.server.BaseHTTPRequestHandler):
    def do_POST(s):
        b=s.rfile.read(int(s.headers.get('content-length') or 0))
        if '/v1/messages' in s.path and 'count_tokens' not in s.path:
            n=len(os.listdir(d)); open(f"{d}/{n}.json","wb").write(b)
        r=json.dumps({"type":"error","error":{"type":"invalid_request_error","message":"mock"}}).encode()
        s.send_response(400);s.send_header('content-type','application/json');s.send_header('content-length',str(len(r)));s.end_headers();s.wfile.write(r)
    def do_GET(s): s.send_response(404);s.send_header('content-length','0');s.end_headers()
    do_HEAD=do_GET
    def log_message(s,*a):pass
http.server.ThreadingHTTPServer(('127.0.0.1',8765),H).serve_forever()
