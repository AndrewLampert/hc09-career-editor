"""The game's Production grade: the seventh grade of a player's overall under a team position philosophy (the other six are in guiHC09.philosophy_grades).

How the game works it out (rebuilt from the game's code and checked against overalls read off the running game; see docs/hc09_position_presets.md):

1. The preset's rows of the game table PEPW (one row per preset and statistic): the statistic id (PDGS), its weight (PGSW) and a maximum (pgms).
2. A statistic's value for a player: one season or the whole career, from the statistics tables of the save. The formulas are in docs/production_stat_map.json. The season is the one being played
   once regular-season games have been played (SEAI.SEST 0 = the regular season, and SEAI.SEWN above 0 weeks played), else the last one that was completed, SEAI.SEYR - 1 (255 while the first season is
   still being played). Read off the running game (Evaluate Roster, PROD column): at the start of a regular season (SEWN 0), in the preseason and in the offseason it is the last completed season,
   at the end of a regular season (SEWN 16) the current one. (SEWN also counts weeks in the offseason: 10 on draft day, so it cannot be used alone.) What the game reads in the playoffs is not known.
   A value is 0 when the player has no games in that scope.
3. The reference is the league's best value of that statistic (table PGST, column PGBS), lowered to the preset's maximum when that is not 0 and smaller.
4. The grade of a statistic: 0 when the value is 0 or below, 100 when it reaches the reference, else its percentage of the reference (whole number). The two ends are the game's; the percentage between
   them was chosen because it fits the overalls read from the game best (the game reads a lookup curve that was not taken apart).
5. Production = Sum(grade * weight) // Sum(weight) over the preset's rows.

Nothing here reads a file or opens a window: it works on rows already read."""
import ast
import json
import os
import re

STAT_MAP_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "docs", "production_stat_map.json")
CAREER_TABLES = ("PCOF", "PCDE", "PCOL", "PCKI", "PCNG")
SEASON_TABLES = ("PSOF", "PSDE", "PSOL", "PSKI", "PSNG")
LEAGUE_TABLES = ("PGST", "SEAI")
SAVE_TABLES = CAREER_TABLES + SEASON_TABLES + LEAGUE_TABLES        # what to read from a save for the Production grade
_REF = re.compile(r"\b([A-Z0-9]{4})\.(\w{4})\b")


class _Unsupported(ValueError):
    pass


def _compile(expr):
    """A statistic's formula as a function of {"TABLE.column": number}. Only column references, whole numbers, + * / and brackets are allowed; '/' is whole-number division and a division by 0
    makes the whole value 0 (the game's rule, as seen in the readings)."""
    names = {}

    def sub(m):
        key = f"{m.group(1)}.{m.group(2)}"
        names.setdefault(key, f"_c{len(names)}")
        return names[key]

    tree = ast.parse(_REF.sub(sub, expr).strip(), mode="eval")

    def walk(node):
        if isinstance(node, ast.Expression):
            return walk(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, int) and not isinstance(node.value, bool):
            value = node.value
            return lambda env: value
        if isinstance(node, ast.Name) and node.id in names.values():
            name = node.id
            return lambda env: env[name]
        if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Mult, ast.Div)):
            left, right, op = walk(node.left), walk(node.right), node.op
            if isinstance(op, ast.Add):
                return lambda env: left(env) + right(env)
            if isinstance(op, ast.Mult):
                return lambda env: left(env) * right(env)
            return lambda env: left(env) // right(env)               # ZeroDivisionError is caught where the value is asked for
        raise _Unsupported(f"not allowed in a statistic's formula: {ast.dump(node)[:60]}")

    run = walk(tree)
    columns = {names[k]: tuple(k.split(".")) for k in names}
    return run, columns


class StatMap:
    """The statistic formulas of docs/production_stat_map.json, compiled."""

    def __init__(self, raw):
        self.stats = {}
        for key, info in raw["stats"].items():
            sid = int(key)
            if info["expr"] == "passer_rating":
                self.stats[sid] = (info["scope"], None, {})
            else:
                run, columns = _compile(info["expr"])
                self.stats[sid] = (info["scope"], run, columns)

    @classmethod
    def load(cls, path=STAT_MAP_FILE):
        try:
            with open(path, encoding="utf-8") as f:
                return cls(json.load(f))
        except (OSError, ValueError, _Unsupported, SyntaxError):
            return None

    def tables(self):
        """Every save table the formulas read."""
        return {t for _scope, _run, columns in self.stats.values() for t, _col in columns.values()}


def _to_int(value):
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return 0


def passer_rating(att, comp, yds, td, ints):
    """The NFL passer rating, whole number (0 when there is no attempt)."""
    if att <= 0:
        return 0
    clip = lambda x: max(0.0, min(2.375, x))
    parts = clip((comp / att - 0.3) * 5) + clip((yds / att - 3) * 0.25) + clip(td / att * 20) + clip(2.375 - ints / att * 25)
    return int(parts / 6 * 100)


def stat_grade(value, reference, cap):
    """The grade 0-100 of one statistic: reference = the league's best value, cap = the preset's maximum (0 for none)."""
    if cap and cap < reference:
        reference = cap
    if value <= 0:
        return 0
    if value >= reference:
        return 100
    return value * 100 // reference


def production_from_grades(parts):
    """Production from [(grade, weight)] of a preset's statistics: Sum(grade * weight) // Sum(weight). With a total weight of 1 or less the sum itself is the grade (the game's rule)."""
    total = sum(g * w for g, w in parts)
    weight = sum(w for _g, w in parts)
    return total // weight if weight > 1 else total


class ProductionData:
    """The statistics of one save, ready to give a player's Production grade. tables: {table name: [row dicts]} of SAVE_TABLES, as read from the save; stat_map: a StatMap.
    `available` is False when the save lacks what is needed (an old save, or one the bridge cannot read the statistics of): the caller then counts Production as 0 and says so."""

    def __init__(self, tables, stat_map, season=None):
        self.stat_map = stat_map
        self.best = {}
        for r in tables.get("PGST") or []:
            self.best[_to_int(r.get("PDGS"))] = _to_int(r.get("PGBS"))
        self.career = {t: {str(r.get("PGID", "")).strip(): r for r in tables.get(t) or []} for t in CAREER_TABLES}
        self.season_rows = {t: {(str(r.get("PGID", "")).strip(), _to_int(r.get("SEYR"))): r for r in tables.get(t) or []} for t in SEASON_TABLES}
        sea = (tables.get("SEAI") or [None])[0]
        if season is not None:
            self.season = season
        elif sea is not None and str(sea.get("SEYR", "")).strip() != "":
            year = _to_int(sea.get("SEYR"))
            in_season = str(sea.get("SEST", "")).strip() == "0" and _to_int(sea.get("SEWN")) > 0      # the regular season, with at least one week played
            self.season = (year if in_season else year - 1) % 256    # the current season once games count, else the last completed one (255 while the first one is being played)
        else:
            self.season = None
        self.available = bool(self.best) and self.season is not None and stat_map is not None      # a save with no statistics yet still gives 0 for everyone: that is a result, not a gap
        self._cache = {}

    def _row(self, table, pgid):
        if table in self.career:
            return self.career[table].get(pgid)
        return self.season_rows.get(table, {}).get((pgid, self.season))

    def games(self, pgid, scope):
        r = self._row("PCNG" if scope == "career" else "PSNG", pgid)
        return _to_int(r.get("cgmp" if scope == "career" else "sgmp")) if r else 0

    def value(self, sid, pgid):
        """The player's value of statistic `sid`: 0 when he has no games in its scope or the formula cannot be worked out."""
        key = (sid, pgid)
        if key in self._cache:
            return self._cache[key]
        scope, run, columns = self.stat_map.stats.get(sid, (None, None, {}))
        out = 0
        if scope is not None and self.games(pgid, scope):
            if run is None:                                           # the passer rating
                prefix, table = ("c", "PCOF") if scope == "career" else ("s", "PSOF")
                r = self._row(table, pgid) or {}
                out = passer_rating(*(_to_int(r.get(prefix + c)) for c in ("aat", "acm", "aya", "atd", "ain")))
            else:
                env = {}
                for name, (table, col) in columns.items():
                    r = self._row(table, pgid)
                    env[name] = _to_int(r.get(col)) if r else 0
                try:
                    out = run(env)
                except ZeroDivisionError:
                    out = 0
        self._cache[key] = out
        return out

    def grade(self, pgid, preset_rows):
        """The Production grade (0-100) of one player under a preset whose PEPW rows are [(statistic id, weight, maximum)]; None when this save has no statistics to work it out from."""
        if not self.available or not preset_rows:
            return None
        pgid = str(pgid).strip()
        return production_from_grades([(stat_grade(self.value(sid, pgid), self.best.get(sid, 0), cap), weight) for sid, weight, cap in preset_rows])
