"""Project commands. Works the same on Windows, Linux and macOS:

    python manage.py run          start the API and interface on http://127.0.0.1:8000
    python manage.py load-demo    load the synthetic demo case (add --fresh to wipe first)
    python manage.py make-demo    regenerate data/demo_case from data/make_demo_case.py
    python manage.py verify       check every artifact hash and audit chain
    python manage.py test         run the test suite
    python manage.py rehearse     run three browser walkthroughs in a temporary workspace

The Makefile targets (make run, make test, make load-demo) call these.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "backend"))


def cmd_run(args) -> int:
    import uvicorn

    if args.host not in ("127.0.0.1", "localhost", "::1"):
        print(f"WARNING: binding to {args.host} exposes case evidence to the network. UBHAYA has no logins. "
              "Requests are only accepted for host names listed in UBHAYA_ALLOWED_HOSTS.", file=sys.stderr)
    print(f"UBHAYA on http://{args.host}:{args.port}/ui/  (API docs at /docs)")
    uvicorn.run("app.main:app", host=args.host, port=args.port, reload=args.reload,
                app_dir=str(ROOT / "backend"))
    return 0


def cmd_load_demo(args) -> int:
    from app.config import get_settings
    from app.db import connect
    from app.demo import find_demo_case, load_demo

    settings = get_settings()
    if args.fresh:
        if settings.db_path.exists():
            settings.db_path.unlink()
            print(f"removed {settings.db_path}")
    with connect() as conn:
        existing = find_demo_case(conn)
        if existing and not args.fresh:
            print(f"demo case already loaded as {existing['id']}; use --fresh to reload")
            return 0
        result = load_demo(conn)
    case = result["case"]
    print(f"loaded {case['id']} '{case['title']}': {result['artifacts']} artifacts, "
          f"{result['statements']} statements, {result['events']} events")
    return 0


def cmd_make_demo(args) -> int:
    return subprocess.call([sys.executable, str(ROOT / "data" / "make_demo_case.py")])


def cmd_verify(args) -> int:
    from app.db import connect
    from app.intake import audit, service

    failures = 0
    with connect() as conn:
        cases = service.list_cases(conn)
        if not cases:
            print("No cases to verify. Check UBHAYA_DATA_DIR or run python manage.py load-demo.", file=sys.stderr)
            return 1
        for case in cases:
            for art in service.list_artifacts(conn, case["id"]):
                res = service.verify_artifact(conn, art["id"], actor="cli")
                failures += not res["ok"]
                print(f"{case['id']} {art['id']} {'OK  ' if res['ok'] else 'FAIL'} {art['sha256'][:16]}  {art['filename']}")
            chain = audit.verify(conn, case["id"])
            failures += not chain["ok"]
            print(f"{case['id']} audit chain: {'OK' if chain['ok'] else 'BROKEN at ' + str(chain['broken_at'])} ({chain['entries']} entries)")
    return 1 if failures else 0


def cmd_test(args) -> int:
    return subprocess.call([sys.executable, "-m", "pytest", *args.pytest_args], cwd=ROOT)


def cmd_rehearse(args) -> int:
    import socket
    import time
    from tempfile import TemporaryDirectory
    from threading import Thread

    import uvicorn

    node = shutil.which("node")
    if node is None:
        print("Install Node.js, Playwright and its Chromium browser before rehearsing.", file=sys.stderr)
        return 1

    with TemporaryDirectory(prefix="ubhaya-rehearsal-") as directory, socket.socket() as listener:
        os.environ.update(UBHAYA_DATA_DIR=directory, UBHAYA_EXTRACT_MODE="cached")
        cmd_load_demo(args)
        sys.stdout.flush()
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
        config = uvicorn.Config("app.main:app", log_level="warning")
        server = uvicorn.Server(config)
        worker = Thread(target=server.run, kwargs={"sockets": [listener]})
        worker.start()
        try:
            deadline = time.monotonic() + 15
            while not server.started and worker.is_alive() and time.monotonic() < deadline:
                worker.join(timeout=0.05)
            if not server.started:
                print("The local rehearsal server did not start.", file=sys.stderr)
                return 1
            env = dict(os.environ, UBHAYA_DEMO_URL=f"http://127.0.0.1:{port}")
            return subprocess.call([node, str(ROOT / "scripts" / "verify_demo.cjs")], cwd=ROOT, env=env)
        finally:
            server.should_exit = True
            worker.join()


def main() -> int:
    parser = argparse.ArgumentParser(description="UBHAYA project commands")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("run")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8000)
    p.add_argument("--reload", action="store_true")
    p.set_defaults(func=cmd_run)
    p = sub.add_parser("load-demo")
    p.add_argument("--fresh", action="store_true", help="delete the local database first")
    p.set_defaults(func=cmd_load_demo)
    sub.add_parser("make-demo").set_defaults(func=cmd_make_demo)
    sub.add_parser("verify").set_defaults(func=cmd_verify)
    p = sub.add_parser("test")
    p.add_argument("pytest_args", nargs=argparse.REMAINDER)
    p.set_defaults(func=cmd_test)
    sub.add_parser("rehearse").set_defaults(func=cmd_rehearse, fresh=False)
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
