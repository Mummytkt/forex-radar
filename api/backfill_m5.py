"""One-off (owner, 2026-11-29): add 'M5 at the H1 limit' to auto-checked setups saved before it existed.

The H1 results stay exactly as saved. Each setup is re-checked from a few start dates before its first entry, and
the M5 results are added only to the H1 confirmations whose re-check matches what was saved (same entry time and
number of takes). Anything that doesn't match is left alone and listed.
Run on the server:  python -m api.backfill_m5 [--write]
"""
import json
import os
import sqlite3
import sys
from datetime import datetime, timedelta, timezone

from api.autobacktest import KEYS, run

WAT = timezone(timedelta(hours=1))


def main(write: bool) -> None:
    db = os.environ.get("DB_PATH", "forex_radar.db")
    cache = os.path.dirname(os.path.abspath(db)) or "."
    conn = sqlite3.connect(db)
    rows = conn.execute("SELECT id, pair, side, level, tp_r, results_json FROM quick_bt WHERE auto = 1 AND level IS NOT NULL").fetchall()
    done = skipped = 0
    for sid, pair, side, level, tp_r, rj in rows:
        results = json.loads(rj or "{}")
        h1 = [k for k, v in results.items() if k in KEYS and KEYS[k][0] == 60 and v.get("entered")]
        if not h1:
            continue
        first = min(datetime.fromisoformat(results[k]["entered"]) for k in h1)
        best: dict = {}
        for back in (1, 2, 3, 4, 5, 7, 10, 14):
            day = (first.astimezone(WAT) - timedelta(days=back)).date()
            start = datetime(day.year, day.month, day.day, tzinfo=WAT)
            try:
                res = run(pair, side, level, start, cache, tp_r or 3.0, keys=h1)
            except Exception as e:
                print(f"#{sid}: re-check failed ({e})")
                break
            got = {}
            for k in h1:
                v = res["results"].get(k)
                if v and v.get("entered") == results[k]["entered"] and v["takes"] == results[k]["takes"]:
                    got[k] = [t["m5"] for t in v["trades"] if "m5" in t]
            if len(got) > len(best):
                best = got
            if len(best) == len(h1):
                break
        for k, m5 in best.items():
            results[k]["m5"] = m5
        miss = [k for k in h1 if k not in best]
        summary = ", ".join(f"{k}: M5 {sum(c['r'] for c in m5):+.1f}R" for k, m5 in best.items())
        print(f"#{sid} {side} {level}: {summary or '-'}" + (f"  (no match, left alone: {', '.join(miss)})" if miss else ""))
        done += bool(best)
        skipped += bool(miss)
        if write and best:
            conn.execute("UPDATE quick_bt SET results_json = ? WHERE id = ?", (json.dumps(results), sid))
            conn.commit()
    print(f"{done} setups updated, {skipped} with a confirmation that didn't match" + ("" if write else " (dry run)"))


if __name__ == "__main__":
    main("--write" in sys.argv)
