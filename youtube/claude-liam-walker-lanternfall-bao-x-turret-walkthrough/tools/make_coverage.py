#!/usr/bin/env python3
"""Write coverage.json from the takes themselves: every action time is found in the take's own per-frame log
(movie frame n = row n = n/30 s of the capture file), every capture is hashed as it is on disk, and the build id is
a hash of the film revision's source listing (see CAPTURE.md). Scope: the Assignment 9 features, as the film was
asked for (the turret state machine, the Engineer, the teaching projects' release scene); the game's earlier
features are not inventoried here.

    python3 tools/make_coverage.py
"""
import hashlib, json, math, subprocess
from pathlib import Path

REEL = Path(__file__).resolve().parents[1]
REPO = REEL.parents[1]
FPS = 30
REV = (REEL / "FILM-SOURCE-REVISION.txt").read_text().strip()


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build_id():
    listing = subprocess.run(["git", "-C", str(REPO), "ls-tree", "-r", REV, "--", "godot", "teach"],
                             capture_output=True, text=True, check=True).stdout
    return hashlib.sha256(listing.encode()).hexdigest()


def take(name):
    mov = REEL / "capture" / "clean" / f"take-{name}.mov"
    src = mov if mov.exists() else REEL / "capture" / f"take-{name}.avi"
    log = REEL / "capture" / "clean" / f"take-{name}-log.jsonl"
    return src, log, [json.loads(l) for l in log.read_text().splitlines()]


def first(rows, pred, after=0):
    return next(r["frame"] for r in rows[after:] if pred(r))


def s(frame):
    return round(frame / FPS, 3)


def ev(cap, bid, f_before, f_action, f_after, observation, riff):
    return {"capture": cap, "beat_id": bid, "start_s": s(f_before), "action_s": s(f_action), "end_s": s(f_after),
            "frames": [f_before, f_action, f_after], "observation": observation, "riff": riff}


def main():
    bid_ = build_id()
    caps, rows = {}, {}
    for name in ["turrets", "engineer", "starter-release", "solution-release"]:
        src, log, r = take(name)
        caps[name] = {"path": str(src.relative_to(REEL)), "sha256": sha256(src), "build_id": bid_,
                      "method": "scripted-input", "input_log": str(log.relative_to(REEL)),
                      "driver": "capture/film_driver.gd" if name in ("turrets", "engineer") else "capture/teach_driver.gd",
                      "dry_run_log": f"capture/take-{name}-dryrun.jsonl"}
        rows[name] = r
    T, E, S, O = rows["turrets"], rows["engineer"], rows["starter-release"], rows["solution-release"]
    has = lambda r, p: any(e.startswith(p) for e in r["events"])
    f_enter = first(T, lambda r: has(r, "key Enter"))
    f_f5 = first(T, lambda r: has(r, "key F5"))
    f_t = [r["frame"] for r in T if has(r, "key T")]
    f_track = first(T, lambda r: any(t["state"] == "Track" for t in r["turrets"]))
    f_shot = first(T, lambda r: has(r, "shot"))
    f_idle_after = first(T, lambda r: all(t["state"] == "Idle" for t in r["turrets"]), f_shot)
    # turret 1 keeps its target through Cooldown, then fires on it again
    f_co_keep = first(T, lambda r: len(r["turrets"]) == 3 and r["turrets"][0]["state"] == "Cooldown" and r["turrets"][0]["target"] >= 0)
    keep_id = T[f_co_keep]["turrets"][0]["target"]
    f_refire = first(T, lambda r: r["turrets"][0]["state"] == "Fire", f_co_keep)
    f_w = first(T, lambda r: has(r, "fixture: wraith (9999"))
    wid = T[f_w]["wraith"]["id"]
    f_hp4 = first(T, lambda r: len(r["turrets"]) == 3 and r["turrets"][2]["hp"] == 4, f_w)
    f_hp2 = first(T, lambda r: r["turrets"][2]["hp"] == 2, f_hp4)
    f_lv = first(T, lambda r: r["state"] == "levelup", f_w)
    f_lv_end = first(T, lambda r: r["state"] == "playing", f_lv)
    f_past6 = first(T, lambda r: r["turrets"][2]["target"] == wid and r["turrets"][2]["tiles"] > 6, f_lv_end)
    f_rel = first(T, lambda r: r["turrets"][2]["target"] != wid, f_past6)
    last_d = T[f_rel - 1]["turrets"][2]["tiles"]

    def dist(r, k):
        w, t = r["wraith"], r["turrets"][k]
        return math.dist((w["x"], w["y"]), (t["x"], t["y"])) / 24

    near = {}
    for k in (0, 1):
        cand = [(dist(r, k), r["frame"]) for r in T[f_w:f_rel + 60] if r.get("wraith") and "x" in r["wraith"]]
        near[k] = min(cand)
        assert not any(r["turrets"][k]["target"] == wid for r in T[f_w:f_rel + 60]), k
    f_lost = first(T, lambda r: r["state"] == "lost")
    f_r = first(T, lambda r: has(r, "key R"))
    w_gone = first(T, lambda r: has(r, "fixture: wraith removed"))
    hits_after = [r["frame"] for r in T[w_gone:f_lost + 1] if has(r, "courier hit")]

    e_right = first(E, lambda r: has(r, "key Right"))
    e_start = first(E, lambda r: has(r, "key Enter"))
    e_w = first(E, lambda r: has(r, "fixture: wraith"))
    e_gone = first(E, lambda r: not r["turrets"], e_w)
    e_t2 = [r["frame"] for r in E if has(r, "key T")][-1]

    s81 = first(S, lambda r: r["tenths"] == 81)
    o80 = first(O, lambda r: r["tenths"] == 80)
    o81 = first(O, lambda r: r["tenths"] == 81)
    o61 = first(O, lambda r: r["tenths"] == 61, o81)
    o60 = first(O, lambda r: r["tenths"] == 60, o61)
    assert S[s81 + 30]["held"] and not O[o81]["held"] and O[o60]["held"] and not O[o61]["held"]

    features = [
        {"id": "debug-view-f5", "status": "implemented", "evidence": [ev(
            "turrets", "B05", f_enter, f_f5, f_t[0] + 30,
            f"F5 (frame {f_f5}) turns on the debug view: the 6-tile acquire ring and the 8-tile release ring around each turret, "
            "and a label with the state and HP.",
            "The view only reads the brains; nothing in the decision changes when it is on.")]},
        {"id": "turret-deploy-and-cap", "status": "implemented", "evidence": [ev(
            "turrets", "B05", f_t[0] - 5, f_t[0], f_t[2] + 5,
            f"T places turret 1 at the courier's feet (frame {f_t[0]}); the HUD counts down the 300-tick deploy cooldown; "
            f"turret 2 at frame {f_t[1]}, turret 3 at frame {f_t[2]}; the HUD then reads Turrets 3/3 · full.",
            "Deploying is a separate rule from the brain: alive, unlocked, cooldown over and under the cap, all at once.")]},
        {"id": "fsm-idle-track-fire-cooldown", "status": "implemented", "evidence": [ev(
            "turrets", "B05", f_track - 10, f_track, f_idle_after + 5,
            f"A moth crosses a 6-tile ring: the turret's label reads Track (frame {f_track}), a tracer at frame {f_shot} "
            f"(Fire lasts one tick), Cooldown, then Idle at frame {f_idle_after}.",
            "Fire for a single tick keeps the shot count exact; the 45-tick Cooldown is the real rate limit.")]},
        {"id": "cooldown-keeps-target", "status": "implemented", "evidence": [ev(
            "turrets", "B07", f_co_keep - 10, f_co_keep, f_refire + 5,
            f"Turret 1 in Cooldown still holds target #{keep_id} (frame {f_co_keep}), its line on it and the barrel turning; "
            f"it fires again at frame {f_refire}.",
            "Turning during Cooldown means the next shot can go on the first tick it is allowed.")]},
        {"id": "turret-takes-contact-damage", "status": "implemented", "evidence": [ev(
            "turrets", "B07", f_w - 5, f_hp4, f_hp2 + 10,
            f"The 9999-HP wraith (fixture, frame {f_w}) walks through turret 3: HP 6 to 4 (frame {f_hp4}) to 2 (frame {f_hp2}).",
            "Turrets are targets too; the 48-tick hit gap keeps one enemy from destroying one in a frame.")]},
        {"id": "levelup-card-text-wraps", "status": "implemented", "evidence": [ev(
            "turrets", "B07", f_lv - 5, f_lv, f_lv_end,
            f"The level-up screen (frame {f_lv}) shows card descriptions wrapped inside their cards, the fix from Bao's play check.",
            "Found by a person looking at the screen; no check had caught it.")]},
        {"id": "hysteresis-held-between-6-and-8", "status": "implemented", "evidence": [ev(
            "turrets", "B09", f_past6 - 30, f_past6, f_rel - 1,
            f"Turret 3 still holds the wraith past 6 tiles ({T[f_past6]['turrets'][2]['tiles']:.2f} at frame {f_past6}) and fires "
            f"at it at {last_d:.2f} tiles (frame {f_rel - 1}).",
            "Two thresholds instead of one: a target at the edge cannot make the turret flicker between Track and Idle.")]},
        {"id": "release-beyond-8", "status": "implemented", "evidence": [ev(
            "turrets", "B09", f_rel - 15, f_rel, f_rel + 30,
            f"At {T[f_rel]['wraith'] and round(dist(T[f_rel], 2), 2)} tiles (frame {f_rel}) turret 3 lets the wraith go and, on the same "
            f"tick, takes a moth at {T[f_rel]['turrets'][2]['tiles']:.2f} tiles.",
            "Release and reselection happen in one decide() call, so no tick is wasted idle.")]},
        {"id": "acquire-only-within-6", "status": "implemented", "evidence": [ev(
            "turrets", "B09", near[0][1] - 30, near[0][1], near[0][1] + 30,
            f"Turrets 1 and 2 never take the wraith: its closest is {near[0][0]:.2f} tiles from turret 1 (frame {near[0][1]}) and "
            f"{near[1][0]:.2f} from turret 2 (frame {near[1][1]}).",
            "Six point zero one is outside six: the boundary is exact, which is what exercise X2's boundary case tests.")]},
        {"id": "defeat-and-retry", "status": "implemented", "evidence": [ev(
            "turrets", "B09", f_lost - 60, f_lost, f_r + 40,
            f"Far from the turrets, after the wraith was removed (frame {w_gone}), moths hit the courier {len(hits_after)} times; "
            f"the run is lost at frame {f_lost}; R (frame {f_r}) starts a new run with no turrets and deploying locked.",
            "A retry resets the turrets with the run: they are run state, not saved progress.")]},
        {"id": "engineer-on-the-menu", "status": "implemented", "evidence": [ev(
            "engineer", "B11", 0, e_right, e_start,
            f"Right on the post office menu (frame {e_right}) shows the Engineer's sprite (no white square), name and specialty: "
            "Beam · Deploys turrets from the start (T) · 14 HP.",
            "The preview holds its texture now; the white square was a texture freed before it was drawn.")]},
        {"id": "engineer-deploys-on-tick-1", "status": "implemented", "evidence": [ev(
            "engineer", "B11", e_start - 10, e_start, e_start + 30,
            f"Enter and T together (frame {e_start}): the Engineer starts with 14 HP and a turret is placed on the first tick, "
            "with no card.",
            "The Engineer starts with deploying unlocked and a cap of one; the Lamp-Head needs the Turret Kit card.")]},
        {"id": "turret-destroyed-frees-the-cap", "status": "implemented", "evidence": [ev(
            "engineer", "B11", e_w - 10, e_gone, e_t2 + 20,
            f"A held-still 9999-HP wraith (fixture, frame {e_w}) wears the turret's 6 HP down; it is gone at frame {e_gone}; "
            f"back on the spot, T (frame {e_t2}) deploys a new one.",
            "The cap counts living turrets, so losing one is what makes room for the next.")]},
        {"id": "teach-starter-release-bug", "status": "implemented", "evidence": [ev(
            "starter-release", "B14", s81 - 30, s81, s81 + 60,
            f"In teach/starter's release scene the enemy reaches 8.1 tiles (frame {s81}) and the turret still holds it and fires.",
            "The starter's should_release_target() returns false: the stub the learner replaces in exercise X5.")]},
        {"id": "teach-solution-release", "status": "implemented", "evidence": [ev(
            "solution-release", "B16", o80, o81, o60 + 20,
            f"In teach/solution's scene: held at 8.0 (frame {o80}), released at 8.1 (frame {o81}), idle at 6.1 (frame {o61}), "
            f"locked on again at 6.0 (frame {o60}).",
            "Coming back in, the turret stays idle until six: the same hysteresis as the game, in the greybox sandbox.")]},
    ]
    cov = {"schema_version": 1,
           "game": {"name": "walker-lanternfall-bao-x", "build_id": bid_, "source_revision": REV,
                    "build_id_method": "sha256 of `git ls-tree -r <revision> -- godot teach` (see CAPTURE.md)"},
           "scope": ("Assignment 9 features only, as the film was asked for: the turret state machine in the real game "
                     "(Lamp-Head with turret cards, the Engineer from the menu, F5 debug view), and the teaching projects' "
                     "release scene. The game's earlier features (Assignments 2-8) are not inventoried and not claimed; "
                     "this is not a complete walkthrough of the game."),
           "captures": caps, "features": features}
    (REEL / "coverage.json").write_text(json.dumps(cov, indent=1, ensure_ascii=False) + "\n")
    print("coverage.json:", len(features), "features;", {k: v["path"] for k, v in caps.items()})


if __name__ == "__main__":
    main()
