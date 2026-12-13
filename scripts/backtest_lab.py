"""Local browser interface for Forex Tester backtests."""
import argparse
from functools import partial
from importlib import import_module
import json
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock

from plotly.offline import get_plotlyjs

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
sys.path.insert(0, str(HERE))

from forextester_backtest.data import HistoryRepository  # noqa: E402
from forextester_backtest.lab import catalog, run  # noqa: E402

REPLAYS = {"patrick": "lab_patrick", "patrick_quality": "lab_patrick", "yosuga": "lab_yosuga"}


def handler_for(repo, port):
    assets = {
        "/": ("text/html", (HERE / "backtest_lab.html").read_bytes()),
        "/market.js": ("text/javascript", (HERE / "market.js").read_bytes()),
        "/lab.js": ("text/javascript", (HERE / "backtest_lab.js").read_bytes()),
        "/plotly.js": ("text/javascript", get_plotlyjs().encode()),
    }
    lock = Lock()
    instruments = catalog(repo)
    if not instruments:
        raise ValueError("利用できるFX履歴がありません")

    class Handler(BaseHTTPRequestHandler):
        def reply(self, status, body, mime="application/json"):
            if not isinstance(body, bytes):
                body = json.dumps(body, allow_nan=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", mime + "; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Cross-Origin-Resource-Policy", "same-origin")
            self.end_headers()
            self.wfile.write(body)

        def allowed(self):
            return self.headers.get("Host") in (f"127.0.0.1:{port}", f"localhost:{port}")

        def do_GET(self):
            if not self.allowed():
                return self.send_error(403)
            if self.path == "/catalog":
                return self.reply(200, instruments)
            path = self.path.partition("?")[0]
            if path not in assets:
                return self.send_error(404)
            mime, body = assets[path]
            self.reply(200, body, mime)

        def do_POST(self):
            if (not self.allowed() or self.path != "/run"
                    or self.headers.get("Content-Type") != "application/json"
                    or self.headers.get("Origin", f"http://{self.headers['Host']}")
                    != f"http://{self.headers['Host']}"):
                return self.send_error(403)
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 4096:
                    raise ValueError("入力サイズが不正です")
                params = json.loads(self.rfile.read(size))
                if (not isinstance(params, dict) or set(params) != {
                    "symbol", "start", "end", "strategy", "fast", "slow",
                    "timeframe", "capital", "lots"
                } or not all(isinstance(v, str) for v in params.values())):
                    raise ValueError("入力項目が不正です")
                with lock:
                    module = REPLAYS.get(params["strategy"])
                    replay = import_module(module).run if module else None
                    comparison = {}
                    if params["strategy"] == "patrick_quality":
                        replay = partial(replay, comparison=comparison)
                    result = run(repo, replay=replay, **params)
                    if comparison:
                        result["original"] = comparison
                self.reply(200, result)
            except ImportError:
                self.reply(500, {"error": '追加戦略の依存を確認してください。python -m pip install -e ".[lab]"'})
            except (ValueError, KeyError, OverflowError) as exc:
                self.reply(400, {"error": str(exc)})
            except OSError:
                self.reply(500, {"error": "履歴ファイルまたは接続を確認してください"})

    return Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--history", default=r"C:\ForexTester6\data\History")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    handler = handler_for(HistoryRepository(args.history), args.port)
    with ThreadingHTTPServer(("127.0.0.1", args.port), handler) as server:
        url = f"http://127.0.0.1:{args.port}/"
        print(url, flush=True)
        if not args.no_browser:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
