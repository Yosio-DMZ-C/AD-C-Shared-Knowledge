"""Local JSON record collection example; standard library, no network."""
import argparse
import json
import os
from pathlib import Path
import tempfile


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def reject_constant(_):
    raise ValueError("non-finite JSON number")


def collect(spec):
    if not isinstance(spec, dict):
        raise ValueError("expected an object")
    required, optional, rows = (spec.get(k) for k in ("required", "optional", "records"))
    if not all(isinstance(x, list) for x in (required, optional, rows)):
        raise ValueError("required, optional and records must be lists")
    fields = required + optional
    if not required or not all(isinstance(k, str) and k for k in fields) or len(set(fields)) != len(fields):
        raise ValueError("required fields must exist; field names must be unique nonempty strings")
    accepted, rejected = [], []
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            rejected.append({"index": i, "reason": "NOT_OBJECT"})
            continue
        missing = [k for k in required if k not in row or row[k] is None]
        if missing:
            rejected.append({"index": i, "reason": "REQUIRED_MISSING_OR_NULL", "fields": missing})
            continue
        accepted.append({"index": i, "values": {k: row[k] for k in fields if k in row},
                         "missing_optional": [k for k in optional if k not in row]})
    return {"input_count": len(rows), "accepted": accepted, "rejected": rejected}


def save_new(path, report):
    # Same-directory temporary file; hard-link publication is atomic and refuses overwrite.
    # Unsupported filesystems fail closed, rather than falling back to destructive writes.
    payload = (json.dumps(report, ensure_ascii=False, allow_nan=False, indent=2) + "\n").encode("utf-8")
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
            tmp = Path(f.name)
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
        if tmp.read_bytes() != payload:
            raise OSError("temporary readback mismatch")
        os.link(tmp, path)
        if path.read_bytes() != payload:
            raise OSError("destination readback mismatch")
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        spec = json.loads(args.source.read_text(encoding="utf-8-sig"),
                          object_pairs_hook=unique_object, parse_constant=reject_constant)
        report = collect(spec)
        save_new(args.destination, report)
    except (OSError, ValueError, UnicodeError) as exc:
        # Avoid dumping potentially sensitive input values or paths to logs.
        print(json.dumps({"saved_verified": False, "error_type": type(exc).__name__}))
        return 1
    good, bad = len(report["accepted"]), len(report["rejected"])
    print(json.dumps({"saved_verified": True, "accepted": good, "rejected": bad}))
    return 0 if good and not bad else 2


if __name__ == "__main__":
    raise SystemExit(main())
