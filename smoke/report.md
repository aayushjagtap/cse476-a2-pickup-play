Installed build: versionName=1.0; pkgFlags=[ HAS_CODE ALLOW_CLEAR_USER_DATA ALLOW_BACKUP ]
Debuggable: False

### Workflow 1: pick a sport (fresh install)
      screenshot w1a_sport_picker.png
      screenshot w1b_basketball_list.png
PASS  Workflow 1: Pick a sport: Launched to the sport picker: True. Header "Basketball sessions" shown: True. Sessions listed: Friday night runs, Chill shootaround, Competitive 5v5.

### Workflow 2: create a pickup session
      screenshot w2a_created.png
      screenshot w2b_after_restart.png
PASS  Workflow 2: Create a pickup session: Confirmation shown: True. In the list: True. Hosting badge: True. Still listed after restart: True.

### Workflow 3: join a pickup session
      screenshot w3a_joined.png
      screenshot w3b_after_restart.png
PASS  Workflow 3: Join a pickup session: Showed 3 / 8 before: True. "You're in!": True. 4 / 8 after: True. Leave session button: True. Joined badge: True. Still joined after restart: True.

### Failure test: location permission refused
      screenshot f1a_permission_dialog.png
      screenshot f1b_permission_denied.png
PASS  Failure test: location permission refused: Permission dialog appeared: True. Message: "Location permission denied. Distances are unavailable, so sessions are shown in the normal order. Tap Nearest first to try again.". Chip back off: True. Order unchanged: True. No distances: True. Session detail still opens: True. Crash: False.

### Extra failure test: no network
      screenshot f2_offline_created.png
PASS  Extra: no network (airplane mode): Created: True. Listed: True. Crash: False.
PASS  No crash in logcat during the whole run

**0 failure(s)**
