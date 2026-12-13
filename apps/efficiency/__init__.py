"""Standalone app: Current NFL Efficiency Stats (/efficiency, /api/efficiency).

Pre-computes 2026 season and every-game offensive and defensive efficiency data offline via
pipeline/efficiency/export_efficiency.py into data/efficiency_season.json and data/efficiency_games.json.
"""
from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from pathlib import Path

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import HTMLResponse, Response

HERE = Path(__file__).resolve().parent
router = APIRouter()

_SEASON_PATH = HERE / "data" / "efficiency_season.json"
_GAMES_PATH = HERE / "data" / "efficiency_games.json"
_PAGE_PATH = HERE / "page.html"
_STYLE_PATH = HERE / "style.css"
_APP_PATH = HERE / "app.js"

_STATE: dict = {
    "season_bytes": None,
    "season": None,
    "games": None,
    "off_map": {},
    "def_map": {},
    "week_cache": {},
    "page": None,
    "style": None,
    "app": None,
    "ver": "1",
    "error": None,
}

try:
    _STATE["season_bytes"] = _SEASON_PATH.read_bytes()
    _games_bytes = _GAMES_PATH.read_bytes()
    _STATE["season"] = json.loads(_STATE["season_bytes"])
    _STATE["games"] = json.loads(_games_bytes)
    _STATE["style"] = _STYLE_PATH.read_bytes()
    _STATE["app"] = _APP_PATH.read_bytes()
    _ver = hashlib.sha1(_STATE["season_bytes"] + _games_bytes + _STATE["style"] + _STATE["app"]).hexdigest()[:8]
    _STATE["ver"] = _ver
    _STATE["page"] = _PAGE_PATH.read_text(encoding="utf-8").replace("__VER__", _ver)

    season = _STATE["season"]
    games = _STATE["games"]
    off_map = {p["id"]: p for p in season.get("off_players", [])}
    def_map = {p["id"]: p for p in season.get("def_players", [])}
    _STATE["off_map"] = off_map
    _STATE["def_map"] = def_map
    off_yds_idx = games["off_cols"].index("yards")

    # Pre-index per-week player game logs into serialized JSON bytes for instant /api/efficiency/week/{w}
    week_buckets: dict[int, dict] = defaultdict(
        lambda: {"off": {"whole": [], "comp": []}, "def": {"whole": [], "comp": []}}
    )
    for pid, scopes in games.get("off", {}).items():
        pinfo = off_map.get(pid)
        if not pinfo:
            continue
        for sc in ("whole", "comp"):
            sc_rows = scopes.get(sc, [])
            cum_yds = 0
            for idx_g, row in enumerate(sc_rows):
                wk = int(row[0])
                g_yds = row[5 + off_yds_idx] or 0
                cum_yds += g_yds
                l3_slice = sc_rows[max(0, idx_g - 2) : idx_g + 1]
                l3_yds_pg = round(sum((r[5 + off_yds_idx] or 0) for r in l3_slice) / len(l3_slice), 1)
                if idx_g > 0:
                    prior = sc_rows[idx_g - 1]
                    last_g_yds = prior[5 + off_yds_idx]
                    prior_wk = int(prior[0])
                    prior_opp = str(prior[3])
                else:
                    last_g_yds = None
                    prior_wk = None
                    prior_opp = None
                yds_pg = round(cum_yds / (idx_g + 1), 1)
                yds_rec = [l3_yds_pg, last_g_yds, yds_pg, idx_g + 1, len(l3_slice), prior_wk, prior_opp]
                # [id, name, short, pos, grp, num, team, opp, home, gid, ...stats, yds_rec]
                week_buckets[wk]["off"][sc].append(
                    [pid, pinfo["name"], pinfo["short"], pinfo["pos"], pinfo["grp"], pinfo["num"], row[2], row[3], row[4], row[1]]
                    + row[5:]
                    + [yds_rec]
                )
    for pid, scopes in games.get("def", {}).items():
        pinfo = def_map.get(pid)
        if not pinfo:
            continue
        for sc in ("whole", "comp"):
            for row in scopes.get(sc, []):
                wk = int(row[0])
                week_buckets[wk]["def"][sc].append(
                    [pid, pinfo["name"], pinfo["short"], pinfo["pos"], pinfo["grp"], pinfo["num"], row[2], row[3], row[4], row[1]]
                    + row[5:]
                )

    games_meta = season.get("games", {})
    for wk, bucket in week_buckets.items():
        bucket["off"]["whole"].sort(key=lambda r: (-r[10], -(r[11] or 0)))
        bucket["off"]["comp"].sort(key=lambda r: (-r[10], -(r[11] or 0)))
        bucket["def"]["whole"].sort(key=lambda r: (-r[10], r[11] or 0))
        bucket["def"]["comp"].sort(key=lambda r: (-r[10], r[11] or 0))
        wk_games = [dict(gid=gid, **gm) for gid, gm in games_meta.items() if gm.get("w") == wk]
        wk_games.sort(key=lambda g: (g.get("day", ""), g["gid"]))
        payload = {
            "week": wk,
            "off_cols": games["off_cols"],
            "def_cols": games["def_cols"],
            "games": wk_games,
            "off": bucket["off"],
            "def": bucket["def"],
        }
        _STATE["week_cache"][wk] = json.dumps(payload, separators=(",", ":")).encode("utf-8")
except Exception as e:  # noqa: BLE001
    _STATE["error"] = repr(e)
    print("efficiency app failed to load:", _STATE["error"])


@router.get("/api/efficiency")
def api_efficiency():
    """Season totals, 32-team efficiency splits, and player directory."""
    if _STATE["season_bytes"] is None:
        raise HTTPException(503, "Efficiency data is unavailable right now.")
    return Response(
        _STATE["season_bytes"],
        media_type="application/json",
        headers={"Cache-Control": "public, max-age=60, must-revalidate", "ETag": f'"{_STATE["ver"]}"'},
    )


@router.get("/api/efficiency/week/{week}")
def api_efficiency_week(week: int):
    """All offensive & defensive player game logs for one regular-season week."""
    raw = _STATE["week_cache"].get(week)
    if raw is None:
        raise HTTPException(404, f"Week {week} efficiency data is unavailable.")
    return Response(
        raw,
        media_type="application/json",
        headers={"Cache-Control": "public, max-age=60, must-revalidate", "ETag": f'"{_STATE["ver"]}"'},
    )


@router.get("/api/efficiency/player/{player_id}")
def api_efficiency_player(player_id: str, side: str = Query("auto")):
    """Season profile + every-game efficiency log for one player."""
    games = _STATE["games"]
    season = _STATE["season"]
    if not games or not season:
        raise HTTPException(503, "Efficiency data is unavailable right now.")

    off_p = _STATE["off_map"].get(player_id)
    def_p = _STATE["def_map"].get(player_id)
    if side == "off" and off_p:
        chosen_side = "off"
    elif side == "def" and def_p:
        chosen_side = "def"
    elif off_p and def_p:
        chosen_side = "off" if off_p["whole"][0] >= def_p["whole"][0] else "def"
    elif off_p:
        chosen_side = "off"
    elif def_p:
        chosen_side = "def"
    else:
        raise HTTPException(404, "Player not found.")

    player = off_p if chosen_side == "off" else def_p
    logs = games[chosen_side].get(player_id, {"whole": [], "comp": []})
    team_obj = season["teams"].get(player["team"], {})
    out = {
        "side": chosen_side,
        "has_other_side": bool(off_p and def_p),
        "player": player,
        "off_cols": games["off_cols"],
        "def_cols": games["def_cols"],
        "whole": logs.get("whole", []),
        "comp": logs.get("comp", []),
        "team_by_week": team_obj.get("by_week", []),
    }
    return Response(json.dumps(out, separators=(",", ":")), media_type="application/json", headers={"Cache-Control": "public, max-age=300"})


@router.get("/efficiency/style.css")
def style_css():
    if _STATE["style"] is None:
        raise HTTPException(503, "Efficiency stylesheet is unavailable right now.")
    return Response(_STATE["style"], media_type="text/css", headers={"Cache-Control": "public, max-age=300"})


@router.get("/efficiency/app.js")
def app_js():
    if _STATE["app"] is None:
        raise HTTPException(503, "Efficiency script is unavailable right now.")
    return Response(_STATE["app"], media_type="application/javascript", headers={"Cache-Control": "public, max-age=300"})


@router.get("/efficiency", response_class=HTMLResponse)
def efficiency_page():
    if _STATE["page"] is None:
        raise HTTPException(503, "Efficiency page is unavailable right now.")
    return HTMLResponse(_STATE["page"], headers={"Cache-Control": "no-cache"})


APP = {
    "slug": "efficiency",
    "name": "Efficiency",
    "category": "NFL",
    "url": "/efficiency",
    "summary": "2026 season and every-game EPA, success rate, and skill-position splits for all 32 teams and every player.",
    "pill": "All 32 teams",
    "cta": "Open Efficiency",
    "nav": True,
    "order": 15,
    "hosts": [],
    "router": router,
}
