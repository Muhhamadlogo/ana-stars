import inspect
import json
import re
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse


class HTTPException(Exception):
    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail


@dataclass
class Depends:
    dependency: callable


class Response:
    def __init__(self, status_code: int = 200):
        self.status_code = status_code


class APIRouter:
    def __init__(self, prefix: str = "", tags=None):
        self.prefix = prefix
        self.tags = tags or []
        self.routes = []

    def _register(self, method: str, path: str, fn, status_code=200):
        self.routes.append({"method": method, "path": self.prefix + path, "fn": fn, "status_code": status_code})
        return fn

    def get(self, path: str, **kwargs):
        return lambda fn: self._register("GET", path, fn, kwargs.get("status_code", 200))

    def post(self, path: str, **kwargs):
        return lambda fn: self._register("POST", path, fn, kwargs.get("status_code", 200))

    def patch(self, path: str, **kwargs):
        return lambda fn: self._register("PATCH", path, fn, kwargs.get("status_code", 200))

    def delete(self, path: str, **kwargs):
        return lambda fn: self._register("DELETE", path, fn, kwargs.get("status_code", 200))


class FastAPI:
    def __init__(self, title: str = "App"):
        self.title = title
        self.routes = []
        self.startup_handlers = []

    def add_middleware(self, *args, **kwargs):
        return None

    def include_router(self, router: APIRouter):
        self.routes.extend(router.routes)

    def on_event(self, event: str):
        def decorator(fn):
            if event == "startup":
                self.startup_handlers.append(fn)
            return fn
        return decorator

    def get(self, path: str, **kwargs):
        return lambda fn: self._add_route("GET", path, fn, kwargs.get("status_code", 200))

    def _add_route(self, method, path, fn, status_code):
        self.routes.append({"method": method, "path": path, "fn": fn, "status_code": status_code})
        return fn

    def serve(self, host="127.0.0.1", port=8000):
        for fn in self.startup_handlers:
            fn()

        app = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                self.handle_method("GET")

            def do_POST(self):
                self.handle_method("POST")

            def do_PATCH(self):
                self.handle_method("PATCH")

            def do_DELETE(self):
                self.handle_method("DELETE")

            def do_OPTIONS(self):
                self.send_response(204)
                self.send_header("Access-Control-Allow-Origin", "*")
                self.send_header("Access-Control-Allow-Methods", "GET, POST, PATCH, DELETE, OPTIONS")
                self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
                self.end_headers()

            def log_message(self, format, *args):
                return

            def _send_json(self, payload, code=200):
                body = json.dumps(payload).encode()
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Access-Control-Allow-Origin", "*")
                self.send_header("Access-Control-Allow-Methods", "GET, POST, PATCH, DELETE, OPTIONS")
                self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
                self.end_headers()
                self.wfile.write(body)

            def _send_html(self, html, code=200):
                body = html.encode()
                self.send_response(code)
                self.send_header("Content-Type", "text/html")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def handle_method(self, method):
                parsed = urlparse(self.path)
                path = parsed.path
                if method == "GET" and path == "/openapi.json":
                    paths = {}
                    for rt in app.routes:
                        paths.setdefault(rt["path"], {})[rt["method"].lower()] = {"summary": rt["fn"].__name__}
                    return self._send_json({"openapi": "3.0.0", "info": {"title": app.title}, "paths": paths}, 200)
                if method == "GET" and path == "/docs":
                    html = '<html><body><h1>Swagger</h1><pre id="p"></pre><script>fetch("/openapi.json").then(r=>r.json()).then(j=>document.getElementById("p").textContent=JSON.stringify(j.paths,null,2));</script></body></html>'
                    return self._send_html(html, 200)

                length = int(self.headers.get("Content-Length", 0))
                raw = self.rfile.read(length) if length else b"{}"
                body = json.loads(raw.decode() or "{}") if method in {"POST", "PATCH"} else {}

                for route in app.routes:
                    if route["method"] != method:
                        continue
                    pattern = "^" + re.sub(r"\{([^}]+)\}", r"(?P<\1>[^/]+)", route["path"]) + "$"
                    match = re.match(pattern, path)
                    if not match:
                        continue
                    kwargs = {k: int(v) if v.isdigit() else v for k, v in match.groupdict().items()}
                    sig = inspect.signature(route["fn"])
                    for name, param in sig.parameters.items():
                        if name in kwargs:
                            continue
                        if isinstance(param.default, Depends):
                            kwargs[name] = param.default.dependency()
                        elif name == "payload":
                            kwargs[name] = body
                    try:
                        result = route["fn"](**kwargs)
                        if isinstance(result, Response):
                            self.send_response(result.status_code)
                            self.end_headers()
                            return
                        return self._send_json(result, route["status_code"])
                    except HTTPException as ex:
                        return self._send_json({"detail": ex.detail}, ex.status_code)
                    except Exception as ex:
                        return self._send_json({"detail": str(ex)}, 500)
                self._send_json({"detail": "Not found"}, 404)

        server = ThreadingHTTPServer((host, port), Handler)
        server.serve_forever()
