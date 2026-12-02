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
