# minimal WAAPI client over HTTP (Wwise serves POST http://127.0.0.1:8090/waapi next to the WAMP port 8080)
import json, sys, urllib.request, urllib.error
def call(uri, args=None, options=None, port=8090):
    body = json.dumps({"uri": uri, "args": args or {}, "options": options or {}}).encode()
    req = urllib.request.Request("http://127.0.0.1:%d/waapi" % port, body, {"Content-Type": "application/json"})
    try:
        return json.loads(urllib.request.urlopen(req, timeout=600).read() or b"{}")
    except urllib.error.HTTPError as e:
        return {"ERROR": e.code, "body": e.read().decode(errors="replace")[:1500]}
if __name__ == "__main__":
    print(json.dumps(call(sys.argv[1], json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}, json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}), indent=1)[:6000])
