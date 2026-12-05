### First launch: sample sessions seeded
PASS  Basketball list opened
PASS  Basketball shows the 3 samples: ['Friday night runs', 'Chill shootaround', 'Competitive 5v5']

### Join a session, then create one for another sport
PASS  Before joining: 3 / 8 players
PASS  Joined
PASS  Create confirmed
PASS  Navigated to the Tennis list
PASS  Created session shown before restart
      screenshot a4_1_before_restart.png

### Restart 1: created session and join survive
PASS  App process fully stopped (restart 1)
PASS  Relaunched to the sport picker
PASS  Tennis list opened
PASS  Created session still in Tennis list after restart: ['Persist test match', 'Doubles hit']
PASS  Created session not duplicated
PASS  Still marked Hosting
      screenshot a4_2_tennis_after_restart.png
PASS  Created session detail intact (location)
PASS  Created session detail intact (1 / 10 players)
PASS  Basketball list opened
PASS  Basketball samples not duplicated: ['Friday night runs', 'Chill shootaround', 'Competitive 5v5']
PASS  'Joined' badge survived restart
PASS  Join survived restart: 4 / 8 players
      screenshot a4_3_joined_after_restart.png
PASS  Left: back to 3 / 8 players

### Restart 2: leave survives, still no duplicates
PASS  App process fully stopped (restart 2)
PASS  Relaunched to the sport picker
PASS  Basketball list opened
PASS  Basketball samples still 3: ['Friday night runs', 'Chill shootaround', 'Competitive 5v5']
PASS  No 'Joined' badge after leaving + restart
PASS  Leave survived restart: 3 / 8 players
PASS  Join button offered again
      screenshot a4_4_left_after_restart.png
PASS  Tennis list opened
PASS  Created session still present exactly once

### Rotation still works with database-backed data
PASS  Created session visible in landscape
PASS  No crash in logcat

**0 failure(s)**
