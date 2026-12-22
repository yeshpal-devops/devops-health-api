"""Loopback-only incident triage HTTP API and browser UI."""
import argparse
import json
import logging
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from triage import Audit, external_draft, triage, validate_description

ROOT = Path(__file__).resolve().parent

def make_server(port, database, enable_llm=False):
    audit = Audit(database)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            logging.info("%s", fmt % args)

        def send(self, status, content, content_type="application/json; charset=utf-8"):
            payload = json.dumps(content).encode() if content_type.startswith("application/json") else content
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self'; frame-ancestors 'none'; base-uri 'none'")
            self.end_headers()
            self.wfile.write(payload)

        def allowed(self):
            host = self.headers.get("Host", "")
            expected = f"127.0.0.1:{self.server.server_port}"
            origin = self.headers.get("Origin")
            return host == expected and (not origin or origin == f"http://{expected}")

        def do_GET(self):
            if not self.allowed():
                return self.send(403, {"error": "Use the local loopback address."})
            if self.path == "/health":
                return self.send(200, {"status": "ok", "llm_enabled": enable_llm})
            routes = {
                "/": ("index.html", "text/html; charset=utf-8"),
                "/static/app.js": ("app.js", "application/javascript; charset=utf-8"),
                "/static/style.css": ("style.css", "text/css; charset=utf-8")
            }
            if self.path in routes:
                filename, mime = routes[self.path]
                return self.send(200, (ROOT / "web" / filename).read_bytes(), mime)
            return self.send(404, {"error": "Not found."})

        def do_POST(self):
            if not self.allowed():
                return self.send(403, {"error": "Use the local loopback address."})
            if self.headers.get_content_type() != "application/json":
                return self.send(415, {"error": "JSON required."})
            try:
                n = int(self.headers.get("Content-Length", "-1"))
                if not 1 <= n <= 4096:
                    return self.send(413, {"error": "Request exceeds size limit or is empty."})
                data = json.loads(self.rfile.read(n))
                if not isinstance(data, dict):
                    raise ValueError("JSON object required.")
                if self.path == "/api/triage":
                    description = validate_description(data.get("description"))
                    use_llm = data.get("use_llm", False)
                    if not isinstance(use_llm, bool):
                        raise ValueError("use_llm must be boolean.")
                    result = triage(description)
                    if use_llm:
                        if not enable_llm:
                            return self.send(400, {"error": "External drafts disabled."})
                        if result["evidence"]:
                            try:
                                result["model_draft"] = external_draft(description, result)
                            except (OSError, ValueError, RuntimeError, TypeError, AttributeError):
                                result["model_warning"] = "External draft unavailable. Review the deterministic evidence."
                    result["id"] = audit.record(description, result)
                    return self.send(200, result)
                if self.path == "/api/review":
                    return self.send(200, audit.review(data.get("id"), data.get("decision")))
                return self.send(404, {"error": "Not found."})
            except KeyError:
                return self.send(404, {"error": "Record not found."})
            except (ValueError, UnicodeError) as exc:
                return self.send(400, {"error": str(exc)[:160]})
            except Exception:
                logging.exception("Local request failed")
                return self.send(500, {"error": "Internal error."})

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8081)
    parser.add_argument("--db", default=str(ROOT / "triage.db"))
    parser.add_argument("--enable-llm", action="store_true")
    args = parser.parse_args()
    if args.enable_llm and not (os.getenv("OPENAI_API_KEY") and os.getenv("OPENAI_MODEL")):
        parser.error("OpenAI key and model must be configured in the environment.")
    server = make_server(args.port, args.db, args.enable_llm)
    print(f"Local demo: http://127.0.0.1:{server.server_port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

if __name__ == "__main__":
    main()
