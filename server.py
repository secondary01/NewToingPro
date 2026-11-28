"""Render (and any plain-Python host) entrypoint for the Toing Mini backend.

Vercel runs each file in api/ as a serverless function. Render runs one
long-lived web service instead, so this small stdlib server routes
requests to the SAME api/*.py handle() functions Vercel uses — no logic
is duplicated here, and no api file is changed for Render.

Routes:
  GET  /                     -> index.html (the Mini App)
  GET  /api/restaurants|search|suggest|menu|menu_search  (query params)
  POST /api/otp_send|otp_verify|orders|checkout_prepare|geocode|mcp
  GET  /api/proxy            -> proxy status (credentials-free)
  GET  /api/fk               -> relay status (credentials-free)
  GET  /api/mcp_callback     -> Swiggy OAuth callback page (code copy-paste)
  OPTIONS *                  -> CORS preflight 200

Env: PORT (Render sets it), TOING_PROXY / TOING_PROXIES (optional,
same as on Vercel — without them the backend calls Swiggy direct,
which works for most endpoints; the proxy pool is only a fallback).
"""
import json
import os
import sys
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE, "api"))

from _lib import (cors_headers, effective_proxy_status, last_route,
                  proxy_override_from_headers, query_params, read_json_body,
                  send_json)
from _fk_lib import proxy_status as fk_proxy_status

import checkout_prepare
import geocode
import mcp
import menu
import menu_search
import orders
import otp_send
import otp_verify
import restaurants
import search
import suggest

# name -> (module, kind)  kind: "body" = POST JSON body, "params" = GET query
POST_ROUTES = {
    "otp_send": otp_send,
    "otp_verify": otp_verify,
    "orders": orders,
    "checkout_prepare": checkout_prepare,
    "geocode": geocode,
    "mcp": mcp,
}
GET_ROUTES = {
    "restaurants": restaurants,
    "search": search,
    "suggest": suggest,
    "menu": menu,
    "menu_search": menu_search,
}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _cors(self):
        return cors_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        for k, v in self._cors().items():
            self.send_header(k, v)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def _send_html(self, html, status=200):
        body = html.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, path, content_type):
        try:
            with open(path, "rb") as f:
                body = f.read()
        except OSError:
            send_json(self, 404, {"ok": False, "error": "Not found"})
            return
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        if path in ("/", "/index.html"):
            self._send_file(os.path.join(BASE, "index.html"),
                            "text/html; charset=utf-8")
            return
        if path == "/api/mcp_callback":
            q = urllib.parse.parse_qs(parsed.query)
            code = (q.get("code") or [""])[0]
            state = (q.get("state") or [""])[0]
            if not code:
                err = (q.get("error") or [""])[0]
                body = ("<h1>Swiggy login cancel/fail ho gaya</h1><p>%s</p>"
                        % (err or "Koi code nahi mila — app se dobara Connect karein."))
                html = ("<!doctype html><html><body style='font-family:system-ui;padding:40px'>"
                        + body + "</body></html>")
            else:
                html = mcp.callback_html(code, state)
            self._send_html(html)
            return
        if path == "/api/proxy":
            ov, rejected = proxy_override_from_headers(self)
            st = effective_proxy_status(ov, rejected)
            send_json(self, 200, {"ok": True,
                                  "proxyConfigured": st["configured"],
                                  "proxyHost": st["host"],
                                  "proxySource": st["source"],
                                  "overrideRejected": st["overrideRejected"],
                                  "lastRoute": last_route()})
            return
        if path == "/api/fk":
            st = fk_proxy_status()
            send_json(self, 200, {"ok": True, "relay": "fk",
                                  "proxyConfigured": st["configured"],
                                  "proxyHost": st["host"],
                                  "proxySource": st["source"]})
            return
        name = path[len("/api/"):] if path.startswith("/api/") else ""
        mod = GET_ROUTES.get(name)
        if mod is None:
            send_json(self, 404, {"ok": False, "error": "Unknown endpoint: " + path})
            return
        ov, _rej = proxy_override_from_headers(self)
        status, payload = mod.handle(query_params(self), proxy_override=ov)
        send_json(self, status, payload)

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        name = path[len("/api/"):] if path.startswith("/api/") else ""
        mod = POST_ROUTES.get(name)
        if mod is None:
            send_json(self, 404, {"ok": False, "error": "Unknown endpoint: " + path})
            return
        ov, _rej = proxy_override_from_headers(self)
        status, payload = mod.handle(read_json_body(self), proxy_override=ov)
        send_json(self, status, payload)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "10000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print("Toing backend listening on 0.0.0.0:%d" % port, flush=True)
    server.serve_forever()
