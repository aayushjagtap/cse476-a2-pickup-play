#!/usr/bin/env python3
"""
CI-only helper (not part of the app). A5 release smoke test and failure test.
Runs against whatever APK is installed (the release-signed APK), starting from a clean install:
  Workflow 1  pick a sport
  Workflow 2  create a pickup session (and it survives an app restart)
  Workflow 3  join a pickup session (and it survives an app restart)
  Failure     location permission refused for "Nearest first"
  Extra       no network (airplane mode): the core workflow still works offline
argv[1] = output dir. Writes report.md, results.json and screenshots.
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ui_check as u  # noqa: E402

PKG = u.PKG
results = []


def record(name, action, expected, observed, passed, shot):
    results.append({"name": name, "action": action, "expected": expected,
                    "observed": observed, "outcome": "Pass" if passed else "Fail", "screenshot": shot})
    u.check(passed, f"{name}: {observed}")


def cold_restart():
    u.sh(f"am force-stop {PKG}")
    time.sleep(1.0)
    u.sh(f"am start -W -n {PKG}/.MainActivity")
    time.sleep(2.0)
    u.wait_for("What do you want to play?", timeout=10)


def titles():
    return [n.get("text") for n in u.dump().iter("node")
            if (n.get("resource-id") or "").endswith(":id/session_title")]


def main():
    for k in ["window_animation_scale", "transition_animation_scale", "animator_duration_scale"]:
        u.sh(f"settings put global {k} 0")
    u.sh("cmd connectivity airplane-mode disable")
    u.set_display(1080, 2400, 420)
    u.sh(f"pm clear {PKG}")
    u.sh(f"pm revoke {PKG} android.permission.ACCESS_FINE_LOCATION")
    u.sh(f"pm revoke {PKG} android.permission.ACCESS_COARSE_LOCATION")
    u.restart_app()
    u.rotate(False)

    info = u.sh(f"dumpsys package {PKG}")
    version = next((l.strip() for l in info.splitlines() if "versionName=" in l), "?")
    flags = next((l.strip() for l in info.splitlines() if l.strip().startswith("pkgFlags=")), "?")
    u.log(f"Installed build: {version}; {flags}")
    u.log(f"Debuggable: {'DEBUGGABLE' in flags}")

    # ---------------------------------------------------------------- Workflow 1
    u.log("\n### Workflow 1: pick a sport (fresh install)")
    launched = u.wait_for("What do you want to play?", timeout=10) is not None
    u.shot("w1a_sport_picker")
    u.tap("Basketball")
    header = u.wait_for("Basketball sessions", contains=True, timeout=6) is not None
    t = titles()
    only_bball = ("Friday night runs" in t and "Chill shootaround" in t and "Small-sided soccer" not in t)
    u.shot("w1b_basketball_list")
    record("Workflow 1: Pick a sport",
           "Fresh install of the release APK. Launch the app and tap Basketball on the sport picker.",
           "The app opens to \"What do you want to play?\". Tapping Basketball opens a list titled "
           "\"Basketball sessions\" that shows only basketball sessions.",
           f"Launched to the sport picker: {launched}. Header \"Basketball sessions\" shown: {header}. "
           f"Sessions listed: {', '.join(t)}.",
           launched and header and only_bball, "w1b_basketball_list.png")

    # ---------------------------------------------------------------- Workflow 2
    u.log("\n### Workflow 2: create a pickup session")
    u.tap(rid="create_button")
    u.wait_for(rid="title_input", timeout=6)
    u.type_into("title_input", "Release smoke game")
    u.type_into("location_input", "Munn Field")
    u.hide_keyboard()
    u.tap("Competitive", scroll=True)
    u.tap_node(u.find_scrolling(rid="submit_button"))
    confirmed = u.wait_for("Session created", contains=True, timeout=5) is not None
    t = titles()
    listed = "Release smoke game" in t
    hosting = u.find("Hosting") is not None
    u.shot("w2a_created")
    cold_restart()
    u.tap("Basketball")
    u.wait_for("Basketball sessions", contains=True, timeout=6)
    kept = "Release smoke game" in titles()
    u.shot("w2b_after_restart")
    record("Workflow 2: Create a pickup session",
           "On the Basketball list, tap Create session, enter \"Release smoke game\" at \"Munn Field\", "
           "choose Competitive, tap Create session. Then force-stop and relaunch the app.",
           "\"Session created. You're hosting.\" appears and the new session is at the top of the list "
           "with a Hosting badge. It is still there after the app restarts.",
           f"Confirmation shown: {confirmed}. In the list: {listed}. Hosting badge: {hosting}. "
           f"Still listed after restart: {kept}.",
           confirmed and listed and hosting and kept, "w2a_created.png")

    # ---------------------------------------------------------------- Workflow 3
    u.log("\n### Workflow 3: join a pickup session")
    u.tap("Chill shootaround", scroll=True)
    before = u.wait_for("3 / 8 players", timeout=6) is not None
    u.tap("Join session", scroll=True)
    joined = u.wait_for("You're in! See you there.", timeout=5) is not None
    count = u.find("4 / 8 players") is not None or u.find_scrolling("4 / 8 players") is not None
    leave = u.find("Leave session") is not None or u.find_scrolling("Leave session") is not None
    u.shot("w3a_joined")
    u.back()
    badge = u.wait_for("Joined", timeout=5) is not None
    cold_restart()
    u.tap("Basketball")
    u.wait_for("Basketball sessions", contains=True, timeout=6)
    kept = u.find("Joined") is not None or u.find_scrolling("Joined") is not None
    u.shot("w3b_after_restart")
    record("Workflow 3: Join a pickup session",
           "Open \"Chill shootaround\" (3 / 8 players) and tap Join session. Go back, then force-stop and "
           "relaunch the app.",
           "Status changes to \"You're in! See you there.\", players go from 3 / 8 to 4 / 8, the button "
           "becomes Leave session, and the list shows a Joined badge that survives a restart.",
           f"Showed 3 / 8 before: {before}. \"You're in!\": {joined}. 4 / 8 after: {count}. "
           f"Leave session button: {leave}. Joined badge: {badge}. Still joined after restart: {kept}.",
           before and joined and count and leave and badge and kept, "w3a_joined.png")

    # ---------------------------------------------------------------- Failure test
    u.log("\n### Failure test: location permission refused")
    order_before = titles()
    u.tap(rid="nearest_chip")
    dialog = u.wait_for("While using the app", contains=True, timeout=8) is not None
    u.shot("f1a_permission_dialog")
    root = u.dump()
    deny = next((n for n in root.iter("node")
                 if "Don" in (n.get("text") or "") and "allow" in (n.get("text") or "")), None)
    if deny is not None:
        u.tap_node(deny)
    st = u.wait_for("Location permission denied", contains=True, timeout=6)
    msg = st.get("text") if st is not None else ""
    chip = u.find(rid="nearest_chip")
    chip_off = chip is not None and chip.get("checked") == "false"
    order_after = titles()
    no_dist = u.find("mi away", contains=True) is None
    u.shot("f1b_permission_denied")
    u.tap("Friday night runs", scroll=True)
    usable = u.wait_for("IM Sports-West, Court 2", timeout=6) is not None
    u.back()
    bad, out = u.crashed()
    record("Failure test: location permission refused",
           "On the Basketball list, tap Nearest first and choose Don't allow in the system permission "
           "dialog. Then open a session.",
           "The app does not crash. Nearest first turns back off, the list stays in its normal order with no "
           "distances, and a message says the permission was denied and distances are unavailable. The rest "
           "of the app keeps working.",
           f"Permission dialog appeared: {dialog}. Message: \"{msg}\". Chip back off: {chip_off}. "
           f"Order unchanged: {order_before == order_after}. No distances: {no_dist}. "
           f"Session detail still opens: {usable}. Crash: {bad}.",
           dialog and bool(msg) and chip_off and order_before == order_after and no_dist and usable and not bad,
           "f1b_permission_denied.png")

    # ---------------------------------------------------------------- Extra: offline
    u.log("\n### Extra failure test: no network")
    u.sh("cmd connectivity airplane-mode enable")
    time.sleep(3)
    u.tap(rid="create_button")
    u.wait_for(rid="title_input", timeout=6)
    u.type_into("title_input", "Offline game")
    u.type_into("location_input", "IM West")
    u.hide_keyboard()
    u.tap_node(u.find_scrolling(rid="submit_button"))
    created = u.wait_for("Session created", contains=True, timeout=5) is not None
    listed = "Offline game" in titles()
    u.shot("f2_offline_created")
    bad, out = u.crashed()
    u.sh("cmd connectivity airplane-mode disable")
    record("Extra: no network (airplane mode)",
           "Turn on airplane mode, then create a session \"Offline game\".",
           "Creating, listing and joining sessions need no network, so the session is created and listed "
           "normally with no error or crash.",
           f"Created: {created}. Listed: {listed}. Crash: {bad}.",
           created and listed and not bad, "f2_offline_created.png")

    bad, out = u.crashed()
    u.check(not bad, "No crash in logcat during the whole run")
    u.log(f"\n**{len(u.failures)} failure(s)**")
    with open(os.path.join(u.OUT, "results.json"), "w") as f:
        json.dump({"build": version, "flags": flags, "results": results}, f, indent=2)
    with open(os.path.join(u.OUT, "report.md"), "w") as f:
        f.write("\n".join(u.report) + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        u.check(False, f"aborted: {e!r}")
        u.shot("ERROR")
        with open(os.path.join(u.OUT, "results.json"), "w") as f:
            json.dump({"results": results, "error": repr(e)}, f, indent=2)
        with open(os.path.join(u.OUT, "report.md"), "w") as f:
            f.write("\n".join(u.report) + "\n")
