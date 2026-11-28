"""Browser-facing protections for a local, account-free evidence tool.

UBHAYA has no logins (out of scope), so anything that can make the browser
send a request to 127.0.0.1:8000 could otherwise change a case. This
middleware closes the three ways a web page the investigator happens to
have open could do that:

1. Host allowlist: blocks DNS-rebinding, where an attacker's domain is
   re-pointed at 127.0.0.1 and then reads evidence as a same-origin page.
2. Cross-site write guard: rejects POST/PUT/PATCH/DELETE that a browser
   marks as coming from another site (Sec-Fetch-Site / Origin). Multipart
   uploads and query-only POSTs need no CORS preflight, so CORS alone does
   not stop them. Requests without these headers (CLI, scripts, tests) pass.
3. Upload size cap: rejects bodies whose declared length exceeds the limit
   before they are spooled to disk.

It also sets security headers: no framing (clickjacking on review forms),
no MIME sniffing, and a strict Content-Security-Policy for the interface.
"""
from __future__ import annotations

import os
from urllib.parse import urlsplit

from starlette.responses import PlainTextResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

DEFAULT_HOSTS = ("127.0.0.1", "localhost", "::1")
SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}
UI_CSP = ("default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; "
          "connect-src 'self'; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'")
EVIDENCE_CSP = "default-src 'none'; sandbox; frame-ancestors 'none'"
# FastAPI's /docs pages load Swagger UI from a CDN; leave their policy alone.
DOC_PATHS = ("/docs", "/redoc", "/openapi.json")


def allowed_hosts() -> set[str]:
    extra = os.getenv("UBHAYA_ALLOWED_HOSTS", "")
    return {h.strip().lower() for h in (*DEFAULT_HOSTS, *extra.split(",")) if h.strip()}


def max_upload_bytes() -> int:
    return int(float(os.getenv("UBHAYA_MAX_UPLOAD_MB", "200")) * 1024 * 1024)


def host_name(value: str) -> str:
    """'127.0.0.1:8000' -> '127.0.0.1', '[::1]:8000' -> '::1'."""
    return (urlsplit("//" + value).hostname or "").lower()


class SecurityMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        headers = {k.decode("latin-1").lower(): v.decode("latin-1") for k, v in scope["headers"]}
        host = headers.get("host", "")
        if host_name(host) not in allowed_hosts():
            await PlainTextResponse("Host not allowed", 400)(scope, receive, send)
            return
        method = scope["method"].upper()
        if method not in SAFE_METHODS:
            reason = cross_site_reason(headers, host)
            if reason:
                await PlainTextResponse(f"Cross-site request blocked: {reason}", 403)(scope, receive, send)
                return
            length = headers.get("content-length")
            if length and length.isdigit() and int(length) > max_upload_bytes():
                await PlainTextResponse("Upload exceeds UBHAYA_MAX_UPLOAD_MB", 413)(scope, receive, send)
                return

        path = scope["path"]

        async def send_with_headers(message: Message) -> None:
            if message["type"] == "http.response.start":
                extra = [(b"x-content-type-options", b"nosniff"), (b"referrer-policy", b"no-referrer"),
                         (b"x-frame-options", b"DENY"), (b"cross-origin-resource-policy", b"same-origin")]
                if path.startswith("/artifacts/") and path.endswith("/content"):
                    extra.append((b"content-security-policy", EVIDENCE_CSP.encode()))
                elif not path.startswith(DOC_PATHS):
                    extra.append((b"content-security-policy", UI_CSP.encode()))
                message.setdefault("headers", [])
                message["headers"] = list(message["headers"]) + extra
            await send(message)

        await self.app(scope, receive, send_with_headers)


def cross_site_reason(headers: dict[str, str], host: str) -> str | None:
    site = headers.get("sec-fetch-site")
    if site and site not in ("same-origin", "none"):
        return f"Sec-Fetch-Site is {site}"
    origin = headers.get("origin")
    if origin is not None:
        if origin == "null":
            return "opaque origin"
        parts = urlsplit(origin)
        if parts.netloc.lower() != host.lower():
            return f"origin {origin} does not match host {host}"
    return None
