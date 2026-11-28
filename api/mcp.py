"""Swiggy Builders Club — the OFFICIAL Swiggy API (MCP over HTTPS).

Verified live 2026-11-28 (no credentials needed for these checks):
  GET  https://mcp.swiggy.com/.well-known/oauth-authorization-server -> 200
       issuer https://mcp.swiggy.com/auth, authorize/token/register endpoints,
       scopes mcp:tools/mcp:resources/mcp:prompts, PKCE S256, grant types
       authorization_code + refresh_token.
  POST https://mcp.swiggy.com/auth/register (Dynamic Client Registration,
       public flow, no user data) -> 201, client_id "swiggy-mcp".
  POST https://mcp.swiggy.com/food tools/list without a token -> 401
       {"error": "invalid_token"} (endpoint is live and guarded).
  Docs: https://mcp.swiggy.com/builders/llms.txt (60+ tools across Food,
  Instamart, Dineout, Scenes). Food tools include get_food_orders,
  get_food_order_details, search_restaurants, get_restaurant_menu,
  place_food_order, get_addresses — this is the sanctioned replacement
  for the private dapi endpoints, and the ONLY working server-side path
  to real order history: a Toing profile.swiggy.com login is NOT a
  Swiggy web session, so /dapi/order/all always answers session_expired
  for it (verified with two real logins), and no Toing profile orders
  endpoint exists (10 candidate paths under profile.swiggy.com/api/v3/app
  all returned 404 on 2026-11-28).

Auth flow (OAuth 2.1 + PKCE, user completes it in their own browser on
Swiggy's own consent screen — phone + OTP there):
  1. Frontend generates a PKCE verifier + S256 challenge (crypto.subtle),
     keeps the verifier in its own localStorage, and asks this backend
     for the authorize URL (action "auth_url").
  2. User opens the URL, logs in on Swiggy's consent screen. Swiggy
     redirects to /api/mcp_callback?code=...&state=... — that page shows
     the code and tells the user to paste it back into the Mini App
     (the Telegram WebView and the external browser do not share storage,
     so the code travels by copy-paste, exactly like the manual-OTP
     pattern the app already uses).
  3. Frontend exchanges the code (action "token", with its verifier).
     The access token (JWT, ~5-day TTL, no refresh token in v1) is stored
     ONLY in the user's own device localStorage, never on this server,
     never logged, never returned except to the caller that supplied the
     code.
  4. Frontend calls Swiggy tools through action "call" (or "tools" to
     list them). The token is sent to Swiggy as a Bearer token; this
     backend never stores it.

This backend never places orders, never handles payments, and never
sees the user's phone number or OTP. Order placement tools are NOT
exposed here — checkout stays in the phone browser exactly as before.
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler

sys.path.insert(0, os.path.dirname(__file__))
from _lib import http_json, proxy_override_from_headers, read_json_body, send_json

MCP_BASE = "https://mcp.swiggy.com"
CLIENT_ID_FALLBACK = "swiggy-mcp"
REDIRECT_URI = "https://toing-orderbot.vercel.app/api/mcp_callback"
SERVERS = ("food", "im", "dineout", "scenes")


def _direct_post(url, data_bytes, headers, timeout=25):
    """One direct POST (no proxy): mcp.swiggy.com answers plain urllib
    fine (verified live: unauthenticated tools/list -> 401 JSON)."""
    req = urllib.request.Request(url, data=data_bytes, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", "replace")
            try:
                parsed = json.loads(raw) if raw else None
            except Exception:
                parsed = None
            return resp.status, parsed, raw
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
        try:
            parsed = json.loads(raw) if raw else None
        except Exception:
            parsed = None
        return e.code, parsed, raw
    except Exception as e:
        return None, None, "NETWORK: %s: %s" % (type(e).__name__, e)


def _parse_rpc(raw):
    """Parse a JSON-RPC response, plain JSON or SSE (text/event-stream).
    Returns (result_dict_or_None, error_str_or_None)."""
    if not raw:
        return None, "Swiggy MCP se khaali response aaya"
    txt = raw.strip()
    if txt.startswith("{"):
        try:
            d = json.loads(txt)
        except Exception:
            return None, "Swiggy MCP se ajeeb response aaya"
        if isinstance(d, dict) and d.get("error"):
            return None, str(d["error"].get("message") or d["error"])
        return d.get("result") if isinstance(d, dict) else d, None
    # SSE: take the last data: line that parses as a JSON-RPC message
    last = None
    for line in txt.splitlines():
        line = line.strip()
        if line.startswith("data:"):
            try:
                last = json.loads(line[5:].strip())
            except Exception:
                continue
    if isinstance(last, dict):
        if last.get("error"):
            return None, str(last["error"].get("message") or last["error"])
        return last.get("result"), None
    return None, "Swiggy MCP se ajeeb response aaya"


def _register_client(proxy_override=None):
    """Dynamic Client Registration (public, documented). Returns the
    client_id Swiggy issues, or the verified fallback "swiggy-mcp"."""
    status, data, _raw, _h = http_json(
        "POST", "%s/auth/register" % MCP_BASE,
        headers={"Content-Type": "application/json"},
        body={"client_name": "Toing Pro Mini App",
              "redirect_uris": [REDIRECT_URI],
              "grant_types": ["authorization_code"],
              "response_types": ["code"],
              "scope": "mcp:tools",
              "token_endpoint_auth_method": "none"},
        timeout=20, proxy_override=proxy_override)
    if isinstance(data, dict) and data.get("client_id"):
        return str(data["client_id"])
    return CLIENT_ID_FALLBACK


def _auth_url(code_challenge, state, proxy_override=None):
    client_id = _register_client(proxy_override)
    q = urllib.parse.urlencode({
        "response_type": "code",
        "client_id": client_id,
        "redirect_uri": REDIRECT_URI,
        "code_challenge": code_challenge,
        "code_challenge_method": "S256",
        "state": state or "",
        "scope": "mcp:tools",
    })
    return "%s/auth/authorize?%s" % (MCP_BASE, q), client_id


def handle(body, proxy_override=None):
    action = str((body or {}).get("action") or "").strip()
    if action == "auth_url":
        challenge = str(body.get("codeChallenge") or "").strip()
        state = str(body.get("state") or "").strip()
        if len(challenge) < 20:
            return 400, {"ok": False,
                         "error": "codeChallenge missing hai — app se dobara Connect dabayein"}
        url, client_id = _auth_url(challenge, state, proxy_override)
        return 200, {"ok": True, "authorizeUrl": url, "clientId": client_id,
                     "redirectUri": REDIRECT_URI,
                     "note": ("Swiggy ki apni consent screen khulegi — wahan phone + OTP se "
                              "login karein. Wapas aane par code milega; use app me paste karein.")}
    if action == "token":
        code = str(body.get("code") or "").strip()
        verifier = str(body.get("codeVerifier") or "").strip()
        if not code or len(verifier) < 20:
            return 400, {"ok": False,
                         "error": "Code ya verifier missing hai — Connect dobara karein"}
        fields = urllib.parse.urlencode({
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": REDIRECT_URI,
            "client_id": CLIENT_ID_FALLBACK,
            "code_verifier": verifier,
        }).encode("utf-8")
        status, data, raw = _direct_post(
            "%s/auth/token" % MCP_BASE, fields,
            {"Content-Type": "application/x-www-form-urlencoded",
             "Accept": "application/json"})
        if status is None:
            return 502, {"ok": False, "error": "Swiggy auth server tak request nahi pahunchi"}
        if not isinstance(data, dict) or not data.get("access_token"):
            err = ""
            if isinstance(data, dict):
                err = str(data.get("error_description") or data.get("error") or "")
            return 400, {"ok": False,
                         "error": "Swiggy ne token nahi diya: %s" % (err or ("HTTP %s" % status))}
        return 200, {"ok": True,
                     "accessToken": data["access_token"],
                     "expiresIn": data.get("expires_in"),
                     "tokenType": data.get("token_type") or "Bearer"}
    if action in ("call", "tools"):
        server = str(body.get("server") or "food").strip()
        if server not in SERVERS:
            return 400, {"ok": False, "error": "Galat MCP server: %s" % server}
        token = str(body.get("accessToken") or "").strip()
        if len(token) < 10:
            return 400, {"ok": False,
                         "error": "Swiggy connected nahi hai — Accounts se Connect Swiggy karein"}
        if action == "tools":
            rpc = {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
        else:
            tool = str(body.get("tool") or "").strip()
            if not tool:
                return 400, {"ok": False, "error": "Tool ka naam missing hai"}
            # Order placement / payment tools are deliberately NOT exposed.
            blocked = ("place_food_order", "place_event_order", "checkout",
                       "book_table", "confirm_order", "check_payment_status")
            if tool in blocked:
                return 400, {"ok": False,
                             "error": ("Ye tool is backend se blocked hai — order/payment "
                                       "sirf phone browser checkout se hota hai")}
            args = body.get("arguments")
            if not isinstance(args, dict):
                args = {}
            rpc = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                   "params": {"name": tool, "arguments": args}}
        status, _parsed, raw = _direct_post(
            "%s/%s" % (MCP_BASE, server),
            json.dumps(rpc).encode("utf-8"),
            {"Content-Type": "application/json",
             "Accept": "application/json, text/event-stream",
             "Authorization": "Bearer %s" % token})
        if status is None:
            return 502, {"ok": False, "error": "Swiggy MCP server tak request nahi pahunchi"}
        if status == 401:
            return 401, {"ok": False, "error": "swiggy_token_expired",
                         "message": "Swiggy connection expire ho gaya (~5 din) — dobara Connect karein"}
        result, err = _parse_rpc(raw or "")
        if err:
            return 502, {"ok": False, "error": "Swiggy MCP error: %s" % err}
        return 200, {"ok": True, "result": result}
    return 400, {"ok": False,
                 "error": "action chahiye: auth_url | token | call | tools"}


def callback_html(code, state):
    """The OAuth redirect landing page. Shows the code for copy-paste
    back into the Mini App (Telegram WebView and the external browser do
    not share storage), and also tries to hand it to the web version of
    the app automatically."""
    safe_code = (code or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
    # NOTE: plain string replace, NOT % formatting — the CSS below
    # contains literal % characters (width:100%) which break %-format.
    return """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Toing Pro — Swiggy Connected</title>
<style>body{font-family:system-ui,sans-serif;max-width:520px;margin:40px auto;padding:0 16px;color:#1f2937}
h1{color:#7c3aed}input{width:100%;font-size:16px;padding:12px;border:2px solid #7c3aed;border-radius:10px;box-sizing:border-box}
button{background:#7c3aed;color:#fff;border:0;padding:12px 18px;border-radius:10px;font-size:16px;margin-top:12px;cursor:pointer}
p{line-height:1.5;color:#4b5563}</style></head><body>
<h1>Swiggy login ho gaya ✓</h1>
<p>Neeche wala code copy karke <b>Telegram me Toing Pro app</b> kholein, Accounts → <b>Swiggy Official</b> me paste karein aur <b>Connect with code</b> dabayein. Token sirf aapke phone pe save hoga.</p>
<input id="c" readonly value="__MCP_CODE__" onclick="this.select()">
<br><button onclick="navigator.clipboard&&navigator.clipboard.writeText(document.getElementById('c').value);this.textContent='Copied ✓'">Copy code</button>
<p style="font-size:13px">Agar aap ye page Mini App ke browser me khol rahe hain, to code apne aap app me chala jayega…</p>
<script>
try{
  var q = new URLSearchParams(location.search);
  var code = q.get('code');
  if(code){ setTimeout(function(){ location.replace('/?mcp_code=' + encodeURIComponent(code) + '&mcp_state=' + encodeURIComponent(q.get('state')||'')); }, 1500); }
}catch(e){}
</script></body></html>""".replace("__MCP_CODE__", safe_code)


class handler(BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        send_json(self, 200, {"ok": True})

    def do_POST(self):
        ov, _rej = proxy_override_from_headers(self)
        status, payload = handle(read_json_body(self), proxy_override=ov)
        send_json(self, status, payload)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path.endswith("/mcp_callback"):
            q = urllib.parse.parse_qs(parsed.query)
            code = (q.get("code") or [""])[0]
            state = (q.get("state") or [""])[0]
            if not code:
                err = (q.get("error") or [""])[0]
                body = ("<h1>Swiggy login cancel/fail ho gaya</h1><p>%s</p>"
                        % (err or "Koi code nahi mila — app se dobara Connect karein."))
                html = ("<!doctype html><html><body style='font-family:system-ui;padding:40px'>"
                        + body + "</body></html>").encode("utf-8")
            else:
                html = callback_html(code, state).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)
            return
        send_json(self, 405, {"ok": False,
                              "error": "POST use karein: {action: auth_url | token | call | tools}"})

    def log_message(self, *args):
        pass
