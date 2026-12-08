#!/usr/bin/env python3
"""Drop a take's stale frames, so frame n of the result is game frame n. While the window could not draw, the take
drivers paused the whole tree and logged each such frame as {"stale": true} (capture/film_driver.gd and
teach_driver.gd, _hold_for_window); Movie Maker still wrote a frame for it, a repeat of the last picture. The takes
are silent (the drivers mute the master bus), so only the video is kept.

Writes capture/clean/take-<name>-log.jsonl (the remaining rows, renumbered) and, only when there are stale frames,
capture/clean/take-<name>.mov (H.264, CRF 10); a take with none is used as it is.

    python3 tools/clean_take.py turrets
"""
import json, subprocess, sys
from pathlib import Path

CAP = Path(__file__).resolve().parents[1] / "capture"


def main() -> None:
    name = sys.argv[1]
    rows = [json.loads(l) for l in (CAP / f"take-{name}-log.jsonl").read_text().splitlines()]
    stale = [r["frame"] for r in rows if r.get("stale")]
    keep = [r for r in rows if not r.get("stale")]
    for i, r in enumerate(keep):
        r["frame"] = i
    out = CAP / "clean"
    out.mkdir(exist_ok=True)
    (out / f"take-{name}-log.jsonl").write_text("".join(json.dumps(r, separators=(",", ":"), ensure_ascii=False) + "\n" for r in keep))
    video = out / f"take-{name}.mov"
    if stale:
        runs = []
        for n in stale:
            if runs and n == runs[-1][1] + 1:
                runs[-1][1] = n
            else:
                runs.append([n, n])
        drop = "+".join(f"between(n\\,{a}\\,{b})" for a, b in runs)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(CAP / f"take-{name}.avi"), "-map", "0:v",
                        "-vf", f"select='not({drop})',setpts=N/30/TB", "-r", "30", "-c:v", "libx264", "-preset", "medium",
                        "-crf", "10", "-pix_fmt", "yuv420p", str(video)], check=True)
    elif video.exists():
        video.unlink()
    print(f"take-{name}: {len(rows)} rows, {len(stale)} stale" + (f" (frames {stale[0]}-{stale[-1]})" if stale else "")
          + (f" -> {video.relative_to(CAP.parent)}" if stale else ", the AVI is used as it is"))


if __name__ == "__main__":
    main()
