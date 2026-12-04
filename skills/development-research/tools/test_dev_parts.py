import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from dev_parts import acquire, digest, verify_bytes, update, restore, get_json, event_logger, event


def broken():
    raise OSError("private token")


class PartsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.target = self.root / "設定.txt"
        self.target.write_bytes(b"old\n")
        self.backup = self.root / "backup.json"

    def test_partial_acquire(self):
        r, errors = acquire({"http": lambda: 0}, {"wifi": broken, "flag": lambda: False})
        self.assertEqual(r["accepted"][0]["values"], {"http": 0, "flag": False})
        self.assertEqual(errors, {"wifi": "OSError"})

    def test_required_failure(self):
        r, _ = acquire({"http": broken}, {"flag": lambda: False})
        self.assertEqual(len(r["rejected"]), 1)

    def test_unexpected_failure(self):
        with self.assertRaises(ZeroDivisionError):
            acquire({"http": lambda: 1/0}, {})

    def test_update_restore(self):
        new = "日本語\n".encode()
        self.assertTrue(update(self.target, digest(b"old\n"), new, self.backup))
        self.assertTrue(verify_bytes(self.target, new))
        self.assertTrue(restore(self.target, digest(new), self.backup, self.root / "undo.json"))
        self.assertTrue(verify_bytes(self.target, b"old\n"))

    def test_stale_and_noop(self):
        with self.assertRaises(ValueError):
            update(self.target, digest(b"wrong"), b"new", self.backup)
        self.assertFalse(update(self.target, digest(b"old\n"), b"old\n", self.backup))
        self.assertFalse(self.backup.exists())
        self.assertFalse(verify_bytes(self.target, b"new"))

    def test_backup_collision(self):
        self.backup.write_bytes(b"keep")
        with self.assertRaises(FileExistsError):
            update(self.target, digest(b"old\n"), b"new", self.backup)
        self.assertEqual(self.backup.read_bytes(), b"keep")
        self.assertEqual(self.target.read_bytes(), b"old\n")

    def test_replace_failure(self):
        with patch("dev_parts.os.replace", side_effect=OSError("injected")):
            with self.assertRaises(OSError):
                update(self.target, digest(b"old\n"), b"new", self.backup)
        self.assertEqual(self.target.read_bytes(), b"old\n")
        self.assertEqual(set(self.root.iterdir()), {self.target, self.backup})

    def test_corrupt_backup(self):
        self.backup.write_text('{"data":"YQ==","sha256":"bad"}')
        with self.assertRaises(ValueError):
            restore(self.target, digest(b"old\n"), self.backup, self.root / "undo.json")
        self.assertEqual(self.target.read_bytes(), b"old\n")

    def test_logging_rotation_and_allowlist(self):
        path = self.root / "events.log"
        log = event_logger(path, 256, 2)
        try:
            for _ in range(15):
                event(log, "save", "SUCCESS", 1)
            event(log, "save", "FAIL")
            with self.assertRaises(ValueError):
                event(log, "api", "private token")
        finally:
            for h in log.handlers:
                h.close()
        files = list(self.root.glob("events.log*"))
        self.assertEqual(len(files), 3)
        lines = [json.loads(x) for p in files for x in p.read_text().splitlines()]
        self.assertIn("FAIL", [x["status"] for x in lines])
        self.assertIn("SUCCESS", [x["status"] for x in lines])
        self.assertNotIn("private token", str(lines))

    def test_http_real_loopback(self):
        cases = [(503, "0"), (200, None), (403, None), (429, "99"), (503, "0"), (503, "0"), (302, None), (200, None)]
        seen = []
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                code, delay = cases.pop(0)
                seen.append(code)
                self.send_response(code)
                if delay is not None:
                    self.send_header("Retry-After", delay)
                if code == 302:
                    self.send_header("Location", "/other")
                self.end_headers()
                self.wfile.write(b'{"ok":true}')
            def log_message(self, *args):
                pass
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        url = "http://127.0.0.1:%d/" % server.server_port
        waits = []
        self.assertEqual(get_json(url, sleep=waits.append), {"ok": True})
        for expected in (403, 429, 503, 302):
            with self.assertRaises(HTTPError) as caught:
                get_json(url, sleep=waits.append)
            self.assertEqual(caught.exception.code, expected)
            caught.exception.close()
        with self.assertRaises(ValueError):
            get_json(url, max_bytes=2)
        self.assertEqual(seen, [503, 200, 403, 429, 503, 503, 302, 200])
        self.assertEqual(waits, [0, 0])

    def test_logging_write_failure(self):
        log = event_logger(self.root / "events.log")
        h = log.handlers[0]
        try:
            with patch.object(h, "shouldRollover", side_effect=OSError("secret")):
                with self.assertRaisesRegex(OSError, "event log write failed"):
                    event(log, "save", "SUCCESS")
        finally:
            h.close()

    def test_http_timeout_real_loopback(self):
        seen = []
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                seen.append(1)
                if len(seen) == 1:
                    time.sleep(0.25)
                try:
                    self.send_response(200)
                    self.end_headers()
                    self.wfile.write(b'{"ok":true}')
                except OSError:
                    pass
            def log_message(self, *args):
                pass
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        waits = []
        url = "http://127.0.0.1:%d/" % server.server_port
        self.assertEqual(get_json(url, timeout=0.1, sleep=waits.append), {"ok": True})
        self.assertEqual(len(seen), 2)
        self.assertEqual(waits, [2.0])

    def test_url_and_limits(self):
        for url in ("http://example.com", "https://user:secret@example.com", "file:///tmp/x"):
            with self.assertRaises(ValueError):
                get_json(url)
        with self.assertRaises(ValueError):
            get_json("https://example.com", timeout=0)


if __name__ == "__main__":
    unittest.main()
