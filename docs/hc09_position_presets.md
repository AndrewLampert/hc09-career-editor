# Position presets (team position philosophies) and their weights

What the game's "player type" presets really are, what the game's files say about them, and what is still unknown. Checked on one real career and the game's `qkl_boot.ast`.

## What the presets are

The presets on the game's Team Philosophy screen (five each for CB, FS and SS, three for K and P, and so on) are the **team position philosophies**: the `xxPP` values 0 to 80 of the `TPHS` table (see `docs/hc09_field_reference.md`):

| Position | Values | Presets |
|---|---|---|
| QB | 0 to 4 | Mobile/Speed, Strong Arm/Tools, Pure Passer, Field General, Balanced |
| HB | 5 to 10 | Speed, Moves, Power, Receiving, Workhorse, Balanced |
| FB | 11 to 14 | Ball Carrier, Blocking, Receiving, Balanced |
| WR | 15 to 19 | Strong/Blocking, Tall/Redzone Threat, Speed, Quick/Route Runner, Balanced |
| TE | 20 to 24 | Soft Hands/Routes, Blocking, Playmaker, H-back, Balanced |
| OT / OG / C | 25 to 29 / 30 to 34 / 35 to 39 | Size/Strength/Engulfer (Mauler for OG and C), Run Block Specialist, Pass Block Specialist, Zone Blocking, Balanced |
| DE | 40 to 44 | Balanced, Prototype, Undersized Speed Rusher, Run Stopper, Versatile/3-4 |
| DT | 45 to 49 | Balanced, Prototype, One Gap Penetrator, Run Stopper, Versatile/3-4 |
| OLB / MLB | 50 to 54 / 55 to 59 | OLB: Balanced, Coverage/Cover 2, Run Stopper, PassRusher/3-4 Blitzer, Prototype; MLB: Balanced, Coverage/Speed, Power/Blitzer, 3-4/Tackler, Prototype |
| CB | 60 to 64 | Balanced, Man Coverage/Ballhawk, Strong/Press/Run Support, Prototype, Cover 2 |
| FS | 65 to 69 | Balanced, Man Coverage, Centerfielder, Prototype, Run Support/Blitzer |
| SS | 70 to 74 | Balanced, Coverage, Prototype, Run Support/Big Hitter, Smart/Productive |
| K / P | 75 to 77 / 78 to 80 | Big Foot/Distance, Pinpoint Accuracy, Balanced / Big Foot/Distance, Pinpoint Accuracy, Balanced |

All the names are the game's own: table `EGPP` in `qkl_boot.ast` names every preset (value 0 to 80), and the CB, FS, SS, DT, K, P and QB names also match what users saw on the Team Philosophy screen. The game writes them with the position ("Prototype CB"); the editor leaves the position off. The community config's tight end list was in a different order from the game's (the weight tables agree with the game), which an earlier version of this editor repeated.

## What is *not* a preset

The `PLYT` table (37 rows, `PTId`, four archetypes per position group with a description such as "A Pocket QB is deadly accurate...") is what the game uses to **generate players**. It has no five-per-safety lists and nothing like "Freak Kicker" exists in game as a preset. An earlier version of Player Type Fit used `PLYT`, which is why its list did not match the game's.

## Where the game keeps what each preset values

The game's own files (`qkl_boot.ast`, the same database `PLYT` and `PORC` come from) hold one row per preset, keyed by `GMPP` = the preset's value (0 to 80, some tables also 81):

- **`PEAW`** (athletic): `ACCW SPDW AGLW FIMW SPMW THPW JMPW STRW RBSW ELUW JMVW HPWW KPWW PBSw`
- **`PEIW`** (skills, 34 columns): `THAW STAW IMBW RNBW KACW TACW SPCW PBFW RBFW PRGW TGHW INJW PBKW TRKW RELW STMW PWMW LRNW IMPW MORW RORW PURW AWRW BKSW RNSW CATW CITW KRTW BCVW MCVW ZCVW CARw PRSw`
- **`PEOW`** (seven factor weights `OPDW OINW OLNW ODRW OATW OPTW OSZW`) and **`PESW`** (`HTSW WTSW`, how much height and weight count inside the size factor): these are the factors of the Evaluate Roster screen ("Each player is graded on several key factors. Those factors make up their overall."). The names read as production, individual skills, learning, durability, athleticism, potential and size. Used by the estimate below.
- `PEDW` (`CUHW CHLW CFTW`) is the same for every preset (5, 10, 1). Not used.
- `PORC` (21 rows, one per position, weights stored as IEEE floats with a `PRDH` / `PRDL` range) is the per-position side, presumably how the standard overall is built. Not used by the editor.

Each weight column names a player rating (`ACCW` acceleration, `MCVW` man coverage, `HPWW` hit power, ...); the editor's pairing is by name, and each was checked against which position groups use it (hit power is heavy for MLB, SS and OLB; route running for WR and TE; power move for DT and DE). `RNSW` is zero for every preset.

The weights read like the in-game names. For the five CB presets: Man Coverage/Ballhawk weighs man coverage 31 and zone coverage 0; Cover 2 the reverse; Strong/Press/Run Support weighs tackling, pursuit and press; Prototype has the most ratings at the maximum weight.

## What the editor does with it

**Player Type Fit** lists a position's presets (with the team's current preset beside each player, from `TPHS`) and shows an **Est. OVR** for each player: the overall the game's Evaluate Roster screen shows under that preset, rebuilt with the game's own formulas. Selecting a player shows his seven grades, as the game's Roster Breakdown does. The tab says what is exact and what is approximate, with the margin: against 436 overalls read from the game's Evaluate Roster screen (all 21 positions and all 81 presets) the estimate is exactly right for 80%, within 1 point for 96% and never more than 4 off; see *The Production grade* below for how that was measured and where it is weaker. (*Saved OVR* is the overall stored in the save, which can be stale or from another preset.)

The overall is `floor(Sum(PEOW weight * grade) / Sum(PEOW weight))` over the game's seven grades (table `EGRD`), each a 0 to 99 score. The grade formulas were settled from table **`RPGR`** in a save, which holds the game's own grades for the draft class: every grade revealed for all 350 prospects (the pseudo-team 1015), plus what each team has scouted. Against those stored grades:

| Grade | Formula | Against the game |
|---|---|---|
| Athletic | `floor(PEAW-weighted average of the athletic ratings)` | exact, 350 of 350 |
| Intangibles | `floor(PEIW-weighted average of all the skill ratings, Learning included)` | exact, 350 of 350 |
| Learning | the Learning rating | exact, 350 of 350 |
| Durability | `floor(body-part healths weighted by LPHC for the position and the player's hand / 10)`; the six parts are head, torso, both arms, both legs (health 0 to 1000: two thirds the part's maximum plus one third its current health, as the game's Evaluate Roster DUR column reads for a player who is hurt or was; for a player at full health the two are equal); `LPHC` weights add to 100, a quarterback's throwing arm counts 25 and the other 5 | 310 of 350 exact, 347 within 2 (prospects, all at full health); 200 Evaluate Roster readings of a Falcons career at four points of a season: 68% exact with the two thirds / one third blend, 51% with the maximum alone |
| Potential | `floor(Sum(PEOW * grade) / Sum(PEOW))` over Intangibles, Learning, Athletic, Durability and Size, with Intangibles, Learning and Athletic computed from the **maximum** ratings (the `...X` columns). Only for a player still developing (`PCPH` 0): for a player past his development (`PCPH` 1 or 2) the game shows his own overall as his potential, i.e. the average of his other grades, so Potential adds nothing to his overall | exact, 350 of 350 prospects (all developing), given the stored Size; on 222 Evaluate Roster readings of a Falcons career: `PCPH` 0 equals the game's POT for 113 of 125, `PCPH` 1 or 2 the game's overall for 67 of 97 (the rest within 3) |
| Size | `floor((HTSW * height grade + WTSW * weight grade) / (HTSW + WTSW))` with the preset's `PESW` weights. The grades are looked up in the game's tables `LPHG` (height) and `LPWG` (weight) by position group (`PLPS`: PPOS to PDRP) and bucket; the buckets come from `EPHB` (height in inches: 60-65, 66-67, 68-69, 70-71, 72-73, 74-75, 76-77, 78-79, 80 and up) and `EPWB` (weight in pounds, the stored `PWGT` plus 160: 160-183, 184-188, 189-193, 194-199, 200-209, 210-219, 220-225, 226-239, 240-246, 247-253, 254-260, 261-270, 271-275, 276-281, 282-290, 291-298, 299-304, 305-310, 311-319, 320 and up) | exact (350 of 350) |
| Production | the grade of the player's statistics (see *The Production grade* below); counted as 0 when the save's statistics cannot be read. The draft class's stored Production grades run 1 to 99 (median 20) and come from something that is not in the player rows | the formula is the game's, one step is fitted: see below |

The stored overall of a draft prospect uses a different set of weights, table `PEdW` (17 rows, one per position group, mapped from the position by table `PLPS`), not the preset's `PEOW`: `floor(Sum(PEdW * grade) / Sum(PEdW))` matches the stored overall for all 350 prospects. The `PEIW` weight columns for stiff arm and stamina are `STAW` (stiff arm, `PLSA`) and `STMW` (stamina, `PSTA`): an earlier version of this editor had them the other way round.

How it got here: a plain weighted average of the `PEAW` and `PEIW` ratings was tried first (what the first version of this tab showed). It matched the game under Balanced (within 2) but was up to 19 points off under other presets (Graham under Cover 2: 74 against the game's 55). A second version used the factor weights with stand-ins for the unknown grades (learning rating, injury rating for durability, skills under the Balanced preset for potential, size from percentiles), fitted to the readings: within 3 for 50 of 55, worst 4.7. The stored draft-class grades then showed what the grades really are (durability is the body parts, not the injury rating; potential is the same overall computed from the maximum ratings; intangibles includes learning).

## The Production grade

Worked out from the player's statistics, as the game does (`hc09_production.py`; the formula for each statistic is in `docs/production_stat_map.json`):

1. The preset's rows of the game table `PEPW`: a statistic id (`PDGS`), its weight (`PGSW`) and a maximum (`pgms`).
2. The player's value of each statistic: his career, or one season: the season being played once regular-season games have been played (`SEAI.SEST` 0 and `SEAI.SEWN` above 0), otherwise the last completed one (`SEAI.SEYR` minus 1: 255 while the first season is being played, 0 after it). Read off the game: in the offseason, the preseason and at the start of the first regular season it uses 255, right after the first regular-season game, while `SEWN` is still 0, it still uses 255 (49 players read), at the end of the season (16 weeks played) it uses season 0; the weeks in between and what it reads in the playoffs were not read (`SEWN` also counts offseason weeks, so it cannot decide alone). The statistics come from the save's tables (`PCOF PCDE PCOL PCKI PCNG` for the career, `PSOF PSDE PSOL PSKI PSNG` for a season; the season tables hold one row per player and season). A value is 0 when the player has no games in that scope.
3. The reference: the league's best value of that statistic (`PGST.PGBS`), lowered to `pgms` when that is not 0 and smaller.
4. The statistic's grade: 0 for a value of 0 or less, 100 at or above the reference, otherwise its percentage of the reference (whole number).
5. Production = `Sum(grade * weight) // Sum(weight)`; it then counts in the overall with its `OPDW` weight like the other six grades (the Potential grade does not include it).

**What is solid and what is fitted.** Steps 1 to 3, 5 and the two ends of step 4 come from the game's code. The percentage between the ends is fitted: the game reads a lookup curve that was not taken apart, and two other curves tried (the game's grade bands as steps, and as a line) fitted clearly worse. The code was read from version 1.00 and the readings come from 1.02. It has not yet been confirmed by changing a player's statistics in the game and watching his overall move (the overall the game shows refreshes only when the game next updates, so that needs a simulated game). 16 of the 436 readings below are off by 2 or more, and 13 of those belong to four players (C. Redman, J. Snelling, B. Finneran, J. Horn). Two of the four have no career games (the game reads below the estimate even without Production, so another factor is in play) and one has career games but none in the last season; the cause is not found.

**How close it is.** Readings taken from the Evaluate Roster screen of five saved careers (a Bears career before the first draft, all 81 presets; then draft day, the preseason, week 1 and the next off-season of a Falcons career). 436 overalls over all 21 positions, leaving out the 11 first-year players before week 1: the game shows a stored scouting grade for them (table `RPGR`, column `POVG`, the row of the player's own team), not an overall from their ratings, so the estimate can be 30 off. Player Type Fit shows that grade in its own *Stored grade* column next to the estimate (which is what he shows from week 1, or under another preset); it was the game's number for all 11 of these players, who were all on the user's team, and an other team's rookies are taken to work the same. The signed players' rows are gone in week 1.

| | exact | within 1 point | worst | average miss |
|---|---|---|---|---|
| Production counted as 0 (the editor before) | 246 of 436 (56%) | 341 (78%) | 10 | 1.19 points |
| With Production, the in-season season rule, the Durability blend and the career-phase Potential (all below) | 411 of 436 (94%) | 435 (100%) | 2 | 0.06 points |
| of those, the four later careers (178 readings, not used to choose the curve) | 165 (93%) | 177 (99%) | 2 | 0.08 points |

The 258 readings of the first career (246 exact, all 258 within 1) are the ones that chose the percentage rule for step 4; the rules added afterwards (season, Durability, career phase) were read from a Falcons career, so the first career's improvement (212 to 246 exact) is an independent check. By position, the least exact are kickers (70% exact), halfbacks (74%) and strong safeties (75%); quarterbacks are 86%, wide receivers 93% and every other position 94% to 100%. Production is still a little low for quarterbacks, halfbacks, offensive linemen, kickers and punters (up to 15 points of the Production grade for halfbacks, see the audit notes), which shows only where it matters. An average miss of 0.06 points on the 0 to 99 scale is the figure the window quotes next to the exact and within-1 shares.

## The weighting breakdown ("?"), editable weights, and the weak DT / DE types

The **?** button next to the preset list opens a breakdown of the preset selected now, beside the position's Balanced preset: the seven grades and their `PEOW` weights, then every rating as its share of the whole overall. A rating counts directly (through the Athletic or Intangibles grade) and again through Potential, which is the same weighted average over the maximum ratings, so the second table adds both up: `grade share = (w + OPTW * w / (OINW + OLNW + OATW + ODRW + OSZW)) / Sum(all seven)`, split among the ratings by their `PEAW` / `PEIW` weights. The Learning rating also counts as its own grade (`OLNW`). Production's weight stays in the divisor, but its grade comes from each player's own statistics, so the ratings' shares leave it out and add up to 1 less Production's share.

**Edit weights...** (bottom of Player Type Fit, and in the breakdown) changes any of the weights the editor read from the game for the preset shown: the seven grades (`PEOW`), the 14 ratings of the Athletic grade (`PEAW`), the 32 of the Intangibles grade (`PEIW`) and height / weight for Size (`PESW`). Each box shows the game's own value beside it. Changes affect the **editor's Est. OVR only**: they are kept in the editor's preferences (`.hc09_ui_prefs.json`, key `philosophy_overrides`, only the weights that differ from the game's) and laid over the game's tables when the model is built; edited presets are marked "(edited)" in the list. Nothing in the game, a save or the game's files changes. **Reset to the game's values** and Apply removes them.

**Saved presets.** *Save as new preset...* in the weights editor keeps the weights in the boxes (all 55) under a name you choose, as a preset of that position in its own right: it is listed after the game's presets as "name (saved)", Est. OVR and the breakdown work on it, and *Edit weights...* on it changes it in place (*Rename...* and *Delete preset* are there too). A saved preset remembers the game preset it started from (shown as "base" beside the boxes). Names must be unique per position and at most 40 characters. They are kept in the editor's preferences (key `philosophy_presets`, ids from 1000 up; the game's presets are 0 to 81) and exist in the editor only.

**Which ratings are Athletic and which are Intangibles** is the game's own split, not a choice of the editor: the game's weight table `PEAW` has 14 rating columns (acceleration, speed, agility, strength, jumping, throw power, kick power, hit power, elusiveness, juke move, spin move, finesse move, run block strength, pass block strength) and `PEIW` has the other 32 (Stamina, Awareness, Learning, Play Recognition, Power Move and every other skill, and Injury / Toughness). Against the 350 draft prospects' stored grades in `RPGR`, that split gives the Athletic and the Intangibles grade exactly for all 350; moving a rating to the other grade breaks it:

| Moved | Athletic grade exact | Intangibles grade exact |
|---|---|---|
| nothing (the game's split) | 350 of 350 | 350 of 350 |
| Stamina to Athletic | 268 | 262 |
| Finesse Move to Intangibles | 263 | 298 |
| Spin Move to Intangibles | 309 | 327 |
| Pass Block Strength to Intangibles | 293 | 285 |
| Hit Power to Intangibles | 243 | 250 |
| Awareness to Athletic | 6 | 56 |

How the rest of the game groups these ratings (the player card, practice) is a separate question this does not answer; the weights editor's tabs are named "Athletic grade" and "Intangibles grade" after the grades they feed.

**Which positions are listed across.** *Include players of positions that can switch to this one* lists, for a position's preset, only players of positions that can really play it: CB / FS / SS, OLB / MLB / DE / DT, OT / OG / C, TE / FB / HB and QB / WR. The game lets you put anyone anywhere on the depth chart, but a player off his position takes no part in practice drills (a TE at WR1 does not learn the plays of a 5-WR set) and complains about not starting. A kicker and a punter can swap too, but with hard-coded penalties (a 90 K is about a 70 P) that the editor does not know, so a K or P preset lists only kickers or punters.

**One Gap Penetrator (DT, 47) and Undersized Speed Rusher (DE, 42)** (the community calls them the Aaron Donald / John Randle and Dwight Freeney / Elvis Dumervil types) are weak in the game's own data, compared with the position's Balanced preset (45 and 40):

| | PEIW Play Rec `PRGW` | PEIW Awareness `AWRW` | PEIW Learning `LRNW` | PEOW Intangibles `OINW` | PEOW Learning `OLNW` |
|---|---|---|---|---|---|
| DT Balanced (45) / One Gap (47) | 10 / 5 | 31 / 10 | 18 / 5 | 15 / 3 | 10 / 3 |
| DE Balanced (40) / Speed Rusher (42) | 15 / 5 | 31 / 5 | 18 / 5 | 25 / 3 | 15 / 1 |

So a smart pass rusher rates low under those types. The weights editor's **Copy Play Rec / Awareness / Learning from Balanced** button fills in those three `PEIW` weights and the Learning grade's weight `OLNW` from the position's Balanced preset. Measured on the league's players in a save, the three rating weights alone move an overall by about 0.2 points on average (at most 1), so the Learning grade's weight is what makes the difference: with it, overalls move by 2.3 (DT) and 3.6 (DE) on average, up to -13 / +8, and the correlation of the type with the average of Play Rec, Awareness and Learning goes from 0.54 to 0.75 (DT) and 0.65 to 0.85 (DE); adding `OINW` as well brings it to 0.88 and 0.92. Edit the boxes for anything else.

**The game itself cannot be changed this way.** The shipped database exists as entry 46 of `qkl_boot.ast` and as a byte-identical copy in entry 1816 of `qkl_fe2ig.ast`, stored as plain bytes. Both were patched (eight weights, 21 bytes each, read back correctly) and the game started again: Evaluate Roster under Undersized Speed Rusher still showed the original numbers (Brown 78, Anderson 81, Bazuin 65, Ogunleye 87, Idonije 69, against 72, 73, 60, 83, 65 predicted with the new weights). No other raw copy of the table exists in the five archives or the executable, and the on-screen overalls are stored nowhere in the save, so where the running game takes its weights from is not known. The original bytes were written back (byte-identical) and the idea was dropped.

## In-game readings

Taken from the Evaluate Roster screen of a test career (Bears), one preset at a time, each shown as *game / the editor's estimate*. The bodies (`PHGT` inches, `PWGT` pounds minus 160): Tillman 73 / 36, R. Manning 68 / 25, Vasher 70 / 17, Graham 72 / 35, McBride 69 / 25, Archuleta 72 / 55, Harris 75 / 132, Dvoracek 75 / 145, Adams 72 / 139, Garay 76 / 150, M. Brown 70 / 47, D. Manning 71 / 42.

| Preset | Tillman | R. Manning | Vasher | Graham | McBride | Archuleta |
|---|---|---|---|---|---|---|
| CB Balanced (60) |  | 82 / 82 | 89 / 89 | 69 / 69 | 76 / 76 |  |
| CB Man Coverage/Ballhawk (61) |  | 78 / 78 | 88 / 87 | 64 / 65 | 72 / 72 |  |
| CB Strong/Press/Run Support (62) |  | 79 / 79 | 85 / 84 | 70 / 71 | 73 / 74 |  |
| CB Prototype (63) | 87 / 87 | 78 / 78 | 85 / 84 | 74 / 74 |  |  |
| CB Cover 2 (64) | 84 / 82 | 77 / 77 | 88 / 87 | 55 / 56 |  |  |
| SS Balanced (70) |  |  |  |  |  | 67 / 66 |
| SS Coverage (71) |  |  |  |  |  | 62 / 62 |
| SS Prototype (72) |  |  |  |  |  | 78 / 77 |
| SS Run Support/Big Hitter (73) |  |  |  |  |  | 73 / 72 |
| SS Smart/Productive (74) |  |  |  |  |  | 62 / 62 |

| Preset | Harris | Dvoracek | Adams | Garay |
|---|---|---|---|---|
| DT Balanced (45) | 89 / 89 | 69 / 69 | 66 / 69 | 66 / 67 |
| DT Prototype (46) | 84 / 85 | 73 / 74 | 72 / 72 | 76 / 77 |
| DT One Gap Penetrator (47) | 90 / 89 | 68 / 68 | 65 / 65 | 54 / 54 |
| DT Run Stopper (48) | 86 / 85 | 70 / 70 | 71 / 71 | 71 / 72 |
| DT Versatile/3-4 (49) | 87 / 87 | 69 / 70 | 70 / 69 | 70 / 70 |

| Preset | M. Brown | D. Manning |
|---|---|---|
| FS Balanced (65) | 82 / 81 | 77 / 76 |
| FS Man Coverage (66) | 82 / 81 | 75 / 75 |
| FS Centerfielder (67) | 82 / 81 | 75 / 74 |
| FS Prototype (68) | 82 / 80 | 82 / 80 |
| FS Run Support/Blitzer (69) | 80 / 79 | 74 / 73 |

Over these 55 readings the estimate is exact for 30, within 1 for 53; the worst is 3. (Before the game's own Size lookup was found, with an approximated Size, it was exact for 24, within 1 for 51 and within 2 for 54.) Nothing in the estimate is fitted to these readings. The remaining error is almost constant per player (the same player is 1 high or 1 low under most presets), which points at the Durability grade: the game mixes in a part we have not identified (defensive tackles with a high body-part score come out exactly one lower, kickers and punters two or three higher). (These 55 readings were taken before the Production grade was added; for the figures with it, see *The Production grade*.)

## Not known

- **The extra part of Durability** (see above): the body-part average is exact for 310 of 350 prospects; defensive tackles with a high score, kickers and punters differ systematically.
- **The game's own curve for a statistic's grade** between 0 and the league's best (the editor uses a plain percentage, which fits best but is not the game's lookup), and whether the Production grade moves the overall in the game when a player's statistics are changed. And what Production is for prospects (their stored grades run 1 to 99 with a median of 20 and correlate with Learning and Awareness; a table `POSC` with a range per position group may be its scale).
- **The last bit of Durability**: about one prospect in nine differs from the body-part average by 1 or 2.
- Every position has now been compared with the Evaluate Roster screen (436 readings), but QB, FB and HB only 14, 11 and 23 times: more readings there would show how far the fitted curve can be trusted.
