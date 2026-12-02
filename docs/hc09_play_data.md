# The game's play data (sets, formations, personnel)

What the play databases in the game's archives hold, how the editor's **Set personnel** tool changes a set's personnel, and what was checked in the game. Companion documents: `hc09_gamedata_findings.md` (the other shipped tables) and `hc09_position_presets.md`.

## Where the sets are

Several DB entries, stored as plain bytes (no compression) in `qkl_boot.ast` and `qkl_fe2ig.ast` (PS3 USA release), hold the same sets. Opening an entry with the DB library and saving it unchanged gives back the same bytes, so a same-size edit can be written over the same byte range.

| Archive, entry | What it is |
|---|---|
| `qkl_boot.ast` 40 (1,174,304 bytes) | the **master**: 240 sets (185 offensive, 41 defensive, 14 special teams), `SETP` 2,640 rows, 3,099 playbook plays (`PBPL`), 666 playbook formations (`PBFM`), `PBAI` 27,035 (which playbook uses which set), assignments `PLYS` 34,089, `SPKF` / `SPKG` |
| `qkl_boot.ast` 42 (205,764) | a compact copy of `SETP` (`SETL`, `x___`, `y___`, `poso`, `DPos`, `EPos`) and `PBPL`, which looks like the data the game uses while playing |
| `qkl_fe2ig.ast` 1674, 1675, 1676, 1677, 1678, 1679 | smaller copies (7 to 177 and 147 sets), with the same set ids and names; 1676 (177 sets, 1,947 slot rows) is the entry the community calls `File01676` (Create-A-Play's data); they hold `FORM` (formation names) |
| `qkl_boot.ast` 34 and `qkl_fe2ig.ast` 1815 (4,113,596 bytes, identical) | the blank 208-table career template: the tables exist but have no rows |
| `qkl_boot.ast` 46 and `qkl_fe2ig.ast` 1816 | the shipped 716-table database (presets, enums, names), see `hc09_gamedata_findings.md` |

The fe2ig copies differ from the master in 14 slot rows (the halfback / fullback order of sets 431 to 437), so they are the newer data and the tool never writes one copy's values into another unchecked.

## One slot of a set

A set has 11 rows in `SETP`, one per slot:

| Column | Meaning |
|---|---|
| `SETL` | the set |
| `poso` | slot 0 to 10 |
| `EPos` | the slot's position, the player table's `PPOS` codes: 0 QB, 1 HB, 2 FB, 3 WR, 4 TE, 5 to 9 the line (LT LG C RG RT), defense 10 LE, 11 RE, 12 DT, 13 LOLB, 14 MLB, 15 ROLB, 16 CB, 17 FS, 18 SS |
| `DPos` | the depth: 1 is first string, so WR3 is `EPos` 3 with `DPos` 3, and the player is the depth chart's entry at index `DPos` - 1 for that position |
| `SGT_` | the kind of spot (1 QB, 15 to 19 the skill spots, 4 the line); the play assignments belong to it |
| `fmtx`, `fmty` (master `SETP`) | the slot's place in the **formation picture** (the quarterback and center at x 182, the line at y 22) |
| `artx`, `arty` (master `SETP`) | the slot's place in the **play diagram image** only (game test: moving a player here moves him in the picture, not on the field): x about half of `fmtx` (`artx` = 0.46 x `fmtx` + 5.5, correlation 0.99; the center at x 90, the line at y 68), y not a fixed scale of `fmty` (correlation 0.69). The route art's offsets are measured from here |
| `x___`, `y___` (`SETG`, and `SETP` in entry 42) | where the slot lines up **on the field**: floats in yards from the center and the ball (stored as the raw 32 bits), for each alignment group, so the pre-snap motion alignments have their own. Both `SETG`'s `x___` / `y___` and `fx__` / `fy__` are there; the entry 42 copy holds the normal group |
| `opnm`, `odep` (master only) | repeat `EPos` and `DPos` in all 2,640 rows |

Worked example, set 333 ("4WR Trio", Singleback): the quarterback is at `fmt` (182, 46), `art` (90, 77) and on the field 0.0 yd across and 1.4 yd behind the center (under center); the halfback directly behind him at `fmt` (182, 99), `art` (90, 95), 7.0 yd back; the tackles and guards at 3.33 and 1.67 yd either side of the center (`fmtx` 123, 152, 182, 211, 240); a wide receiver at 17.5 yd is `fmtx` 331 / `artx` 162, so the two pictures are squeezed for the wide spots and the yard values are the true spacing. **Game test (reported by a user):** moving a tight end under the edge receiver in the diagram (`artx` / `arty`, and `fmtx`) moved him in the Create-A-Play picture, but on the field he still lined up on the line as always. So **`artx` / `arty` only place the player in the diagram image, and neither them nor `fmtx` changes the alignment in play**. What is left is the yard values (`SETG` `x___` / `y___` / `fx__` / `fy__`, and entry 42's copy), which have not been changed in a game test yet; they are the likely place for the on-field alignment.

The plays' routes and assignments (`PLYS`) belong to the slot, not to the position. Changing slot 6 from WR3 to TE1 keeps its route and puts a different player in it.

Offensive sets by personnel (running backs and tight ends, then receivers): 11 (3 WR) 39 sets, 21 (2 WR) 38, 10 (4 WR) 23, 22 (1 WR) 18, 12 (2 WR) 16, 20 (3 WR) 13, 00 (5 WR) 11, 01 (4 WR) 6, 31 6, 32 5, 23 4, 30 3, others 1 each. Defensive sets are labelled DL-LB-DB.

`SPKF` / `SPKG` are the Quick Sub packages ("Backup QB", "WR Swap", "HB Slot", "TE Slot", ...): per set, a name and a few slots with their own `EPos` / `DPos`. They override single slots when the user picks a package and are **not** changed by the tool.

## The names the playbooks give their plays

The play's name in the master (`PBPL.name`) is not always the one the game's play-call screen shows. The shipped database (`qkl_boot.ast` entry 46, table `PPPN`, 9,166 rows: playbook `BOKL`, play `PLYL`, name `PPPM`) lists, for 88 playbooks, the name each one shows for a play; about half of those entries differ from the master name (for example playbook 252 shows play 183, "Deep Attack", as "Liz Lft Deep Attack", and "QB Sneak" as "Q Sneak"). The play designer shows the playbook's own name when one playbook is chosen in its list (and says what the playbooks call a play when they differ), and Team Playbooks' copy window labels a play with the playbook's name followed by the master name. Plays a playbook does not rename, and plays made in-game, keep the master name; without the table (no game files found) the editor shows the master names everywhere.

## The play groups (`PBAI.AIGR`) and Remove selected plays

`PBAI` (master, 27,035 rows) says, per playbook and play, which **play groups** (`AIGR`) the play is in and with what weight (`prct`). Read-only census of all 79 shipped playbooks (checked 2026-12-02): every defensive book has at least one play in each of the 26 groups (0-25) and every offensive book in each of the 32 (0-22, 32-38, 40, 41). Several groups hold the same one to four plays in every book (defense groups 3, 4, 8, 9, 14-17: special-situation plays, `PLYT` 35 / 49-51), others are the bulk of a book (groups 0, 2, 18 are 4-3 / 3-4 base plays, 11, 12, 21, 24 nickel and dime plays, 23 and 25 prevent plays of 4-1-6 and 3-1-7 sets). A group is the kind of situation a play is called in: the game builds its runtime play list for a team from the save's `PGPL` plus these master rows, and Ask Coach picks from it.

A tester who used Remove selected plays to take **all the dime plays** out of a playbook got Ask Coach with the players standing in the huddle and nothing run, in the game and in Xenia (the same thing happened to him earlier after "messing too much" with a playbook). Taking every play of a set with six or more defensive backs out of a shipped defensive book empties groups 23 and 25 (the prevent plays) in all 36 of them and groups 21 and 24 (dime) in 27, so the story fits the data. **The cause is inferred, not shown**: no in-game test has emptied a group on purpose yet.

The editor therefore refuses a removal that would leave a group of the playbook with no play (`hc09_playgroups.py`, `PlaybookData.plan_remove`): the message names the groups and which of the plays being removed to keep one of. Groups the book already lacked are not counted against the removal; a custom playbook is judged by the groups of the shipped playbook it is based on (`PLAB.PBPR`) and by the save's own `PBAI` rows for plays made in the game or by the editor. 359 of the 7,978 plays in the shipped books are the only play of a group in their book, so those are protected one by one. When the game's `PBAI` cannot be read (the archive could not be located) the removal still goes ahead and the confirmation says it could not be checked.

## How big a playbook the game ships, and the copy warning

Measured 2026-12-02 on the 43 offensive and 36 defensive playbooks that have a name in the game's list (the `PGPL` rows of a career the game made): the **most plays in one playbook** is 177 offensive (College Attack; 158 without special teams) and 100 defensive (80 without), and the **most plays in one set** is 25 offensive (two sets of the Colts' "Tom Moore Pass Attack": "Big" and "Normal"; the next are 22 and 21) and 18 defensive. The editor's 200-play limit counts every play but special teams, so it lets a playbook grow well past these.

A tester's game crashed after the whole Colts playbook was copied into the Vikings' "Childress Balanced". Done in the editor (set by set, formation by formation or play by play, all the same end state) that adds 113 plays, 4 sets and no formation, and makes the Vikings book 204 plays (185 without special teams) with a "Big" set of 32 plays, past every shipped book on both counts; formations (10), sets (27) and links stay inside what shipped books have. The write itself is valid (the bridge takes it, the table fits its capacity, `verify-db` is clean), so a crash would be a limit inside the game. **That is not shown**: the cause was not tested in the game, and a hidden playbook in every career (book 405, not in the game's list) holds 1,159 plays and a 29-play set and loads fine, so 177 and 25 are what shipped *team* books stay inside, not proven limits.

The copy window (`PlaybookData.size_warnings`, constants `PLAYBOOK_STOCK_MAX`) therefore warns when a copy would take the playbook's total past the shipped maximum for its side, or a set past the shipped set maximum, shows the warning in orange in the summary and asks "Add them anyway?" when Add is pressed. It never refuses: the 200-play limit is the only refusal.

## Ask Coach and copied plays: play groups for copies

A tester found (2026-12-02) that Ask Coach never suggested a play that was copied into a playbook from another one: "The game cannot recognize plays from other playbooks in the recommended. At all." That fits the data: a playbook's plays are in its play groups only through `PBAI` rows keyed by that playbook (`BOKL`), and a copy used to add `PGPL` links only. Ask Coach shows three suggestions (pictures with the play names under them) and they come from those groups.

**Copies now give the copied plays their groups.** A save has its own `PBAI` table besides the master one (the game builds a team's runtime play groups from the master rows plus the save's; the practice fix for created plays, #79, is the same mechanism, and the game writes rows there itself for plays made in the game). It has room for **300 rows** in all (PS3 career, Xbox career and a profile measured, 2026-12-02); the bridge refuses a table past its room. For each copied play the copy (`PlaybookData._plan_group_rows`, helpers in `hc09_playgroups.py`: `source_rows`, `copy_rows`, `share_rows`) takes the rows the play has in the source playbook (the game's master rows first, then the save's; for a custom playbook those of its parent), one row per group with the heaviest weight (`prct`), and files them under the target playbook's key (a custom playbook's parent, as `PLAB.PBPR` says: the key the game and the practice fix use). A play the target already has rows for gets none. Copies keep **30 rows free** for the game and share the rest among the copied plays round-robin (every play's first group before anyone's second), so a big copy can leave some plays without groups; the copy window says how many got theirs. Removing a copied play takes its rows out (not while another playbook with the same key still holds it).

**Give copied plays their groups** (Playbooks tab, `PlaybookData.plan_book_groups`) repairs a playbook whose plays were copied before: each play of the playbook without rows gets the rows it has in the shipped playbook of the same side that has the most rows for it. The playbook's **own** plays are never given groups: the game's own link list (`PPPN`, game files entry 46, exactly the 9,133 shipped links) has **520 shipped plays with no `PBAI` rows on purpose** (HB Draw, QB Sneak and the like in some playbooks), and those stay as the game ships them.

The group check of Remove selected plays counts a play for a playbook only through that playbook's own (or its parent's) rows and the save rows of plays that are not copies, so copied plays still never keep a group filled on their own. A playbook whose own plays of some kind were all taken out (before that check existed) showed "???" plays in Ask Coach in the tester's save.

**In the game: not yet tried.** A rig test is built (`copy_groups`: the stage career at week 1, the 'Pistol' formation of Pistol Attack copied into the Falcons' Mularkey Power Run once without group rows and once with them, weights raised, Ask Coach read at up to three offensive play calls). Its first runs did not get to a result: the career clock reaches game day by itself, a Coach Reaction screen after a score needs the left stick, and the career play clock ran out while the suggestions were read. In the one look it got, without group rows, Ask Coach suggested only the playbook's own plays (50 H Counter, 40 Power O, 80 Stretch).

## Preset audibles (`PBAU`)

The master play database (`qkl_boot.ast` entry 40) has a table `PBAU` (613 rows: `BOKL`, `PBPL`, `FTYP`, `PBAU`) that was not read before. `FTYP` is the kind of formation the list is for, as `PBFM.FTYP`: 1 offense, 11 defense, and 2 / 3 and 12 / 13 the special teams lists (kickoff and punt plays, returns: five rows each in 24 offensive and 14-15 defensive playbooks). `PBAU` is the slot, 1 to 5. On the shipped data: 29 of the 43 offensive playbooks have an offensive list of 2 to 5 plays (the Colts' "Tom Moore Pass Attack" 4, which is what a peer who patches the game said), 24 of the 36 defensive playbooks a defensive list of 2 to 5, no slot is used twice in a list, no play is listed twice, and every listed play is in its playbook. 14 offensive playbooks (Martz Air Attack, College Attack, Wishbone ...) and 12 defensive ones (Dungy Cover 2, Tampa 2 ...) have none. `PBFM` also has `FAU1` to `FAU4` per formation (set ids, 511 = none), not read here.

The Playbooks tab marks the offensive and defensive lists: an **Audible** column with the slot (#1 to #5) and the row in the accent colour, and the status line under the tables counts them. A custom playbook has no list of its own, so the list of the shipped playbook it is based on (`PLAB.PBPR`) is shown for the plays it holds (the game is known to use the parent for per-playbook play names; that it does the same for audibles is assumed). Remove selected plays says in its question when a play being taken out is one of the playbook's preset audibles; it does not refuse, because what the game does with an audible whose play has left the playbook has not been tried. The table is cached like the play groups (`pbau.csv` + a marker of the archive revision); without the game's files nothing is marked.

## What was checked in the game

Set 32 ("5WR", Shotgun, three receivers on the right, no back) had its fifth receiver (slot 2) changed from WR5 to TE1 in the four copies that hold it (boot 40 and 42, fe2ig 1675 and 1676). In a quick game as the Cowboys the shotgun showed #82, Jason Witten, in the inner right slot where Miles Austin (#19, their WR5) would line up, with no running back, receivers #81 and #17 beside him on the right and #83 and Patrick Crayton on the left. So same-size edits to these entries reach RPCS3 (unlike the preset weights in the shipped database, which the game ignored, see `hc09_position_presets.md`). Which of the four copies the game reads was not separated, so the tool edits every copy that holds a set.

A report that is **not reproduced**: after bulk personnel changes (turning 20 sets into 11, 00 into 01 and / or 21 into 21) the game crashed while simulating "To Regular Season" on a fresh save and profile started from the PS3; it could not be made to happen again. A plausible cause would be a play whose assignments or roles expect the position that used to stand in a slot (the routes and roles live in `PLYS` and are not changed with the position), but that is a guess. If a crash appears after a bulk change, **Restore all to stock** puts the originals back; try bulk changes on a copy of the game files first and say which rule was applied.

## The tool

**Playbooks tab, Set personnel...** (needs `qkl_boot.ast`; `qkl_fe2ig.ast` is used when found; a save is only needed for player names).

- The list shows a side's sets with formation, personnel, how many playbooks use the set and whether it differs from stock. Filters: side, personnel, playbook, name, changed only.
- A set's panel lists its 11 slots (where each lines up, its position now and in stock) and a position box for the skill slots (HB, FB, WR, TE; on defense every defensive position). The quarterback and the line are not changed. A slot moved to another position goes last in that position's depth; if that leaves a gap in the position it came from, the others are renumbered (and a note says so).
- **Show player names for** (a team box, starting on the team being edited): who lines up in each slot from the loaded save's depth chart (`DCHT`, read from the save file), who a change would replace and who would come in, who is the stock occupant, and a note when one player is listed for two slots of the set (he can only play one). A position with nobody listed says so.
- **Apply to the game files** writes the change into every copy holding the set. Each copy is changed from its own current values (a check fails the write if it differs from what was scanned), and only the changed bytes are written (a few per slot). **Reset this set to stock** and **Restore all to stock...** write the originals back.
- **Bulk change...** applies one rule to the sets shown: in sets with at least N of a position and at most M of another, change the last slots of the first position (highest depth first) to the second. At least 4 WR, at most 0 TE, change 1 WR to TE turns every 10 set into 11 and every 00 set into 01.
- Before the first write to an entry its original is saved, with a checksum, in `Documents\hc09-game-file-backup` (`<archive>.entry<index>.orig` and `.json`); the backup is never overwritten. Stock for the list is read from those backups. The tool refuses to write while RPCS3 is running, checks every entry before it writes any, checks that an unchanged entry saves back byte for byte, and reads each write back. Tested on copies of both archives: change, reset and restore-all gave byte-identical files.

Not done here: names, alignment (`SETG`, `fmtx` / `fmty`) in the game's files, creating sets or plays in the game's files (that would need the archive's entries to grow), the quarterback and line slots, the Quick Sub packages. Routes and assignments are read, drawn and used for custom plays in copies of the saves by the **Play creator** (prototype), see `hc09_play_creator.md`.
