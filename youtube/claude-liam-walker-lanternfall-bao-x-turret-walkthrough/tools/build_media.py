#!/usr/bin/env python3
"""Build media/<BID>.mp4 for the film's evidence beats from real material only: the 4K engine takes in capture/
(stale frames dropped by tools/clean_take.py), each take's own per-frame log, recorded tool output in recordings/,
and committed files of the repository at the film's source revision. Footage plays at its own speed. Where the
narration needs more time than the action, a real frame is held and the hold is labelled; where a beat skips part
of a take, the cut is labelled. Each beat lasts exactly its narration, rounded up to whole frames, so the final
assembly never retimes it.

    python3 tools/build_media.py [B05 B07 ...]
"""
import json, math, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

REEL = Path(__file__).resolve().parents[1]
REPO = REEL.parents[1]
TOOLS = REEL / "tools"
WORK = REEL / "media" / "_work"
CAP = REEL / "capture"
sys.path.insert(0, str(TOOLS))
from compose import FONT_FILES, wrap  # noqa: E402

W, H, FPS = 3840, 2160, 30
PAD, TITLE_Y, TOP, BOT = 211, 97, 346, 1901
VX, VY, VW, VH = PAD, TOP, 2764, 1555          # the take, 72% of 4K
PX, PW, PH = 3015, 614, 1555                   # the log panel beside it
INK, SOFT, GHOST, SPARK, PAGE, CARD, BORDER = "#3D3929", "#73705F", "#A9A491", "#D97757", "#FAF9F5", "#FFFFFF", "#E5E2D9"
DARK, PANEL_TXT, OK_GREEN, BAD_RED = "#202531", "#edf1f7", "#7FB77E", "#E07A6B"
STATE_FILL = {"Idle": (169, 164, 145), "Track": (226, 178, 52), "Fire": (217, 119, 87), "Cooldown": (88, 143, 196)}
SHA = (REEL / "FILM-SOURCE-REVISION.txt").read_text().strip()[:7]
SHEET = json.loads((REEL / "beat_sheet.json").read_text())
BEATS = {b["beat_id"]: b for b in SHEET["beats"]}
TILE = 24.0
FIXTURES = {
    "turrets": "fixtures: seed 7270 after Enter and R; Turret Kit + two Turret Mounts at the start; a 9999-HP wraith placed "
               "at tick 2350, removed 1 s after no turret holds it (the in-game label's end runs off the frame)",
    "engineer": "fixtures: seed 7270 after Enter; a 9999-HP wraith held still on the turret from tick 750 until it is destroyed",
    "starter-release": "no fixture: the teaching project's own release scene, arrow keys only",
    "solution-release": "no fixture: the teaching project's own release scene, arrow keys only",
}
TAKE_NAME = {"turrets": "turrets take", "engineer": "engineer take", "starter-release": "teach/starter release take",
             "solution-release": "teach/solution release take"}


def font(name, size):
    return ImageFont.truetype(str(FONT_FILES[name]), size)


def seek(f):
    """Input-seek time for movie frame f: a quarter frame early. ffmpeg starts at the first frame whose time is at or
    after the seek time, and f / 30 written with a few decimals can land just after frame f (e.g. 1319 / 30 =
    43.96667 > 43.966666...), which would start one frame late."""
    return (f - 0.25) / FPS if f > 0 else 0.0


def dur(bid):
    """The beat's length: its measured narration, rounded up to whole frames (as the final assembly does)."""
    return math.ceil(float(BEATS[bid]["actual_duration_s"]) * FPS - 1e-8) / FPS


def at(bid, phrase):
    """Estimated start of a phrase in the narration (character position over the measured length)."""
    text = BEATS[bid]["narration_text"]
    i = text.find(phrase)
    if i < 0:
        raise SystemExit(f"{bid}: phrase not in narration: {phrase!r}")
    return round(float(BEATS[bid]["actual_duration_s"]) * i / len(text), 2)


class Take:
    def __init__(self, name):
        self.name = name
        mov = CAP / "clean" / f"take-{name}.mov"
        self.src = str((mov if mov.exists() else CAP / f"take-{name}.avi").relative_to(REEL))
        self.log = str((CAP / "clean" / f"take-{name}-log.jsonl").relative_to(REEL))
        self.rows = [json.loads(l) for l in (REEL / self.log).read_text().splitlines()]
        self.last = len(self.rows) - 1

    def row(self, f):
        return self.rows[max(0, min(f, self.last))]

    def still(self, f):
        """A full-size PNG of movie frame f of the take (cached)."""
        out = WORK / "frames" / f"{self.name}-{f}.png"
        if not out.exists():
            out.parent.mkdir(parents=True, exist_ok=True)
            tmp = out.with_name(out.stem + ".part.png")   # an interrupted run never leaves a half-written still behind
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{seek(f):.5f}", "-i", str(REEL / self.src),
                            "-frames:v", "1", str(tmp)], check=True)
            tmp.replace(out)
        return str(out.relative_to(REEL))


# ---------------------------------------------------------------- layers

def text(t, x, y, size, color=INK, f="sans", w=0, align="left", t_in=0.0, t_out=None, fade=0.25, spacing=1.25):
    L = {"kind": "text", "text": t, "x": x, "y": y, "size": size, "color": color, "font": f, "w": w, "align": align,
         "spacing": spacing}
    if t_in or t_out is not None:
        L["t"] = [t_in, t_out if t_out is not None else 9999]
        L["fade"] = fade
    return L


def rect(x, y, w, h, fill=CARD, outline=BORDER, width=3, radius=28, t_in=0.0, t_out=None, fade=0.25):
    L = {"kind": "rect", "x": x, "y": y, "w": w, "h": h, "fill": fill, "outline": outline, "width": width, "radius": radius}
    if t_in or t_out is not None:
        L["t"] = [t_in, t_out if t_out is not None else 9999]
        L["fade"] = fade
    return L


def image(src, x, y, w, h, t_in=0.0, t_out=None, fade=0.0):
    L = {"kind": "image", "src": src, "x": x, "y": y, "w": w, "h": h}
    if t_in or t_out is not None:
        L["t"] = [t_in, t_out if t_out is not None else 9999]
        L["fade"] = fade
    return L


def chrome(title, source):
    return [text(title, PAD, TITLE_Y, 120, INK, "serif"),
            text(source, PAD, 2000, 40, SOFT, "sans", w=3000, spacing=1.2),
            text("@NikBearBrown", W - PAD - 420, 1996, 58, INK, "serif", w=420, align="right")]


def spec_write(bid, layers, duration):
    for L in layers:
        if "t" in L and L["t"][1] > duration:
            L["t"][1] = duration
    spec = {"out": f"media/{bid}.mp4", "duration": duration, "fps": FPS, "bg": PAGE, "base": str(REEL),
            "audio": None, "layers": layers}
    WORK.mkdir(parents=True, exist_ok=True)
    p = WORK / f"{bid}.json"
    p.write_text(json.dumps(spec, indent=1, ensure_ascii=False))
    subprocess.run([sys.executable, str(TOOLS / "compose.py"), str(p)], check=True)


def render_panel(name, width, height, duration, draw):
    """draw(img, t) paints one panel frame and returns a key (same key: same picture); stored as RGBA png-in-mov."""
    WORK.mkdir(parents=True, exist_ok=True)
    out = WORK / f"{name}.mov"
    n = math.ceil(duration * FPS - 1e-8) + 1
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{width}x{height}",
                          "-r", str(FPS), "-i", "-", "-c:v", "png", "-pix_fmt", "rgba", str(out)], stdin=subprocess.PIPE)
    last, last_bytes = None, None
    for i in range(n):
        img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        key = draw(img, i / FPS)
        if key is not None and key == last:
            p.stdin.write(last_bytes)
            continue
        b = img.tobytes()
        last, last_bytes = key, b
        p.stdin.write(b)
    p.stdin.close()
    if p.wait() != 0:
        raise SystemExit("panel encode failed: " + name)
    return str(out.relative_to(REEL))


def fit(d, s, f_name, size, room, min_size=22):
    while size > min_size and d.textlength(s, font=font(f_name, size)) > room:
        size -= 2
    return font(f_name, size)


# ---------------------------------------------------------------- gameplay timelines

class Timeline:
    """What the video box shows over a beat: real-time spans of one take, and labelled holds of real frames."""
    def __init__(self, bid, take):
        self.bid, self.take, self.segs, self.first = bid, take, [], None

    def video(self, f0, t0, t1, tag):
        f1 = f0 + round((t1 - t0) * FPS)
        if f1 > self.take.last:
            f_end = self.take.last
            t_end = t0 + (f_end - f0) / FPS
            self.segs.append(("video", f0, t0, t_end, tag))
            self.hold(f_end, t_end, t1, f"Held: frame {f_end}, the take's last frame")
        else:
            self.segs.append(("video", f0, t0, t1, tag))
        self.first = f0 if self.first is None else min(self.first, f0)
        return self

    def hold(self, f, t0, t1, tag):
        if t1 - t0 > 0.5 / FPS:
            self.segs.append(("hold", f, t0, t1, tag))
        self.first = f if self.first is None else min(self.first, f)
        return self

    def frame_at(self, t):
        for kind, f, t0, t1, _tag in self.segs:
            if t0 - 1e-9 <= t < t1 - 1e-9 or (t1 == self.segs[-1][3] and abs(t - t1) < 1e-6):
                return f + int(round((t - t0) * FPS)) if kind == "video" else f
        return None

    def span(self):
        return self.segs[0][2], self.segs[-1][3]

    def layers(self):
        out = []
        for kind, f, t0, t1, tag in self.segs:
            if kind == "video":
                out.append({"kind": "video", "src": self.take.src, "ss": seek(f), "x": VX, "y": VY, "w": VW, "h": VH,
                            "t": [t0, t1]})
            else:
                out.append(image(self.take.still(f), VX, VY, VW, VH, t0, t1))
                out.append(rect(VX + VW - 330, 250, 330, 76, fill=DARK, outline=None, width=0, radius=18,
                                t_in=t0, t_out=t1, fade=0.0))
                out.append(text("HELD FRAME", VX + VW - 300, 260, 46, "#F2B84B", "sans-medium", t_in=t0, t_out=t1, fade=0.0))
            out.append(text(tag, PAD, 262, 44, SOFT, "sans", w=VW - 360, t_in=t0, t_out=t1, fade=0.0))
        return out


def game_event(e):
    """A log event in a few words, or None for the ones the panel leaves out."""
    if e.startswith("key "):
        k = e[4:]
        return {"Enter": "Enter: run starts", "1": "card key 1", "R": "R: retry"}.get(k, f"{k} pressed")
    if e.startswith("move_"):
        d, s = e[5:].split(" ")
        return f"{d} {'held' if s == 'down' else 'released'}"
    if e.startswith("shot "):
        kv = dict(p.split("=") for p in e[5:].split(" "))
        return f"turret {int(kv['turret']) + 1} fires {float(kv['amount']):.1f}"
    if e.startswith("state "):
        a, b = e[6:].split(">")
        return {"levelup": "level-up screen", "lost": "run lost"}.get(b, f"{a} > {b}")
    if e.startswith("courier hit"):
        return "courier hit, HP " + e.split("=")[1]
    if e.startswith("level-up offer"):
        return None
    if e == "wraith held by no turret":
        return "no turret holds the wraith"
    if e.startswith("fixture: wraith removed"):
        return "fixture: wraith removed"
    if e.startswith("fixture: wraith"):
        return "fixture: wraith placed"
    if e.startswith("fixture: seed"):
        return "fixture: seed 7270"
    if e.startswith("fixture:"):
        return "fixture: turret cards"
    return e


def game_panel(name, tl, duration):
    take = tl.take
    rows = take.rows
    f_t, f_s, f_m, f_row, f_lab = font("serif", 60), font("sans", 32), font("mono", 34), font("sans", 33), font("sans-medium", 38)
    t_from, t_to = tl.span()
    first = tl.first

    def draw(img, t):
        f = tl.frame_at(t_from + t)
        if f is None:
            return None
        r = take.row(f)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((0, 0, PW - 1, PH - 1), 28, fill=CARD, outline=BORDER, width=3)
        d.text((34, 26), "Take log", font=f_t, fill=INK)
        d.text((36, 104), "one row per movie frame", font=f_s, fill=SOFT)
        d.text((36, 160), f"frame {f}  tick {r['tick']}", font=f_m, fill=INK)
        d.text((36, 206), f"{r['state']} · {r['courier']} HP {r['hp']}", font=f_s, fill=SOFT)
        y = 262
        d.line((34, y, PW - 34, y), fill=BORDER, width=3)
        y += 20
        wraith = r.get("wraith") or {}
        wid = wraith.get("id", -99)
        for k, tu in enumerate(r["turrets"]):
            d.text((36, y), f"Turret {k + 1}", font=f_lab, fill=INK)
            st = tu["state"]
            fill = STATE_FILL[st]
            cw = d.textlength(st, font=f_lab) + 30
            d.rounded_rectangle((PW - 36 - cw, y - 2, PW - 36, y + 48), 14, fill=fill)
            d.text((PW - 36 - cw + 15, y + 2), st, font=f_lab, fill="#FFFFFF")
            if tu["target"] >= 0:
                who = "wraith" if tu["target"] == wid else f"#{tu['target']}"
                line = f"target {who} at {tu['tiles']:.2f} tiles"
            else:
                line = "no target"
            d.text((36, y + 56), line, font=fit(d, line, "sans", 34, PW - 72), fill=INK)
            d.text((36, y + 100), f"HP {tu['hp']}", font=f_row, fill=SOFT)
            y += 160
        if not r["turrets"]:
            d.text((36, y), "no turret", font=f_lab, fill=SOFT)
            y += 60
        if wraith:
            d.line((34, y, PW - 34, y), fill=BORDER, width=3)
            y += 18
            d.text((36, y), "Wraith (fixture)", font=f_lab, fill=INK)
            y += 50
            for k, tu in enumerate(r["turrets"]):
                dist = math.dist((wraith["x"], wraith["y"]), (tu["x"], tu["y"])) / TILE
                d.text((36, y), f"to turret {k + 1}: {dist:.2f} tiles", font=f_row, fill=INK)
                y += 44
            y += 6
        d.line((34, y, PW - 34, y), fill=BORDER, width=3)
        y += 18
        d.text((36, y), "Events", font=f_lab, fill=INK)
        y += 52
        ev = []
        for rr in rows[first:f + 1]:
            for e in rr["events"]:
                s = game_event(e)
                if s:
                    ev.append((rr["frame"], s))
        room = (PH - 30 - y) // 46
        for fr, s in ev[-room:]:
            line = f"{fr}  {s}"
            d.text((36, y), line, font=fit(d, line, "sans", 34, PW - 72, 22), fill=INK if fr == f else SOFT)
            y += 46
        return f
    return render_panel(name, PW, PH, t_to - t_from, draw)


def teach_panel(name, tl, solution):
    take = tl.take
    f_t, f_s, f_m, f_big, f_lab = font("serif", 60), font("sans", 32), font("mono", 34), font("sans-medium", 96), font("sans-medium", 40)
    t_from, t_to = tl.span()
    first = tl.first

    def draw(img, t):
        f = tl.frame_at(t_from + t)
        if f is None:
            return None
        r = take.row(f)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((0, 0, PW - 1, PH - 1), 28, fill=CARD, outline=BORDER, width=3)
        d.text((34, 26), "Take log", font=f_t, fill=INK)
        d.text((36, 104), "teach/" + ("solution" if solution else "starter"), font=f_s, fill=SOFT)
        d.text((36, 160), f"frame {f}  tick {r['tick']}", font=f_m, fill=INK)
        d.line((34, 222, PW - 34, 222), fill=BORDER, width=3)
        d.text((36, 250), "distance", font=f_s, fill=SOFT)
        d.text((36, 292), f"{r['tenths'] / 10:.1f}", font=f_big, fill=INK)
        d.text((36 + d.textlength(f"{r['tenths'] / 10:.1f}", font=f_big) + 18, 340), "tiles", font=f_lab, fill=INK)
        d.text((36, 440), "turret", font=f_s, fill=SOFT)
        st = r["state"]
        cw = d.textlength(st, font=f_lab) + 30
        d.rounded_rectangle((36, 486, 36 + cw, 544), 14, fill=STATE_FILL[st])
        d.text((51, 492), st, font=f_lab, fill="#FFFFFF")
        d.text((36, 580), "holds", font=f_s, fill=SOFT)
        d.text((36, 622), "the enemy" if r["held"] else "nothing", font=f_lab, fill=INK if r["held"] else BAD_RED)
        d.line((34, 700, PW - 34, 700), fill=BORDER, width=3)
        d.text((36, 720), "Events", font=f_lab, fill=INK)
        ev = [(rr["frame"], e[4:] + " pressed") for rr in take.rows[first:f + 1] for e in rr["events"] if e.startswith("key")]
        y = 780
        for fr, s in ev[-18:]:
            d.text((36, y), f"{fr}  {s}", font=font("sans", 30), fill=INK if fr == f else SOFT)
            y += 40
        return f
    return render_panel(name, PW, PH, t_to - t_from, draw)


def gameplay(bid, tl, title, source, card_layers=()):
    d = dur(bid)
    layers = chrome(title, source)
    layers += tl.layers()
    t0, t1 = tl.span()
    panel = (teach_panel(bid + "-log", tl, tl.take.name.startswith("solution")) if tl.take.name.endswith("release")
             else game_panel(bid + "-log", tl, d))
    layers.append({"kind": "video", "src": panel, "ss": 0, "x": PX, "y": PY, "w": PW, "h": PH, "t": [t0, t1]})
    layers += list(card_layers)
    spec_write(bid, layers, d)
    BEATS[bid]["_media"] = {"take": tl.take.src, "log": tl.take.log,
                            "segments": [{"kind": k, "frame": f, "t": [round(a, 3), round(b, 3)], "label": tag}
                                         for k, f, a, b, tag in tl.segs]}


PY = VY


def source_line(take_name):
    return (f"Real engine capture of {SHA} · scripted input (capture/film_driver.gd) · {FIXTURES[take_name]}"
            if take_name in ("turrets", "engineer") else
            f"Real engine capture of {SHA} · scripted input (capture/teach_driver.gd) · {FIXTURES[take_name]}")


def rt(f0, f1):
    return f"Real time · frames {f0}–{f1}"


def b05():
    bid, d = "B05", dur("B05")
    tk = Take("turrets")
    t_in = at(bid, "F5 turns") - 20 / FPS
    tl = Timeline(bid, tk)
    tl.hold(0, 0.0, t_in, "Held: frame 0, the take's first frame, while the take is introduced")
    f_end = round((d - t_in) * FPS)
    tl.video(0, t_in, d, rt(0, f_end) + " of the turrets take, the run as it plays")
    gameplay(bid, tl, "Show · three turrets, one rule each tick", source_line("turrets"))


def b07():
    bid, d = "B07", dur("B07")
    tk = Take("turrets")
    fa = 1190 - round(at(bid, "a wraith") * FPS)
    t_hold, t_lv = (1268 - fa) / FPS, at(bid, "A level-up")
    tl = Timeline(bid, tk)
    tl.video(fa, 0.0, t_hold, rt(fa, 1268) + " of the turrets take")
    tl.hold(1268, t_hold, t_lv, "Held: frame 1268, turret 3 down to HP 2")
    t_end = t_lv + (1318 - 1272) / FPS
    tl.video(1272, t_lv, t_end, "After a cut · " + rt(1272, 1318) + ": the level-up screen")
    tl.hold(1318, t_end, d, "Held: frame 1318, the level-up screen's last frame")
    gameplay(bid, tl, "Show · Cooldown keeps its target", source_line("turrets"))


def closest(tk, k, f0, f1):
    best = None
    for r in tk.rows[f0:f1]:
        w = r.get("wraith") or {}
        if not w or k >= len(r["turrets"]):
            continue
        tu = r["turrets"][k]
        dd = math.dist((w["x"], w["y"]), (tu["x"], tu["y"])) / TILE
        if best is None or dd < best[0]:
            best = (dd, r["frame"])
    return best


def b09():
    bid, d = "B09", dur("B09")
    tk = Take("turrets")
    rel = next(r["frame"] for r in tk.rows[1330:] if r["turrets"][2]["target"] != 11 and r["frame"] > 1400)
    assert rel == 1471, rel
    c1, c2 = closest(tk, 0, 1190, 1520), closest(tk, 1, 1190, 1520)
    t_s1, t_s2, t_s3 = at(bid, "Six point oh three"), at(bid, "Seven point nine nine"), at(bid, "Eight point oh three")
    t_n, t_l = at(bid, "Neither other"), at(bid, "Later")
    tl = Timeline(bid, tk)
    f_a1 = 1319 + round(t_s1 * FPS)
    tl.video(1319, 0.0, t_s1, rt(1319, f_a1) + " of the turrets take: the wraith follows the courier")
    tl.hold(1426, t_s1, t_s2, "Still: frame 1426, 6.03 tiles from turret 3, still held")
    tl.hold(1470, t_s2, t_s3, "Still: frame 1470, 7.99 tiles, the last shot")
    tl.hold(1471, t_s3, t_n, "Still: frame 1471, 8.03 tiles: released, a moth taken on the same tick")
    t_mid = (t_n + t_l) / 2
    tl.hold(c1[1], t_n, t_mid, f"Still: frame {c1[1]}, the wraith {c1[0]:.2f} tiles from turret 1, its closest")
    tl.hold(c2[1], t_mid, t_l, f"Still: frame {c2[1]}, the wraith {c2[0]:.2f} tiles from turret 2, its closest")
    f_b = 2112 - round((at(bid, "a real defeat") - t_l) * FPS)
    tl.video(f_b, t_l, d, "After a cut · " + rt(f_b, min(tk.last, f_b + round((d - t_l) * FPS))) + ": far from the turrets")
    gameplay(bid, tl, "Show · held past six, let go past eight", source_line("turrets"))
    BEATS[bid]["_media"]["closest"] = {"turret_1": [round(c1[0], 3), c1[1]], "turret_2": [round(c2[0], 3), c2[1]]}


def b11():
    bid, d = "B11", dur("B11")
    tk = Take("engineer")
    t_a = at(bid, "the right arrow") - 30 / FPS
    t_b, t_c = at(bid, "A fixture holds"), at(bid, "The cap of one")
    f_b = 450 - round((at(bid, "Six HP") - t_b) * FPS)
    f_c = 820 - round((at(bid, "T deploys") - t_c) * FPS)
    tl = Timeline(bid, tk)
    tl.hold(0, 0.0, t_a, "Held: frame 0, the menu as the take starts (the Lamp-Head selected)")
    tl.video(0, t_a, t_b, rt(0, round((t_b - t_a) * FPS)) + " of the engineer take")
    tl.video(f_b, t_b, t_c, "After a cut · " + rt(f_b, f_b + round((t_c - t_b) * FPS)))
    tl.video(f_c, t_c, d, "After a cut · " + rt(f_c, f_c + round((d - t_c) * FPS)))
    gameplay(bid, tl, "Show · the Engineer deploys from the start", source_line("engineer"))


def terminal(lines, t_in, t_out, title, sub, highlight=()):
    """A recorded output, shown as it was written, in a dark card filling the content area."""
    x, y, w, h = PAD, TOP, W - 2 * PAD, BOT - TOP
    out = [rect(x, y, w, h, fill=DARK, outline=None, width=0, radius=28, t_in=t_in, t_out=t_out, fade=0.0),
           text(title, x + 70, y + 50, 56, PANEL_TXT, "sans-medium", t_in=t_in, t_out=t_out, fade=0.0),
           text(sub, x + 70, y + 130, 40, GHOST, "sans", w=w - 140, t_in=t_in, t_out=t_out, fade=0.0)]
    yy = y + 250
    for i, ln in enumerate(lines):
        col = PANEL_TXT
        if ln.startswith("FAIL") or "exit 1" in ln:
            col = BAD_RED
        elif ln.startswith("PASS") or "exit 0" in ln:
            col = OK_GREEN
        elif ln.strip().startswith("hint:"):
            col = "#F2B84B"
        if i in highlight:
            out.append(rect(x + 50, yy - 14, w - 100, 74 * (2 if len(ln) > 120 else 1) + 8, fill="#FFFFFF1A", outline=None,
                            width=0, radius=12, t_in=t_in, t_out=t_out, fade=0.0))
        out.append(text(ln, x + 70, yy, 44, col, "mono", w=w - 140, t_in=t_in, t_out=t_out, fade=0.0, spacing=1.35))
        yy += 74 * (2 if len(ln) > 120 else 1)
    return out


def b14():
    bid, d = "B14", dur("B14")
    tk = Take("starter-release")
    t_a = at(bid, "Eight point one") - 0.0
    f_a = 210 - round(t_a * FPS)
    t_card = at(bid, "The check says so")
    tl = Timeline(bid, tk)
    f_end = 278
    t_end = (f_end - f_a) / FPS
    tl.video(f_a, 0.0, t_end, rt(f_a, f_end) + " of the teach/starter release take")
    tl.hold(f_end, t_end, t_card, f"Held: frame {f_end}, 8.1 tiles, still held")
    lines = (REEL / "recordings/try-starter-check-release-before.txt").read_text().splitlines()
    card = terminal(lines, t_card, d, "GODOT_PROJECT=teach/starter ./scripts/run-test.sh check_release.gd 60",
                    "Recorded output, recordings/try-starter-check-release-before.txt (teach/starter at " + SHA + ", unchanged)",
                    highlight=(3, 4))
    card.append(text("Recorded tool output", PAD, 262, 44, SOFT, "sans", t_in=t_card, t_out=d, fade=0.0))
    gameplay(bid, tl, "Try · the starter keeps a target it should drop", source_line("starter-release"), card)


def b16():
    bid, d = "B16", dur("B16")
    tk = Take("solution-release")
    t_v = at(bid, "In the solution's scene")
    f_v = 210 - round((at(bid, "Eight point one") - t_v) * FPS)
    lines = (REEL / "recordings/try-starter-check-release-after.txt").read_text().splitlines()
    card = terminal(lines, 0.0, t_v, "GODOT_PROJECT=teach/starter ./scripts/run-test.sh check_release.gd 60",
                    "Recorded output after the one-line fix, recordings/try-starter-check-release-after.txt", highlight=(3,))
    card.append(text("Recorded tool output", PAD, 262, 44, SOFT, "sans", t_in=0.0, t_out=t_v, fade=0.0))
    tl = Timeline(bid, tk)
    tl.video(f_v, t_v, d, rt(f_v, min(tk.last, f_v + round((d - t_v) * FPS))) + " of the teach/solution release take")
    gameplay(bid, tl, "Try · the fix, in the scene", source_line("solution-release"), card)


# ---------------------------------------------------------------- evidence cards

def card_block(x, y, w, h, head, sub, lines, t_in, mono=False, size=40):
    out = [rect(x, y, w, h, t_in=t_in), text(head, x + 50, y + 40, 80, INK, "serif", w=w - 100, t_in=t_in),
           text(sub, x + 52, y + 150, 38, SOFT, "sans", w=w - 104, t_in=t_in)]
    yy = y + 250
    for ln in lines:
        f = "mono" if mono else "sans"
        out.append(text(ln, x + 52, yy, size, INK, f, w=w - 104, t_in=t_in, spacing=1.3))
        rows = len(wrap(ImageDraw.Draw(Image.new("RGBA", (1, 1))), ln, font(f, size), w - 104))   # as compose wraps it
        yy += int(size * 1.3) * rows + int(size * 0.35)
    return out


def b12():
    bid, d = "B12", dur("B12")
    run = (REPO / "evidence/assignment-9/menu-fix/RUN.txt").read_text().splitlines()
    n_ok = sum(1 for l in run if "-> exit 0" in l)
    pick = [l for l in run if any(k in l for k in ("test_turret_rules", "test_turret_timing.gd 144", "test_engineer", "test_teach_sync"))]
    mut = json.loads((REPO / "evidence/assignment-9/mutations/mutations.json").read_text())
    surv = [m for m in mut["mutations"] if not m["caught"]][0]
    cost = [l for l in (REPO / "evidence/assignment-9/cost-run2/SUMMARY.txt").read_text().splitlines() if l.startswith("per turret")]
    layers = chrome("What the checks say, as recorded",
                    "evidence/assignment-9/: menu-fix/RUN.txt (at 0400459; godot/ unchanged to " + SHA + ") · mutations/mutations.json · "
                    "cost-run2/SUMMARY.txt · menu-white-square/ · the level-up frame from the turrets take")
    cw, ch, gx, gy = 1680, 760, PAD, TOP
    t1, t2, t3, t4 = 0.3, at(bid, "Thirty-eight"), at(bid, "Three turrets scanning"), at(bid, "Bao's eyes")
    layers += card_block(gx, gy, cw, ch, f"{n_ok} of {len(run)} game runs exit 0",
                         "./scripts/run-test.sh, the real main scene, input sent as events; the 23 earlier runs at their baseline counts",
                         [l.replace("./scripts/run-test.sh ", "") for l in pick], t1, mono=True, size=38)
    layers += card_block(gx + cw + 58, gy, cw, ch, f"{mut['caught']} of {mut['total']} mutations caught",
                         "scripts/mutation-a9.py: each mutation must fail a test on an assertion",
                         [f"Survivor: {surv['id']}", f"{surv['stands_for']}",
                          "a freed reference compares equal to null in Godot 4.7, so removing is_instance_valid() changes nothing"],
                         t2, size=46)
    layers += card_block(gx, gy + ch + 35, cw, ch, "Cost: about 68 µs per turret per tick",
                         "scripts/cost-turrets.sh · 3 turrets, 220 enemies · 3 fresh processes per condition · Apple M4",
                         [l.replace("per turret per tick, ", "") for l in cost], t3, mono=True, size=38)
    x4, y4 = gx + cw + 58, gy + ch + 35
    layers.append(rect(x4, y4, cw, ch, t_in=t4))
    layers.append(text("Found by Bao's play checks, fixed", x4 + 50, y4 + 40, 64, INK, "serif", t_in=t4))
    ws = "evidence/assignment-9/menu-white-square/"
    for k, (sub, src) in enumerate([("menu, before", ws + "before/menu-engineer.png"), ("menu, after", ws + "after/menu-engineer.png")]):
        layers.append(image("../../" + src, x4 + 50 + k * 540, y4 + 150, 500, 282, t_in=t4))
        layers.append(text(sub, x4 + 50 + k * 540, y4 + 445, 32, SOFT, t_in=t4))
    lv = Take("turrets").still(1300)
    layers.append(image(lv, x4 + 1130, y4 + 150, 500, 282, t_in=t4))
    layers.append(text("card text wraps (take frame 1300)", x4 + 1130, y4 + 445, 30, SOFT, w=520, t_in=t4))
    layers.append(text("The white square: the HUD drew a texture nothing held (teach/DEBUGGING.md). Card text ran off the "
                       "card; it now wraps.", x4 + 50, y4 + 520, 44, INK, "sans", w=cw - 100, t_in=t4))
    spec_write(bid, layers, d)


def b18():
    bid, d = "B18", dur("B18")
    layers = chrome("What the checks prove, and what they don't",
                    "teach/REPORT.md §2–3 (the tryout of 8 December, as Bao reported it) · teach/TUTORIAL.md · TEST-REPORT.md · at " + SHA)
    cw = 1680
    t1, t2, t3, t3b = 0.3, at(bid, "They don't prove"), at(bid, "One real tryout"), at(bid, "In response")
    t4, t5 = at(bid, "four predicted mistakes"), at(bid, "The next step")
    layers += card_block(PAD, TOP, cw, 470, "They prove",
                         "rule suites through the real main scene; no test calls decide()",
                         ["The six turret rules hold through the real loop at 30, 60 and 144 fps.",
                          "Each exercise check fails on the starter, on an assertion, and passes on the solution."], t1, size=44)
    layers += card_block(PAD + cw + 58, TOP, cw, 470, "They don't prove",
                         "a passing check is not a learner who understood",
                         ["That anyone can learn from the tutorial.",
                          "Beyond the one tryout, claims about teaching are predictions."], t2, size=44)
    y = TOP + 500
    layers += card_block(PAD, y, cw, 760, "The tryout, 8 December 2026",
                         "reported by Bao · one person, outside the learner the brief names",
                         ["Had not taken this course or used Godot.",
                          "Played the game, then X1, X2, X3 and X5 from the starter.",
                          "Every check passed in the end; no stuck point reported.",
                          "X4, the written explanation, was not completed."], t3, size=42)
    layers.append(text("In response (TUTORIAL.md §2, §6, §9): first-run guidance, and that passing the four code checks "
                       "does not replace the written explanation.", PAD + 52, y + 600, 40, SPARK, "sans-medium", w=cw - 104,
                       t_in=t3b))
    rows = [("1", "or in the deploy condition"), ("2", "< 6 for \u201cwithin 6 tiles\u201d"),
            ("3", "nearest first, alive after"), ("4", "bonuses multiplied (3.12)")]
    x = PAD + cw + 58
    layers.append(rect(x, y, cw, 760, t_in=t4))
    layers.append(text("Bao's predicted mistakes", x + 50, y + 40, 80, INK, "serif", t_in=t4))
    layers.append(text("each caught by its check when written by hand · in the tryout: not shown either way", x + 52, y + 150,
                       38, SOFT, "sans", w=cw - 104, t_in=t4))
    for k, (n, p_) in enumerate(rows):
        yy = y + 290 + k * 105
        layers.append(text(n, x + 60, yy, 48, SPARK, "sans-medium", t_in=t4 + 0.2 * k))
        layers.append(text(p_, x + 140, yy, 48, INK, "sans", t_in=t4 + 0.2 * k))
        layers.append(text("not shown", x + cw - 330, yy, 44, SOFT, "sans-medium", t_in=t4 + 0.2 * k))
    layers.append(rect(PAD, BOT - 200, W - 2 * PAD, 190, fill=DARK, outline=None, width=0, t_in=t5))
    layers.append(text("Next step: a tryout with the learner the tutorial was written for, a student past the course's "
                       "first seven assignments.", PAD + 60, BOT - 150, 52, PANEL_TXT, "sans-medium", w=W - 2 * PAD - 120,
                       t_in=t5))
    spec_write(bid, layers, d)


def b02b():
    bid, d = "B02B", dur("B02B")
    layers = chrome("Explain · why games use state machines",
                    "Sources, checked 8 December 2026: Jamey Pittman, The Pac-Man Dossier (pacman.holenet.info) · Jeff Orkin, "
                    "\u201cThree States and a Plan: The AI of F.E.A.R.\u201d, GDC 2006, session abstract (gdcvault.com/play/1013394)")
    cw = 1110
    t1, t2, t3 = at(bid, "Pac-Man's ghosts"), at(bid, "F.E.A.R."), at(bid, "Our own reading")
    layers += card_block(PAD, TOP, cw, 1555, "Pac-Man", "Namco, 1980 · Jamey Pittman, The Pac-Man Dossier",
                         ["\u201cthree mutually-exclusive modes of behavior \u2026 chase, scatter, and frightened\u201d",
                          "Chase and scatter alternate at set intervals; an energizer makes the ghosts frightened."],
                         t1, size=64)
    layers += card_block(PAD + cw + 44, TOP, cw, 1555, "F.E.A.R.", "Monolith Productions, 2005 · Jeff Orkin, GDC 2006",
                         ["\u201cthe Finite State Machine has only three states\u201d",
                          "A* plans the soldiers' actions as well as their paths."], t2, size=64)
    layers += card_block(PAD + 2 * (cw + 44), TOP, cw, 1555, "Why games use it", "our own reading, not a source",
                         ["Few states are easy to predict, to test and to show on screen.",
                          "The turret's F5 view draws all four."], t3, size=64)
    spec_write(bid, layers, d)


def b19():
    bid, d = "B19", dur("B19")
    layers = chrome("Who did what",
                    "CHANGE-BRIEF.md (sections marked BAO) · teach/REPORT.md · FRICTIONAL.md · godot/assets/art/ATTRIBUTION.md · at " + SHA)
    cw = 1680
    t1, t2, t3, t4 = 0.3, at(bid, "Claude Code wrote"), at(bid, "The Engineer and turret sprites"), at(bid, "The code you saw")
    layers += card_block(PAD, TOP, cw, 1000, "Bao", "decisions, words, the tryout",
                         ["chose the technique and the learner", "set every rule and number (CHANGE-BRIEF)",
                          "wrote the objectives, exercise plan, predictions and tutorial", "picked the art",
                          "organized and ran the tryout", "made the final decisions"], t1, size=58)
    layers += card_block(PAD + cw + 58, TOP, cw, 1000, "Claude Code", "the code, the checks and this film",
                         ["the turret and the Engineer", "the tests and mutation runs", "the teaching projects",
                          "teach/DEBUGGING.md", "the takes, the narration script and the edit of this film",
                          "(narration: Kokoro am_onyx, local)"], t2, size=58)
    layers.append(rect(PAD, TOP + 1040, W - 2 * PAD, 240, t_in=t3))
    layers.append(text("Art: the Engineer and turret sprites were generated with FLUX.1-schnell, run locally with mflux; "
                       "Apache-2.0 (godot/assets/art/ATTRIBUTION.md).", PAD + 50, TOP + 1080, 46, INK, "sans",
                       w=W - 2 * PAD - 100, t_in=t3))
    layers.append(rect(PAD, BOT - 230, W - 2 * PAD, 220, fill=DARK, outline=None, width=0, t_in=t4))
    full = (REEL / "FILM-SOURCE-REVISION.txt").read_text().strip()
    layers.append(text(f"The code shown is revision {SHA} ({full}), branch assignment-9.", PAD + 60, BOT - 160, 52,
                       PANEL_TXT, "sans-medium", w=W - 2 * PAD - 120, t_in=t4))
    spec_write(bid, layers, d)


BUILDERS = {"B02B": b02b, "B05": b05, "B07": b07, "B09": b09, "B11": b11, "B12": b12, "B14": b14, "B16": b16, "B18": b18, "B19": b19}


def main() -> None:
    only = sys.argv[1:] or list(BUILDERS)
    for bid in only:
        BUILDERS[bid]()
        print(bid, "built")
    media = {bid: BEATS[bid].get("_media") for bid in only if BEATS[bid].get("_media")}
    p = WORK / "media-segments.json"
    old = json.loads(p.read_text()) if p.exists() else {}
    old.update(media)
    p.write_text(json.dumps(old, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
