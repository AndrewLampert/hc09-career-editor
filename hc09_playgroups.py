#!/usr/bin/env python3
"""The game's play groups (PBAI.AIGR) and what taking plays out of a playbook does to them.

Every playbook the game ships has at least one play in each of the game's play groups (26 on defense, 32 on offense: checked on all 79 shipped books). A group names the kind of
situation a play is called in; Ask Coach and the plays the game picks for a team come from those groups. A tester who took out every dime play of a playbook got Ask Coach with the players
standing in the huddle and no play run, in the game and in Xenia. The editor therefore refuses a removal that would leave a group of a playbook with no play (it keeps every group that
still has a play, and only looks at groups the playbook had a play in before: a book that is already missing a group is not blamed for it).

Pure functions over rows, no game files and no GUI. A row is a dict with BOKL (the playbook key), PBPL (the play id) and AIGR (the group); all values are compared as stripped strings.
"""
from __future__ import annotations

from collections import defaultdict

CACHE_FILE = "pbai.csv"                              # the master PBAI as the Playbooks tab caches it
REQUIRED_COLUMNS = ("BOKL", "PBPL", "AIGR")


def _key(row, name):
    return str(row.get(name, "") if row.get(name, "") is not None else "").strip()


def index_rows(*row_lists):
    """{(BOKL, PLYL): {AIGR}} from any number of PBAI row lists (the game's, then the save's own)."""
    out = defaultdict(set)
    for rows in row_lists:
        for r in rows or ():
            bokl, plyl, group = _key(r, "BOKL"), _key(r, "PBPL"), _key(r, "AIGR")
            if bokl and plyl and group:
                out[(bokl, plyl)].add(group)
    return out


def books_in(index):
    """The playbook keys the index knows plays of."""
    return {b for b, _p in index}


def _order(value):
    """Numeric ids in number order, anything else after them (so lists come out the same every time)."""
    return (0, int(value), "") if value.lstrip("-").isdigit() else (1, 0, value)


def group_members(index, book_keys, plays):
    """{group: [play ids]} of the given plays: a play's groups are the union over the playbook keys (a custom playbook is based on a shipped one, whose rows its plays use)."""
    out = defaultdict(list)
    for plyl in sorted(plays, key=_order):
        groups = set()
        for b in book_keys:
            groups |= index.get((b, plyl), set())
        for g in groups:
            out[g].append(plyl)
    return out


def all_groups(index, book_keys):
    """Every group the playbook keys have a play in (the stock playbook(s) the book is based on): what a playbook is expected to cover."""
    keys = set(book_keys)
    return {g for (b, _p), groups in index.items() if b in keys for g in groups}


def emptied_by(index, book_keys, plays_before, plays_after):
    """The groups that had a play before and have none after: {group: [the plays taken out that were in it]} (group order: numeric where the group is a number). {} when the index knows nothing of this
    playbook (a book without rows, so nothing can be said)."""
    if not any(b in books_in(index) for b in book_keys):
        return {}
    before = group_members(index, book_keys, plays_before)
    after = group_members(index, book_keys, plays_after)
    gone = set(plays_before) - set(plays_after)
    out = {}
    for g in sorted(before, key=_order):
        if not after.get(g):
            out[g] = [p for p in before[g] if p in gone]
    return out


# ---- preset audibles (PBAU) -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# The master play database (qkl_boot.ast entry 40) has a table PBAU: BOKL (the playbook), PBPL (the play), FTYP (the kind of formation the list is for, as PBFM.FTYP: 1 offense, 11 defense; 2 and 3 are the
# offense's kickoff / punt lists, 12 and 13 the defense's return lists) and PBAU (the slot, 1-5). Checked on the shipped data (2026-12-02): 29 of the 43 offensive playbooks have an offensive list of 2-5
# plays (the Colts' "Tom Moore Pass Attack" 4), 24 of the 36 defensive ones a defensive list of 2-5, no slot is used twice, no play is listed twice, and every listed play is in its playbook.
AUDIBLES_CACHE_FILE = "pbau.csv"
AUDIBLE_COLUMNS = ("BOKL", "PBPL", "FTYP", "PBAU")
AUDIBLE_LISTS = {"1": "Offense", "11": "Defense"}     # the lists the play-call screen's audibles come from; the special-teams lists are left out


def audible_index(*row_lists):
    """{BOKL: {PLYL: slot}} of the offensive and defensive preset audibles in PBAU row lists (slot as an int, 1-5). Rows of the special-teams lists and rows without a slot are left out."""
    out = defaultdict(dict)
    for rows in row_lists:
        for r in rows or ():
            bokl, plyl, ftyp, slot = _key(r, "BOKL"), _key(r, "PBPL"), _key(r, "FTYP"), _key(r, "PBAU")
            if bokl and plyl and ftyp in AUDIBLE_LISTS and slot.isdigit():
                out[bokl].setdefault(plyl, int(slot))
    return out


def audibles_of(index, book_keys, plays=None):
    """{PLYL: slot} of a playbook's preset audibles: the first of book_keys that has a list (the playbook itself, then the shipped playbook a custom one is based on), limited to `plays` when given
    (the plays the playbook holds now)."""
    for b in book_keys:
        found = index.get(b)
        if found:
            keep = None if plays is None else set(plays)
            return {p: s for p, s in found.items() if keep is None or p in keep}
    return {}


# ---- play groups for plays copied in from another playbook ------------------------------------------------------------------------------------------------------------------------------------------
# A play copied into a playbook used to get only its link rows (PGPL), so the game had no group rows for it in that playbook and Ask Coach never suggested it (a tester's finding, 2026-12-02). The
# copy now also writes the play's rows from the playbook it comes from, under the target playbook's key, into the save's PBAI table: the same per-playbook rows the game files hold for its own plays
# (one row per group, with the playbook's weight `prct`). The save's table has room for a fixed number of rows (PLAYBOOK_GROUP_ROWS_CAP in the editor), so the rows are handed out fairly: first one
# row (the play's heaviest group) to every play, then a second one to every play that has more, and so on until the room runs out.
GROUP_COLUMNS = ("BOKL", "PBPL", "SETL", "AIGR", "PLYT", "PLF_", "vpos", "prct")


def _weight(row):
    value = _key(row, "prct")
    return int(value) if value.lstrip("-").isdigit() else 0


def source_rows(rows, book_keys, plyl):
    """The group rows of one play in a playbook (any of its keys: itself, then the shipped playbook a custom one is based on), one per group, heaviest first (the first key's row wins a group)."""
    keys = list(book_keys)
    found = [r for r in rows or () if _key(r, "PBPL") == plyl and _key(r, "BOKL") in keys]
    found.sort(key=lambda r: (keys.index(_key(r, "BOKL")), -_weight(r)))
    out, seen = [], set()
    for r in found:
        g = _key(r, "AIGR")
        if g and g not in seen:
            seen.add(g)
            out.append(r)
    out.sort(key=lambda r: -_weight(r))
    return out


def copy_rows(rows, target_key):
    """The rows as they go into the save for the target playbook: every column kept, the playbook key replaced."""
    return [{c: (target_key if c == "BOKL" else _key(r, c)) for c in GROUP_COLUMNS} for r in rows]


def share_rows(per_play, room):
    """per_play: [[rows of one play, heaviest first]]. Hands out at most `room` rows: one to each play in turn, then a second to each play that has one, and so on. Returns [[the rows each play gets]]
    (same order as per_play)."""
    chosen = [[] for _ in per_play]
    room = max(0, int(room))
    depth = 0
    while room > 0 and any(depth < len(rows) for rows in per_play):
        for i, rows in enumerate(per_play):
            if room <= 0:
                break
            if depth < len(rows):
                chosen[i].append(rows[depth])
                room -= 1
        depth += 1
    return chosen
