"""Fetch via curl (python.org Python on macOS often lacks CA certs)."""
import json, subprocess


def fetch(url, timeout=30):
    r = subprocess.run(["curl", "-sfL", "-m", str(timeout), url], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def fetch_json(url, timeout=30):
    b = fetch(url, timeout)
    try:
        return json.loads(b) if b else None
    except ValueError:
        return None
