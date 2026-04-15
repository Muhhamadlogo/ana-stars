import importlib
import sys


def main():
    target = None
    host = "127.0.0.1"
    port = 8000
    args = sys.argv[1:]
    if args:
        target = args[0]
    if "--host" in args:
        host = args[args.index("--host") + 1]
    if "--port" in args:
        port = int(args[args.index("--port") + 1])
    if not target or ":" not in target:
        raise SystemExit("Usage: python -m uvicorn module:app --host 127.0.0.1 --port 8000")

    mod_name, app_name = target.split(":", 1)
    mod = importlib.import_module(mod_name)
    app = getattr(mod, app_name)
    app.serve(host=host, port=port)


if __name__ == "__main__":
    main()
