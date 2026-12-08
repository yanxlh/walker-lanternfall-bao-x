#!/usr/bin/env python3
"""Check that a take's pictures move when its log says the game moved. A take whose log is right can still have a
frozen picture: while macOS does not let the window draw, Movie Maker repeats the last frame (the first turrets take
froze from frame 520 to its end, the first solution-release take from frame 1). Each frame is hashed at full size
and compared with the log row of the same index:
  game takes (film_driver.gd): a frame whose tick advanced while playing must differ from the frame before it;
  teach takes (teach_driver.gd): a frame that follows a key press must differ from the frame before it.
A take fails on a teach take's key press that does not show, or on two such game frames in a row (a freeze). A
single game frame with no change is listed but allowed: with no enemy near and the courier still, nothing need move.

    python3 tools/check_take_frames.py capture/take-turrets.avi capture/take-turrets-log.jsonl
"""
import json, subprocess, sys


def hashes(video: str) -> list:
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-map", "0:v", "-f", "framemd5", "-"],
                         capture_output=True, text=True, check=True).stdout
    return [l.split(",")[-1].strip() for l in out.splitlines() if l and not l.startswith("#")]


def main() -> None:
    video, log = sys.argv[1], sys.argv[2]
    rows = [json.loads(l) for l in open(log)]
    h = hashes(video)
    if len(h) != len(rows) + 1 and len(h) != len(rows):
        raise SystemExit(f"{video}: {len(h)} frames, {len(rows)} log rows")
    bad = []
    for i in range(1, min(len(rows), len(h))):
        r, p = rows[i], rows[i - 1]
        if "turrets" in r:
            moved = r["state"] == "playing" and r["tick"] != p["tick"]
        else:
            moved = any(e.startswith("key") for e in r["events"])
        if moved and h[i] == h[i - 1]:
            bad.append(i)
    teach = "turrets" not in rows[0]
    runs = [i for i in bad if i - 1 in bad]
    print(f"{video}: {len(h)} frames, {len(rows)} rows, frames that should have moved and did not: {len(bad)}"
          + (f" {bad[:8]}{' ...' if len(bad) > 8 else ''}" if bad else "")
          + (f"; in a row: {len(runs)}" if runs else ""))
    sys.exit(1 if (teach and bad) or runs else 0)


if __name__ == "__main__":
    main()
