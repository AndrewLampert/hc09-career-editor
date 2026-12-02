"""Put one custom playbook of a PROFILE save into a career that already exists (the editor's "Put this playbook into a career").

A custom playbook (Playbooks 1-10) lives in the profile: its row in PLAB, its link rows (PGPL plays, PGSS sets, PGSL set-under-formation, PGFM formations, all keyed by the playbook number BOKL = PLAB.PBGI)
and the definitions of the custom plays it holds (PBPL SETL SETP SETG SGFF PLYS PLPD PLRD PLCM). The game copies all of that into a career when the playbook is chosen at New Career. A career that already
exists keeps the copy it made then, so a change made in the profile later does not reach it. plan() works out what the career's copy has to be to equal the profile's version of ONE playbook:

- the career's PLAB row of the playbook (name, parent) is the profile's, or is added;
- the career's link rows of the playbook are replaced by the profile's (the rows of every other playbook stay exactly as they are), kept in the sorted place the game's own rows have;
- the definitions of the playbook's custom plays: a play the career lacks is added (hc09_plays.missing_definitions: not when one of its ids is already used by a different play there), a play it has is made
  equal to the profile's when both copies have the same rows (hc09_plays.sync_play_definition), else the career's copy is kept and the play is named.

Pure functions on lists of row dicts (strings), so they can be checked without a save. The window reads the tables, calls plan(), writes the changed tables with a backup and checks the result."""
import hc09_plays as PL

LINK_TABLES = ("PGPL", "PGSS", "PGSL", "PGFM")
PLAB_COPIED = ("BNAM", "PBAN", "PBPR")                      # what of a PLAB row follows the profile; the key columns (BGID BOFF PBGI BORD PI34) stay the career's
TABLES = ("PLAB",) + LINK_TABLES + PL.DEFINITION_TABLES


def _key(row, name):
    return (row.get(name) or "").strip()


def _same(a, b, headers):
    """Two row lists equal in the given columns (strings, whitespace ignored)."""
    return len(a) == len(b) and all(all(_key(x, h) == _key(y, h) for h in headers) for x, y in zip(a, b))


def replace_book_rows(rows, bokl, mine):
    """A link table's rows with those of playbook `bokl` replaced by `mine` (the profile's rows of it, in the profile's order). The new rows go where the old ones were; with no old rows they go among the custom
    playbooks' rows (numbers 1 to 10) in number order, else at the end: the game wrote its stock playbooks first and the custom ones after them, and this keeps that layout."""
    out, placed = [], False
    for r in rows:
        if _key(r, "BOKL") == str(bokl):
            if not placed:
                out.extend(dict(m) for m in mine)
                placed = True
            continue
        out.append(r)
    if not placed:
        b = int(bokl)
        custom = [i for i, r in enumerate(out) if _key(r, "BOKL").isdigit() and 1 <= int(_key(r, "BOKL")) <= 10]
        after = [i for i in custom if int(_key(out[i], "BOKL")) < b]
        before = [i for i in custom if int(_key(out[i], "BOKL")) > b]
        at = after[-1] + 1 if after else (before[0] if before else len(out))
        out[at:at] = [dict(m) for m in mine]
    return out


def custom_book_row(profile, side, bgid):
    """The profile's PLAB row of a custom playbook (side "1" offense / "0" defense, BGID), or None."""
    return next((r for r in profile.get("PLAB", []) if _key(r, "BOFF") == str(side) and _key(r, "BGID") == str(bgid)), None)


def plan(profile, career, headers, side, bgid, stock_sets=()):
    """What to write so the career holds the profile's version of one custom playbook.
    profile, career: {TABLE: [row dicts]} of TABLES (a table a save lacks is []); headers: {TABLE: [column names]} of the CAREER's tables (rows are written in those columns).
    Returns {"tables": {TABLE: [the whole new row list]} for the tables that change, "bokl", "name", "added": [play names], "synced": [play names], "kept": [(play name, why)], "counts": {TABLE: (before, after)}}.
    Raises ValueError when the profile has no such playbook."""
    prow = custom_book_row(profile, side, bgid)
    if prow is None:
        raise ValueError("The profile has no such custom playbook.")
    bokl = _key(prow, "PBGI")
    if not bokl.isdigit():
        raise ValueError("That playbook has no playbook number in the profile (PBGI), so its links cannot be told apart.")
    new = {t: [dict(r) for r in career.get(t, [])] for t in TABLES}
    cols = {t: list(headers.get(t) or []) or sorted({h for r in career.get(t, []) for h in r} | {h for r in profile.get(t, []) for h in r}) for t in TABLES}
    changed = []

    # the playbook's own row
    crow = next((r for r in new["PLAB"] if _key(r, "BOFF") == str(side) and _key(r, "BGID") == str(bgid)), None)
    if crow is None:
        new["PLAB"].append({h: prow.get(h, "") for h in cols["PLAB"]})
        changed.append("PLAB")
    else:
        edited = False
        for h in PLAB_COPIED:
            if h in cols["PLAB"] and h in prow and _key(crow, h) != _key(prow, h):
                crow[h] = prow[h]
                edited = True
        if edited:
            changed.append("PLAB")

    # the links: the profile's rows of this playbook replace the career's
    counts = {}
    for t in LINK_TABLES:
        old = career.get(t, [])
        mine = [{h: r.get(h, "") for h in cols[t]} for r in profile.get(t, []) if _key(r, "BOKL") == bokl]
        rows = replace_book_rows(new[t], bokl, mine)
        counts[t] = (sum(1 for r in old if _key(r, "BOKL") == bokl), len(mine))
        if not _same(rows, old, cols[t]):
            new[t] = rows
            changed.append(t)
        else:
            new[t] = [dict(r) for r in old]

    # the definitions of the custom plays the playbook holds
    defs_profile = {t: profile.get(t, []) for t in PL.DEFINITION_TABLES}
    names = {(int(r["SETL"]), int(r["PLYL"])): (r.get("name") or "").strip() for r in profile.get("PBPL", []) if _key(r, "SETL").isdigit() and _key(r, "PLYL").isdigit()}
    before_defs = {(int(r["SETL"]), int(r["PLYL"])) for r in career.get("PBPL", []) if _key(r, "SETL").isdigit() and _key(r, "PLYL").isdigit()}
    career_view = {t: new[t] for t in PL.DEFINITION_TABLES}
    career_view["PGPL"] = new["PGPL"]
    add, skipped = PL.missing_definitions(defs_profile, career_view, int(bokl), {x for x in stock_sets if str(x).isdigit()})
    added = []
    for t in PL.DEFINITION_TABLES:
        if add.get(t):
            new[t].extend({h: r.get(h, "") for h in cols[t]} for r in add[t])
            if t not in changed:
                changed.append(t)
    for r in add.get("PBPL", []):
        added.append((r.get("name") or "").strip() or f"play {r.get('PLYL')}")
    synced, kept = [], [(n, "its ids are already used by a different play in the career") for n in skipped]
    seen = set()                                                # plays are told apart by (SETL, PLYL), never by name: two plays of a book may share one (Codex, #151)
    for r in profile.get("PGPL", []):
        if _key(r, "BOKL") != bokl or not (_key(r, "SETL").isdigit() and _key(r, "PLYL").isdigit()):
            continue
        key = (int(r["SETL"]), int(r["PLYL"]))
        if key not in names or key not in before_defs or key in seen:            # (a play left out for its ids has no copy under them in the career: it is not in before_defs)
            continue
        seen.add(key)
        try:
            changes = PL.sync_play_definition(defs_profile, {t: new[t] for t in PL.DEFINITION_TABLES}, key[0], key[1])
        except ValueError as e:
            kept.append((names[key], str(e)[:120]))
            continue
        if changes:
            for t, rows in changes.items():
                new[t] = [dict(x) for x in rows]
                if t not in changed:
                    changed.append(t)
            synced.append(names[key])
    return {"tables": {t: new[t] for t in changed}, "bokl": bokl, "name": _key(prow, "BNAM"), "added": added, "synced": synced, "kept": kept, "counts": counts,
            "headers": {t: cols[t] for t in changed}}


def summary(result):
    """The result of plan() in words, for the confirmation and the message afterwards."""
    c = result["counts"]
    parts = [f"{result['name']}: plays {c['PGPL'][0]} -> {c['PGPL'][1]}"]
    if result["added"]:
        parts.append(f"{len(result['added'])} custom play{'s' if len(result['added']) != 1 else ''} copied into the career ({', '.join(result['added'][:4])}{', ...' if len(result['added']) > 4 else ''})")
    if result["synced"]:
        parts.append(f"{len(result['synced'])} custom play{'s' if len(result['synced']) != 1 else ''} made equal to the profile's ({', '.join(result['synced'][:4])}{', ...' if len(result['synced']) > 4 else ''})")
    if result["kept"]:
        parts.append("left as the career has them: " + "; ".join(f"{n} ({why})" for n, why in result["kept"][:4]))
    return ". ".join(parts) + "."
