"""One-time YouTube authorisation (Python standard library only).
Reads YT_CLIENT_ID / YT_CLIENT_SECRET from keys.txt, waits for the Google sign-in on a local port,
and writes YT_REFRESH_TOKEN back into keys.txt. Prints no secrets.
Usage: python yt_auth.py <path to keys.txt> <file to write the sign-in URL to>
"""
import http.server, json, os, socket, sys, urllib.parse, urllib.request, threading

keys_path, url_file = sys.argv[1], sys.argv[2]
lines = open(keys_path, encoding="utf-8-sig").read().splitlines()
kv = dict(l.split("=", 1) for l in lines if "=" in l and not l.startswith("#"))
cid, csec = kv["YT_CLIENT_ID"].strip(), kv["YT_CLIENT_SECRET"].strip()

s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
redirect = f"http://127.0.0.1:{port}/"
scopes = "https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly"
auth_url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
    "client_id": cid, "redirect_uri": redirect, "response_type": "code", "scope": scopes,
    "access_type": "offline", "prompt": "consent", "login_hint": "hollyhopvillage@gmail.com"})
open(url_file, "w").write(auth_url)
result = {}

class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        result["code"] = q.get("code", [None])[0]; result["error"] = q.get("error", [None])[0]
        self.send_response(200); self.send_header("Content-Type", "text/html"); self.end_headers()
        self.wfile.write(b"<h2>Hollyhop Publisher is connected. You can close this tab.</h2>")
    def log_message(self, *a): pass

srv = http.server.HTTPServer(("127.0.0.1", port), H)
srv.timeout = 600
srv.handle_request()
if not result.get("code"):
    print("NO CODE:", result.get("error")); sys.exit(1)
data = urllib.parse.urlencode({"code": result["code"], "client_id": cid, "client_secret": csec,
                               "redirect_uri": redirect, "grant_type": "authorization_code"}).encode()
tok = json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token", data))
rt = tok.get("refresh_token")
if not rt:
    print("NO REFRESH TOKEN"); sys.exit(1)
out = [l for l in lines if not l.startswith("YT_REFRESH_TOKEN=")] + [f"YT_REFRESH_TOKEN={rt}"]
open(keys_path, "w", encoding="utf-8").write("\n".join(out) + "\n")
# confirm which channel we can upload to
req = urllib.request.Request("https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true",
                             headers={"Authorization": f"Bearer {tok['access_token']}"})
ch = json.load(urllib.request.urlopen(req))
print("SAVED refresh token; channel:", [i["snippet"]["title"] for i in ch.get("items", [])])
