"""Ends one rented Lambda machine at a set time, whatever it is doing
(`docs/lm/2026-12-20_part2b_spec.md`). It needs nothing beyond Python 3.10.

    python3 rental_timer.py INSTANCE_ID 2026-12-21T15:30:00+00:00

It is started first on the machine, and again on the Mac as a second guard. The provider's key is
read from LAMBDA_API_KEY in the environment and is never printed. At the start it lists the running
machines, so a wrong key or a wrong machine stops it then and not at the ceiling. It ends only the
machine it was given. It asks again until the provider says that the machine has ended.

The calls are those of Lambda's public API, version 1.10.0, read on 20 December 2026.
"""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from typing import Any

URL = "https://cloud.lambda.com/api/v1"
LONGEST_H = 4.0
AGAIN_S = 20.0


def call(url: str, key: str, body: dict[str, Any] | None = None) -> Any:
    req = urllib.request.Request(
        url,
        data=None if body is None else json.dumps(body).encode(),
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "User-Agent": "rental-timer",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as got:
        return json.loads(got.read())["data"]


def status(url: str, key: str, machine: str) -> str | None:
    """The machine's status, or None where it is not among the running ones."""
    found = [m for m in call(f"{url}/instances", key) if m["id"] == machine]
    return str(found[0]["status"]) if found else None


def seconds_left(until: str, now: datetime) -> float:
    end = datetime.fromisoformat(until)
    if end.tzinfo is None:
        raise SystemExit("the time needs its offset from UTC")
    left = (end - now).total_seconds()
    if not 0 < left <= LONGEST_H * 3600:
        raise SystemExit(f"the time has to be within the next {LONGEST_H:g} hours")
    return left


def end(url: str, key: str, machine: str, again_s: float = AGAIN_S) -> None:
    """Asks for the end until the machine is gone from the running ones or is ending."""
    while True:
        try:
            if status(url, key, machine) in (None, "terminated", "terminating"):
                print("the machine has ended", flush=True)
                return
            call(f"{url}/instance-operations/terminate", key, {"instance_ids": [machine]})
        except (OSError, ValueError, KeyError) as err:
            print("asking again after", type(err).__name__, flush=True)
        time.sleep(again_s)


def main(argv: list[str], url: str = URL, again_s: float = AGAIN_S) -> int:
    if len(argv) != 2:
        raise SystemExit(str(__doc__))
    machine, until = argv
    key = os.environ.get("LAMBDA_API_KEY", "")
    if not key:
        raise SystemExit("LAMBDA_API_KEY is not in the environment")
    stop_at = time.time() + seconds_left(until, datetime.now(timezone.utc))  # noqa: UP017
    try:
        now = status(url, key, machine)
    except urllib.error.HTTPError as err:
        raise SystemExit(f"the provider refused the key or the call: {err.code}") from None
    if now is None:
        raise SystemExit("the machine is not among the running ones")
    print("the machine is", now, "and will be ended at", until, flush=True)
    while time.time() < stop_at:
        time.sleep(min(10.0, max(0.0, stop_at - time.time())))
    end(url, key, machine, again_s)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
