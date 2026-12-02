# HC09 Career Editor

A Tkinter GUI for editing NFL Head Coach 09 career saves (players, stats, contracts,
draft picks, salary cap, trainers, coaches, GMs, playbooks) that reads and writes
**directly** to the game's binary save file (`USR-DATA` on PS3). No manual CSV
export/import through HC09Editor required.

## What you can do

- **Players** - browse every team's roster and find a player on any team. Team-wide
  buttons: *Set Team Bonus Min* (folds each year's bonus into that year's salary and
  zeroes the bonus, so the cap hit per year is unchanged but cutting or trading the
  player no longer carries a bonus penalty), *Max Team Staff*, and *Apply Motivator
  Boost to Team*. A cap panel edits the team's salary cap.
- **Player Editor** - edit ratings (current and max), name, age and contract years, or
  any raw column; edit a contract; change a player's personality (one of the 17 types);
  apply a Motivator Boost; view the portrait and assign any of the game's existing
  portraits to a player.
- **Draft Picks** - reassign draft picks to another team.
- **Trainer / Coach / GM** - edit staff skills and development, or max out the selected
  person's stats. The default vertical layout shows one column per person: click a
  name at the top to select them, click a stat to sort by it. The Coach tab also edits
  a coach's position and personality, and a team's **Team Philosophy** - the data behind
  the game's Team Philosophy screen, by name rather than number, in five tabs: the game plan
  (schemes, no-huddle, playbook control, blitzing, coverage, who to bench or start), the
  position philosophies, the GM and staff settings (trading, drafting, scouting, contracts,
  hire control), roster minimums, and the health and fatigue substitution settings. The names
  are the game's own, read from its data. Each of the Trainer, Coach and GM tabs also has
  **Special skills...**: the staff member's special skills (Improved Tackling, Draft Intuition,
  Off Season Rehab, ...) as tick boxes, with the game's names and descriptions and only the skills
  the game offers that role (a head coach 44, a coordinator 28 or 23, a trainer 4, ...), and
  **Max Special Skills**, which gives the selected person all of them. The Coach tab also has
  **Max All Coaches**: one click maxes every coach shown (My Team: your whole staff) - skills,
  development, skill points and all their special skills.
- **Playbooks** - browse every playbook with real play, set and formation names; find
  which playbooks contain a play; change a team's offensive or defensive playbook; and
  **add plays** to your team's playbook by copying a play, a whole set or a whole
  formation from another one (200-play limit per playbook, special teams not counted;
  plays made in-game are never copied; a copy that would make a playbook bigger than any the game
  ships, or a set hold more plays than any shipped set, warns and asks first; each copied play also gets
  the play groups it has in the playbook it comes from, which is what Ask Coach picks from: **not yet tried in the game**). The plays list marks the playbook's **preset audibles**
  (#1-#5, in colour, from the game's own lists; a custom playbook shows those of the playbook it is based on).
  A team's playbook is its head coach's (the one chosen
  at New Career Playbook Select); the coordinators' are listed beside it. Offense and Defense
  are shown one at a time. Playbooks 1-10 (your custom playbooks) and the plays you made in the
  game are named from your profile save, found next to your career and only read.
  **Your profile's own playbooks:** Load Save File also takes the profile save itself (the `...-PROFILE-...` folder beside your careers; a profile has 43 tables and no players). Only the
  Playbooks tab works then, on your custom playbooks 1-10 as the profile holds them: **Add plays...** and **Remove selected plays** work as for a career, and Save to File writes the profile
  (a backup is kept every time). Every NEW career that picks one of these playbooks at Playbook Select starts with it as it is there; a career you already have keeps its own copy. Plays you made
  in the game are already in the profile, so they can be added to any of the ten. The profile is shared by all your careers: close the game first and keep a copy.
  With the profile open: **Rename playbooks...** renames your custom playbooks in the profile (the game files are not touched); **Play creator...** opens with only **Make custom play** / **Save changes**
  available, which write the new or changed play into the profile alone (no career is needed or changed; the tools that write game files are off); and **Put this playbook into a career...** (bottom
  of the tab) makes a career you already have hold the profile's version of the selected custom playbook: its row, its plays and the definitions of its custom plays, the career's other playbooks left
  as they are, with a backup of the career. **Not tried in the game yet.**
  **Remove selected plays** (bottom of the tab) takes plays out of a playbook, default books included: select the playbook, select the plays in the plays list (Ctrl+click or Shift+click for several) and press it. A set left with no plays goes with them, and a formation left with no sets, so the playbook keeps the structure every stock playbook has; special teams plays (kickoffs, punts, returns) stay, the game needs them. It also **refuses a removal that would leave one of the game's play groups with no play** (every shipped playbook has a play in each of the 26 defensive and 32 offensive groups; a tester who removed all the dime plays of a playbook got Ask Coach with the players standing in the huddle and nothing run, in the game and in Xenia): the message names the groups and the plays to keep one of. Like Add plays it changes **this save** (Save to File writes it; the editor checks the file afterwards and puts the backup back if it does not pass); a new career copies its playbooks from your profile, which this does not change. Checked on a copy of a real career (the save reads back with fewer rows and passes the bridge's structure check); **not yet tried in the game**.
  **Give copied plays their groups** (beside it) is for plays copied with an older editor: Ask Coach only suggests plays that are in the playbook's play groups, and copies used to add none. It gives every play of the selected playbook that has no groups (and that the game does not ship in that playbook: some of the game's own plays have none on purpose) the groups it has in a shipped playbook of the same side, after asking. A save has room for 300 play-group rows in all; copies and this button leave 30 for the game and say how many plays got theirs when there is not room for all. Checked on copies of real careers; **not yet tried in the game**.
  **Set personnel...** lists the game's own sets with their personnel (11, 10, 00, 4-3-4, ...) and
  changes a set's slot positions, e.g. a fifth receiver into a tight end, one set or many with a
  bulk rule, with player names from your team's depth chart if a save is loaded. Unlike everything
  else here it **changes the game's own files** (`qkl_boot.ast` and `qkl_fe2ig.ast`, a few bytes per
  slot, in every copy that holds the set): the original of each entry is backed up first in
  `Documents\hc09-game-file-backup`, *Reset* and *Restore all* put it back, and the game must be
  closed. It applies to every save and game mode. See [docs/hc09_play_data.md](docs/hc09_play_data.md).
  **Rename playbooks...** gives the game's own 89 default playbooks (46 offense, 43 defense: "Martz Air Attack", "West Coast", "3-4 Pressure", ...) new names of up to 21 characters. Pick a playbook, type the name,
  press *Set name*, do as many as you like, then *Write the names to the game files*. Like Set personnel it **changes the game's own file** (`qkl_boot.ast`, table `PLAB`, in place: the file keeps its size), the
  first time the entry is backed up in `Documents\hc09-game-file-backup`, *Put the names back* (and *Put the game files back* in the play windows) restores it, and the game must be closed. Ten playbooks are
  listed twice (the coach's playbook and "<coach>'s Plays"); each row is renamed on its own. Two playbooks of one side cannot have the same name. The Playbooks tab shows the new names after *Load / Refresh*.
  Written and checked on a copy of the game's file (the names read back, the file goes back byte for byte); **not yet tried in the game**: whether the game's playbook screens show the names from this table is the open question.
  **Play creator...** (a prototype; click a player on the field and pick what he does from a list in a coach's words: routes by name and depth, blocks, zones; drag him to move him) shows every play of the game (offense, defense, special teams; click a column heading to sort the list by play, formation or set, and a box under the picture names the playbooks that have the play, with the name each gives it)
  with where each player lines up and what he does, drawn from the game's own route art on the game's
  own field picture (read from your copy of the game, never shipped with the editor), with the pass
  reads numbered 1 to 5: blocks, routes with arrowheads, defensive zones, and the **option plays**
  (Triple Option, Speed Option, ...) the in-game Create-A-Play does not offer. Every offensive play is
  shown with its **kind** (dropback pass, play action, handoff, toss, option ...), and **Change play
  type...** turns a play into another kind and changes every player that does not fit it (the
  quarterback, the linemen, the backs, receivers' routes kept where the kind has routes), so that the
  play works as that kind. Any slot can be given any of the game's assignments, and
  **Rename in playbooks...** (a button of the Play creator, for any play of the game) changes the name a play has in the game's playbooks, which is what the in-game play-call screen shows: only in the playbooks you select, or everywhere (the play's own name and every playbook that has it). It writes the game's own file (`qkl_boot.ast`) in place, like Make a game play (backed up the first time; *Put the game files back* restores it). The playbooks' names are kept in a compressed table that cannot grow, so a name that needs more room than the old ones leave is refused (nothing is written; a shorter name always fits), and a rename is refused after *Add a play* until the game files are put back. **Not yet tried in the game.** See [docs/hc09_play_creator.md](docs/hc09_play_creator.md).
  **Rename my plays...** gives the plays you made (in the game or here) any name, numbers included. **Make custom play...** (offense only for now; it is switched off, with a note, for defense and special
  teams) writes the result as a custom play into *copies* of your profile and career saves. It has
  been tried in RPCS3 (nine test plays ran, a moved receiver stood where the editor put him; see docs/hc09_game_test_results.md), but it still writes your saves, so keep backups. **Make a game play...** puts the play shown into the game's own play database (`qkl_boot.ast`, `qkl_fe2ig.ast`), in place of the play itself or of another play of the same set, with a new name, so that the game treats it as a normal play (a custom play is a "created play": no flip, hot routes or adjustments, little use by the CPU); changed entries are backed up and **Put the game files back** restores them; a formation is shared by all its plays. Not tried in the game yet. **Add a play...** adds the play shown as a NEW play of the game (a normal play: it can be flipped and hot-routed): it takes a free id, goes into the playbooks you pick (or, with one box, into every offense playbook and your saves at once, as a formation of its own), and its links go into your profile (a new career copies its playbook links from the profile); the four changed entries are written again at the end of `qkl_boot.ast` and **Put the game files back** cuts the file back to its original bytes. Proven in RPCS3 with several plays. If you moved players in the Play creator, the play gets a formation of its own (a copy of the stock one with them somewhere else, so the other plays of the stock formation do not change; plays with the same lineup share one, and the game has room for 11); such plays lined up where they were put, snapped, flipped and hot-routed in RPCS3. The computer does not call an added play (the game's play list holds only the stock plays) and an added play cannot be edited in the game. **Convert my plays...** (in the Play creator, once *Plays I made* is chosen) turns your custom plays into such game plays in the playbooks you pick; tried in RPCS3 with 11 of them, which lined up, ran and flipped. **Plays I made** (second entry of the Playbook list) opens the custom plays of your profile so that you can change them (**Save changes...**: into the play itself, or as a new play next to it). **Pass reads...** sets the order the quarterback looks to his receivers, and **Move players...** puts the offensive players somewhere else on the field (both are written into the new play's own rows in your profile). See [docs/hc09_play_creator.md](docs/hc09_play_creator.md).
  **Add to my game** (the button of the save window) does it in one go: it makes the play, puts it into
  your profile and career after saving them, and picks the custom playbook your team plays (else the first);
  **Put my saves back** undoes it. What the game tests of this found is in [docs/hc09_game_test_results.md](docs/hc09_game_test_results.md).
- **Game reference...** (toolbar) - four read-only panels from the game's own tables, read from your game
  files once: what the injury table gives for a position, an Injury rating, a hurt body part and a hard hit
  (a level from 0 to 4, not a percentage); the draft pick value chart with a small calculator that adds up
  the picks you type; the chances a player accepts, walks away or sets an ultimatum from head coach
  approval, his overall, the counter offers so far and the gap to his package; and which ratings an
  injured leg, arm, head or torso lowers for each position. Nothing is changed in a save, and none of the
  tables has been checked against a match yet; see
  [docs/hc09_gamedata_findings.md](docs/hc09_gamedata_findings.md).
- **Toolbar** - *Trade Players (Safe Swap)*, *Sign Free Agent...*, *Player Type Fit...*
  (rebuilds each player's overall under one of the game's team position presets,
  such as Cover 2 or Man Coverage CB, with the game's own formulas, and ranks them; select a
  player to see his seven grades, Production included (worked out from his career and last-season
  statistics in the open save). It is an estimate: against 436 overalls read from the game's Evaluate
  Roster screen (all 21 positions, all 81 presets) it is exactly right for 80%, within 1 point for 96%
  and never more than 4 off; quarterbacks, fullbacks and halfbacks are the least exact, and
  first-year players before week 1 are shown with the game's stored scouting grade in their own *Stored
  grade* column (that grade is what the game shows for them, not one worked out from their ratings).
  The **?** next
  to the preset list breaks down what the selected preset weights, beside Balanced, and
  *Edit weights...* lets you change any of those weights for the editor's own estimate (for
  example copying Play Recognition, Awareness and Learning from Balanced into the One Gap DT
  and Speed Rusher DE types, which the game barely weighs those ratings in), and save the result
  as a preset of your own under a name you choose. The game, your saves and your game files are
  not changed. *Include players of positions that can switch* lists only positions that can really
  play the preset's position (CB / FS / SS, OLB / MLB / DE / DT, OT / OG / C, TE / FB / HB, QB / WR)),
  the recent-saves list,
  and *Options* (modern UI, dark mode).

**What has been checked in the game:** switching a team's playbook, adding a single play
or a whole formation to a playbook, and Team Philosophy (the playcall settings and the QB,
CB, FS, SS, DT, kicker and punter philosophies were written with the editor and read off the
game's screen, and changed in game and read back). **Not yet:** whether the AI calls added
plays in a game, flipping and special teams after adds, the other position philosophies, and
the GM and staff, roster minimum, health and fatigue settings: their names and values are the
game's own (read from its data, see
[docs/hc09_field_reference.md](docs/hc09_field_reference.md)), but which field is which was
matched from that data and has not been confirmed on the game's screen. Try changes on a copy
of your save.

## How it works

NFL Head Coach 09 (and various Madden/NCAA titles of the same era) store career
data in a `TDB`-format binary database. This project has two pieces:

- **`guiHC09.py`** — the Tkinter GUI where you actually browse/edit players, trades,
  contracts, staff, playbooks, and the salary cap (with `hc09_plays.py` beside it, which
  reads the game's plays for the play creator, and `hc09_reference.py` for the Game reference window).
- **`hc09-bridge/`** — a small headless Node.js CLI that reads/writes that binary
  format via [`madden-file-tools`](https://www.npmjs.com/package/madden-file-tools)
  (the same library used by [bep713/hc09-editor](https://github.com/bep713/hc09-editor)).
  The GUI shells out to it to export tables into memory on Load, and to write
  edited tables back into the save on Save.

Every Save first copies the existing save file to `<file>.bak` before writing, so
you always have the previous version to fall back to. For a save of the Xbox 360 game
(Xenia, HC09 for PC) the copy goes into a folder called `hc09-editor-backups` next to the
save instead: Xenia treats every other file beside the saves as a damaged save. A
`<file>.bak` that an older version left there is moved into that folder the next time the
editor writes that save.

## Requirements

- Python 3.9+ (stdlib only — Tkinter, csv, subprocess, etc. No pip installs needed.)
- [Node.js](https://nodejs.org/) 18+, available on your `PATH` (used only to run the
  bridge script; the GUI itself doesn't need it to start).
- *Optional, for names and portraits:* your own copy of the game's files (the
  `PS3_GAME/USRDIR` folder of the PS3 game; for the Xbox 360 game the same files lie next to
  `default.xex`; for the recompiled PC game the disc image, see below). Player Type Fit and the Playbooks tab read the presets' weights and
  play, formation and playbook names from `qkl_boot.ast`; the editor asks you to locate
  it the first time and keeps a local cache. The portrait viewer reads `qkl_fe2ig.ast`
  (use **Locate Game Files...** in the Player Editor tab). The Playbooks tab also reads your
  profile save (the `...-PROFILE-...` folder beside your career) to name custom playbooks and
  plays; use **Profile save...** if it isn't found. It is only read, unless you load the profile itself and save it (see above). No game
  data is included in this repository.

## Setup

**Windows, the easy way:** double-click **`Start HC09 Editor.bat`**. It checks that Python 3.9+ (with Tk) and
Node.js 18+ are installed (and tells you where to get them if not), checks that the bridge starts, and opens the
editor without a console window. `"Start HC09 Editor.bat" --check` only reports what it found.
On Linux / macOS use `./start-hc09-editor.sh` (same checks, `--check` too).

**Nothing has to be installed besides Python and Node.js:** the libraries the bridge uses are shipped in
`hc09-bridge/vendor` (see `hc09-bridge/vendor/README.md`), so there is no `npm install`, no internet needed and no
Visual Studio or build tools (an older version needed them through the `lz4` package, which compiles code; it is now
a small plain-JavaScript stand-in). If you saw a Visual Studio or `npm` error, update the editor (download it
again) and start it again; an old `hc09-bridge/node_modules` folder is simply not used any more.

By hand:

```bash
python guiHC09.py
```

## Usage

1. Click **Saves...** to see the career saves the editor found (in RPCS3's `savedata` folders: the ones your
   recent saves live in, any folder you add with *Look in another folder...*, the usual places, or *Search this
   computer*), newest first, and open one with a double-click. Or click **Load Save File** and pick your career's
   `USR-DATA` file (in RPCS3, that's under `dev_hdd0/home/00000001/savedata/<CAREER-NAME>/USR-DATA`; the dialog starts
   there). **Options... > Reopen my last save when the editor starts** loads the most recent one on its own. The
   game's files (`qkl_boot.ast`, `qkl_fe2ig.ast`) are found the same way, through RPCS3's own `config/games.yml`, so
   the editor only asks you to locate them if that fails.
   **Xenia (Xbox 360) saves** open the same way: click **Load Save File** and pick the save's `.mc02` file. The game
   keeps those inside its own `MC02` wrapper (a header and a metadata block before the database); the editor reads and writes the database in place and
   leaves the wrapper alone, as the community's MC02 <-> DB converter does. **Saves...** also looks for Xenia's `content` folder (in the folders of your
   recent saves, any folder you add with *Look in another folder...*, the usual places, or *Search this computer*), lists the careers it finds there marked
   *(Xenia)*, and finds the profile that goes with a career by what is in it (a career has 208 tables, a profile 43), so Add to my game can fill both in. This was written
   from how Xenia is known to lay out its files (`content/<profile id>/45410841/<type>/<package>/<file>`, each save one extensionless MC02 file in a folder of the same name,
   such as `CAREER-ME/CAREER-ME`) and checked only against copies of our own saves: Xenia Canary and Xenia Edge are the ones meant (a portable copy, with `content` next to the
   program, can be anywhere: the editor also asks Windows where a running Xenia is). If yours are elsewhere, pick the files by hand (Details... in the save windows). Back up the files first. Xbox 360 files taken straight out of a console package (STFS) have to be
   extracted first (for example with Modio), and PS3 files decrypted, as the community guides say.
   **HC09 for PC** (the Xbox 360 game recompiled to run natively, such as ibukun5588/nfl-head-coach-09-pc and tools81/nfl-head-coach-09-static-recomp) keeps the same MC02 saves in a
   flat folder, `Documents\NFL Head Coach 09\Saves\1.0` and `\1.2` (one folder per save, named `CAREER-<name>`, holding a file of the same name), or under `build\userdata\content`
   in the other port's install folder. **Saves...** looks there too, marks the careers *(HC09 PC 1.2)*, leaves the `Backups` folder out and pairs a career with the profile
   of the same game version; **Look in another folder...** takes the `Saves` folder (or the folder that holds it). This was written from the two projects' README pages and
   not checked against a real install, and whether the PC versions accept an edited save is untested: close the game first and back up the folder.
   **The recompiled game (tools81, `HC09.exe` and `HC27.exe`)**: its saves are `<install folder>\build\userdata\content\00000001\CAREER-<name>\CAREER-<name>` (HC27's, the game with today's
   rosters, in `build\userdata-hc27`); the editor finds the install in `C:\Games\HC09Recomp` or `HC09Recomp` in your user folder, from a folder you add, or when you press **Search this computer** in the Saves window (it looks in your user folder and the top of every drive, in the background, for up to about 20 seconds), marks the careers *(HC09 PC)* or *(HC27)*, pairs a career with the profile of its own game, and counts
   `HC09.exe` and `HC27.exe` as running games. That game plays from your **disc image** (`IsoPath` in the install's `hc09.ini`), so there is no loose `qkl_boot.ast`: the editor reads it out of the image itself
   (`hc09_iso.py`, once, into its own folder, with a progress window; or pick the `.iso` in the file dialog that asks for `qkl_boot.ast`; the copy follows the image of the install the open save belongs to, is read again when the image changes, and copies of images that are gone are removed), which is enough for the play, formation and playbook names, the Playbooks tab and Player Type Fit.
   **Recomp game-data editing**: the editor extracts `qkl_boot.ast` from the ISO into its own cache. Supported game-data edits (including play/set edits) are made to that working copy; when ready, click **Build Recomp ISO...** in the toolbar. The editor creates a separate ISO by appending the modified archive and redirecting its XDVDFS directory entry; the original image is never overwritten. If the open save belongs to a detected Recomp install, the editor backs up `hc09.ini` to `hc09.ini.bak` and updates `IsoPath` to the new image; otherwise set `IsoPath` yourself. Close HC09/HC27 before building or using the image. This writer has structural checks but still needs validation with a real Recomp install and disc image. Career saves remain separate in `userdata` / `userdata-hc27`. Recomp portrait art (`qkl_interface.ast`, `qkl_fe2ig.ast`) is not yet extracted from the ISO, so portrait viewing and custom play art remain limited.
   **Check My Save** (`Check My Save.bat`, or `python check_save.py <save>`) says what a save holds without opening the editor: drag a save (or its folder) onto the `.bat`, or double-click it to see every save it can find (HC09 / HC27 PC installs anywhere on the drives, RPCS3 and Xenia in their usual places and in `C:\Emulators`, `C:\Games`, Documents, Desktop and Downloads), and pick one by number. It lists the tables the Draft Picks and Playbooks tabs read (DRPK, PGPL, PGSL, PGSS, PGFM), each as ok with its row count, EMPTY (the table is there with no rows) or MISSING (the save has no such table), next to the counts of a healthy Xbox career, and writes the same report (with every table of the save) to `check_save_report.txt` next to the script so it can be sent on. It only reads the save. The editor says the same on the tabs themselves: with a save that has no DRPK table the Draft Picks tab says so instead of showing an empty list, and the Playbooks status line names the playbook tables the save lacks.
    **Problem reports.** If the editor breaks (an error in a button or window, in a background job, a crash of Python itself, or a start that fails), it saves a text file in the `crash-reports` folder next to the editor and a box says where it is (with *Copy path* and *Show folder*); send that file and it shows where it broke. For a problem that does not crash it (an empty tab, something that looks wrong), **Options... > Save a problem report...** writes the same file with a sentence from you. The report holds the error and where it happened, the versions of the editor (commit or file hashes), Python, Tk, Node and Windows, the kind of save that is open (its kind, number of tables and players, never its rows), the last things done (tabs, windows, error boxes, bridge commands), every bridge command that failed with its reason, and a **write log** of everything the editor wrote to the game files and saves (kept between runs in `crash-reports\write_log.txt`, because a crash of the *game* is usually about those writes), including saves the Save shelf moved. Your user name and home folder are blanked out, but an error message, a window title or your own note can still quote a name (a player, a file), so read the file first; nothing is ever sent anywhere: open it, read it, send it yourself. The editor keeps the newest 30 reports. It cannot see a crash of the game, RPCS3 or Xenia themselves, only what the editor did before it (the write log).
  **Save shelf...** (a button in the Saves window) gets round the game's list of 10 saves: put a career away, bring it back later, or back it up as often as you like. A save is
   one folder (in RPCS3, `savedata/BLUS30128-CAREER-<NAME>`); **Put on shelf** moves it out of the game into a shelf folder of your own (by default `Documents\hc09-save-shelf`; change it
   to any drive), **Shelve a copy** backs it up and leaves the game's save alone, **Bring back** puts it where it came from, **Bring back a copy** restores a backup (the shelf keeps it) and
   **Restore, replacing the game's** puts the save that is in the game on the shelf first, so nothing is lost. The shelf can have folders inside folders (for a dynasty, a season, "before the
   playoffs") and a note on each save; a save on the shelf is not in the game, so it uses none of its 10 slots. The save's folder keeps its own name (the save remembers it), moves between
   drives are copied and checked file by file before the original goes, and nothing moves while the game or an emulator is running or the save is open in the editor. RPCS3 and HC09 for PC
   saves can be shelved; Xenia keeps a header file for each save in another folder, so those are not moved yet. Tested on copies only, not on a real emulator run.
   The first time you load a save it asks which team is yours and remembers the answer;
   switch teams any time from the list on the left.
2. Edit players, stats, contracts, trades, picks, staff, playbooks, or the salary cap.
3. Click **Save to File** — changes are written straight back into `USR-DATA`,
   after backing up the previous version to `USR-DATA.bak`.

Try changes on a copy of your save first. **Reload from File** discards unsaved edits.

## Updates

A few seconds after it starts, the editor asks GitHub (read-only, one request, at most once an hour,
silent if you are offline) whether your copy is behind the `main` branch, and if so shows a banner
above the tabs: **What's new...** lists what changed, **Skip this version** hides it until there is
something newer, **Dismiss** hides it for now. If your copy is a git clone on `main` with no changes
of your own, the *What's new* window also offers **Update now** (a `git pull --ff-only`, then a
restart); otherwise it tells you how to update (`git pull`, or download the zip again; run
nothing to install: the bridge's libraries ship in the repository). A zip download is recognised by comparing
its files with the ones on GitHub, a clone by the commit it is on, so nobody has to bump a version
number. **Options... > Check for a newer version when the editor starts** turns the check off, and
**Check for updates now** asks immediately. The check is in `hc09_update.py`.

## Format notes / known limitations

- The TDB format pre-allocates a fixed number of record "slots" per table
  (`maxRecords`), and each table currently uses some subset of them
  (`currentRecords`). Rows can be **edited** freely. Rows can't be removed, and new
  rows are only added in one place: **Add plays** in the Playbooks tab fills the
  playbook tables' unused pre-allocated slots (and refuses if there aren't enough).
  After a save that added rows the tool re-checks the file's structure and restores
  the backup automatically if the check fails. Adding rows to any other table, such as
  players, isn't supported — see
  [bep713/hc09-editor#5](https://github.com/bep713/hc09-editor/issues/5) for
  background on why this is hard to do safely.
- The salary cap field (`SCAD`) is a **signed** 32-bit int in-game, even though
  it looks like it should hold up to `4,294,967,295`. Setting it above
  `2,147,483,647` (0x7FFFFFFF) wraps it negative. The GUI clamps to that value.
- Field codes (`PFNA`, `PPOS`, `TGID`, stat codes, etc.) aren't documented
  anywhere official — the mappings in this repo (`STAT_META`,
  `PLAYER_MAX_HARDCODED`, `TEAM_NAMES`, etc.) were reverse-engineered by hand.
  [docs/hc09_field_reference.md](docs/hc09_field_reference.md) collects the names and
  value lists from a community config; its labels are community-written and some are
  wrong, so treat them as leads to test.

## Credits

- [bep713/hc09-editor](https://github.com/bep713/hc09-editor) and
  [bep713/madden-file-tools](https://github.com/bep713/madden-file-tools) for
  reverse-engineering and open-sourcing the TDB file format parser this project
  depends on.
- JHamilton9's community *HC09 Detailed Config.xml* (for the EA Generic DB Editor) for
  field names and value lists, summarised in
  [docs/hc09_field_reference.md](docs/hc09_field_reference.md).

## License

MIT — see [LICENSE](LICENSE).
