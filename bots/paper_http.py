"""Shared HTTP and checkpoint helpers for the paper-only bots.

Public GETs only. No API key, no wallet, no order.
"""
import json, os, subprocess, time, urllib.error, urllib.request
from datetime import datetime, timezone

UA = {"User-Agent": "paper-trading-lab/1.0", "Accept": "application/json"}


class HttpError(Exception):
    pass


def iso_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def get_json(url, timeout=25, tries=4, sleep=time.sleep):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as exc:
            last = exc
            if exc.code in (429, 500, 502, 503, 504):
                sleep(1.5 * (i + 1))
                continue
            raise
        except Exception as exc:
            last = exc
            sleep(1.0 * (i + 1))
    raise HttpError(str(last))


def write_json(path, obj):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def append_jsonl(path, obj):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(obj, separators=(",", ":")) + "\n")
        f.flush()
        os.fsync(f.fileno())


def read_json(path, default=None):
    if not path or not os.path.exists(path):
        return default
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def read_jsonl(path):
    rows = []
    if not path or not os.path.exists(path):
        return rows
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except Exception:
                continue
    return rows


def checkpoint():
    """Run CHECKPOINT_HOOK when Actions sets it. Local runs leave it unset."""
    hook = os.environ.get("CHECKPOINT_HOOK", "").strip()
    if not hook:
        return
    try:
        result = subprocess.run(hook, shell=True, timeout=180, capture_output=True, text=True)
        print(iso_now(), "checkpoint", result.returncode, flush=True)
        if result.returncode != 0:
            print((result.stderr or result.stdout or "")[-400:], flush=True)
    except Exception as exc:
        print("checkpoint failed", exc, flush=True)
