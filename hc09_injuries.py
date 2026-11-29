"""
Injuries of a career save: who is hurt, with what, for how long, and healing them.

An injured player has a row in the save's table INJY (PGID, TGID, INJT the injury type, INJL its length, INIR injured reserve, ...), his player row says why he is inactive (PIRE, 7 for the
injured ones seen) and how many weeks he has been hurt (PWIN), and the health of his body parts is below its maximum. The names of the injury types are the game's own table EINJ (ENDN the
name, ENUV its number), read from the game files. Some careers also have players still marked hurt (PIRE 7 or PWIN above 0) with no INJY row; the editor calls those leftover marks and can
clear them. Healing: the INJY row is removed, the marks are cleared and the body-part health is put back to its maximum. Seen in saved data only: not tried in the game.

Standard library only (no Tk). Rows are the dicts of text the bridge exports.
"""

HEALTH_PAIRS = (("PHDC", "PHDX"), ("PLAC", "PLAX"), ("PRAC", "PRAX"), ("PLLC", "PLLX"), ("PRLc", "PRLx"), ("PTRC", "PTRX"))
INJURED_REASONS = (7, 8)           # the values of PIRE that the injured players carried in the careers read (7 for nearly all)
MAX_WEEKS = 52


def to_int(value, default=None):
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return default


def injury_names(einj_rows):
    """{injury type number: name} from the game's EINJ table (ENUV, ENDN)."""
    out = {}
    for r in einj_rows or ():
        number, name = to_int(r.get("ENUV")), str(r.get("ENDN", "")).strip()
        if number is not None and name:
            out[number] = name
    return out


def players_by_id(play_rows):
    return {str(r.get("PGID", "")).strip(): r for r in play_rows if str(r.get("PGID", "")).strip()}


def injured(injy_rows, play_rows, names=None):
    """One entry per INJY row whose player exists: {pgid, tgid, name, position, type, injury, length, weeks, ir, row (the INJY row's index)}."""
    players = players_by_id(play_rows)
    names = names or {}
    out = []
    for i, r in enumerate(injy_rows):
        pgid = str(r.get("PGID", "")).strip()
        p = players.get(pgid)
        if p is None:
            continue
        kind = to_int(r.get("INJT"))
        out.append({"pgid": pgid, "tgid": str(r.get("TGID", "")).strip(), "name": f"{p.get('PFNA', '')} {p.get('PLNA', '')}".strip(), "position": to_int(p.get("PPOS")),
                    "type": kind, "injury": names.get(kind, f"injury {kind}"), "length": to_int(r.get("INJL")), "weeks": to_int(p.get("PWIN"), 0), "ir": to_int(r.get("INIR"), 0) == 1, "row": i})
    return out


def leftovers(injy_rows, play_rows):
    """The player rows still marked hurt (PIRE 7 or 8, or PWIN above 0) that have no INJY row."""
    hurt = {str(r.get("PGID", "")).strip() for r in injy_rows}
    return [p for p in play_rows if str(p.get("PGID", "")).strip() not in hurt and (to_int(p.get("PIRE"), 0) in INJURED_REASONS or to_int(p.get("PWIN"), 0) > 0)]


def _clear_marks(p, restore_health=True):
    changed = False
    if to_int(p.get("PIRE"), 0) in INJURED_REASONS:
        p["PIRE"], changed = "0", True
    if to_int(p.get("PWIN"), 0) > 0:
        p["PWIN"], changed = "0", True
    if restore_health:
        for now, top in HEALTH_PAIRS:
            a, b = to_int(p.get(now)), to_int(p.get(top))
            if a is not None and b is not None and a < b:
                p[now], changed = str(b), True
    return changed


def heal(injy_rows, play_rows, pgids):
    """(new INJY rows, new player rows, players healed): the INJY rows of the players `pgids` taken out, their marks cleared and their body-part health put back to the maximum. The input rows
    are not changed."""
    wanted = {str(p) for p in pgids}
    injy = [dict(r) for r in injy_rows if str(r.get("PGID", "")).strip() not in wanted]
    play = [dict(r) for r in play_rows]
    healed = 0
    hurt = {str(r.get("PGID", "")).strip() for r in injy_rows}
    for p in play:
        pgid = str(p.get("PGID", "")).strip()
        if pgid in wanted:
            marked = _clear_marks(p)
            if marked or pgid in hurt:
                healed += 1
    return injy, play, healed


def clear_leftovers(injy_rows, play_rows):
    """(new player rows, players cleared): the leftover marks cleared (health is not touched: there is no injury to heal)."""
    stale = {id(p) for p in leftovers(injy_rows, play_rows)}
    play, cleared = [], 0
    for p in play_rows:
        q = dict(p)
        if id(p) in stale:
            cleared += int(_clear_marks(q, restore_health=False))
        play.append(q)
    return play, cleared


def set_length(injy_rows, pgids, weeks):
    """(new INJY rows, rows changed): the injury length of the players `pgids` set to `weeks` (1 to 52)."""
    weeks = int(weeks)
    if not 1 <= weeks <= MAX_WEEKS:
        raise ValueError(f"An injury lasts 1 to {MAX_WEEKS} weeks.")
    wanted = {str(p) for p in pgids}
    out, changed = [], 0
    for r in injy_rows:
        q = dict(r)
        if str(r.get("PGID", "")).strip() in wanted and to_int(r.get("INJL")) != weeks:
            q["INJL"] = str(weeks)
            changed += 1
        out.append(q)
    return out, changed
