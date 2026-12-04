"""Bounded development helpers. Trusted local paths, single writer, read-only HTTP.
CC BY-SA 4.0; reuse partial_records for new JSON publication and validation.
"""
import base64
import hashlib
import json
import logging
from logging.handlers import RotatingFileHandler
import math
import os
from pathlib import Path
import stat
import tempfile
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import build_opener, HTTPRedirectHandler, ProxyHandler, Request
from partial_records import collect, save_new, unique_object, reject_constant


def acquire(required, optional):
    """Independent named zero-argument readers. Expected I/O errors only."""
    if not required or set(required) & set(optional):
        raise ValueError("invalid field contract")
    row, failures = {}, {}
    for name, reader in {**required, **optional}.items():
        try:
            row[name] = reader()
        except OSError as exc:
            failures[name] = type(exc).__name__
    report = collect(dict(required=list(required), optional=list(optional), records=[row]))
    return report, failures


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_regular(path):
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        raise ValueError("regular file required")
    return path.read_bytes()


def verify_bytes(path, expected):
    """Only a successful independent read can prove byte equality."""
    return read_regular(path) == expected


def update(path, expected_sha, payload, backup):
    """Single-writer local file replacement, NOT concurrent CAS or crash durability."""
    path, backup = Path(path), Path(backup)
    if not isinstance(payload, bytes):
        raise TypeError("bytes required")
    old = read_regular(path)
    if digest(old) != expected_sha:
        raise ValueError("stale revision")
    if old == payload:
        return False
    mode = stat.S_IMODE(path.stat().st_mode)
    save_new(backup, {"sha256": digest(old), "data": base64.b64encode(old).decode("ascii")})
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
            tmp = Path(f.name)
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, mode)
        if not verify_bytes(tmp, payload) or not verify_bytes(path, old):
            raise OSError("staged data or current revision changed")
        os.replace(tmp, path)
        if not verify_bytes(path, payload):
            raise OSError("replacement readback mismatch; inspect backup")
        return True
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)


def restore(path, expected_sha, backup, undo_backup):
    saved = json.loads(read_regular(backup), object_pairs_hook=unique_object,
                       parse_constant=reject_constant)
    data = base64.b64decode(saved["data"], validate=True)
    if digest(data) != saved["sha256"]:
        raise ValueError("corrupt backup")
    return update(path, expected_sha, data, undo_backup)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def retry_delay(value):
    if value is None:
        return 2.0
    try:
        seconds = float(value)
    except ValueError:
        seconds = (parsedate_to_datetime(value) - datetime.now(timezone.utc)).total_seconds()
    if not math.isfinite(seconds):
        raise ValueError("invalid Retry-After")
    return max(0.0, seconds)


def get_json(url, timeout=5, max_wait=10, max_bytes=1024*1024, sleep=time.sleep):
    """Authorized GET only; at most one retry. No proxy, auth, redirect or writes."""
    u = urlsplit(url)
    if (not u.hostname or u.username is not None or u.password is not None or
        u.fragment or (u.scheme != "https" and not (u.scheme == "http" and u.hostname in {"127.0.0.1", "::1"}))):
        raise ValueError("HTTPS or loopback HTTP required")
    if not (math.isfinite(timeout) and 0 < timeout <= 60 and math.isfinite(max_wait)
            and 0 <= max_wait <= 60 and type(max_bytes) is int and 0 < max_bytes <= 16*1024*1024):
        raise ValueError("invalid limits")
    opener = build_opener(ProxyHandler({}), NoRedirect())
    for attempt in range(2):
        try:
            with opener.open(Request(url, method="GET"), timeout=timeout) as response:
                data = response.read(max_bytes + 1)
                if len(data) > max_bytes:
                    raise ValueError("response too large")
                return json.loads(data, object_pairs_hook=unique_object, parse_constant=reject_constant)
        except HTTPError as exc:
            if attempt or exc.code not in {429, 502, 503, 504}:
                raise
            try:
                delay = retry_delay(exc.headers.get("Retry-After"))
            finally:
                exc.close()
            if delay > max_wait:
                raise
        except (TimeoutError, URLError) as exc:
            if attempt or not (isinstance(exc, TimeoutError) or isinstance(exc.reason, TimeoutError)):
                raise
            delay = 2.0
            if delay > max_wait:
                raise
        sleep(delay)


STAGES = {"start", "acquire", "save", "update", "restore", "verify", "api"}
EVENTS = {"START", "SUCCESS", "FAIL", "PARTIAL", "NOT_RUN"}


class StrictRotatingHandler(RotatingFileHandler):
    def handleError(self, record):
        raise OSError("event log write failed") from None


def event_logger(path, max_bytes=65536, backups=2):
    """Caller owns handler lifecycle; dedicated logger, no propagation."""
    if max_bytes < 128 or not 1 <= backups <= 10:
        raise ValueError("invalid log limits")
    logger = logging.Logger("adnc.events", logging.INFO)
    logger.propagate = False
    handler = StrictRotatingHandler(path, maxBytes=max_bytes, backupCount=backups, encoding="utf-8")
    logger.addHandler(handler)
    return logger


def event(logger, stage, status, count=None):
    if stage not in STAGES or status not in EVENTS or (count is not None and (type(count) is not int or not 0 <= count <= 10**12)):
        raise ValueError("event outside allowlist")
    logger.info(json.dumps(dict(time=datetime.now(timezone.utc).isoformat(), stage=stage,
                                status=status, count=count), separators=(",", ":")))
