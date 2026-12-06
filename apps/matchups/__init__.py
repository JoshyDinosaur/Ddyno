"""Standalone app: NFL Matchups (/matchups, /api/matchups).

All heavy modelling happens offline in pipeline/matchups/ and lands in data/matchups.json.
The page (page.html) fetches that JSON once and does the light arithmetic in the browser using calc.js.
Front end lives in page.html, style.css, app.js and calc.js; the model owner maintains data/matchups.json and calc.js.
"""
from __future__ import annotations

import json
from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse, Response

HERE = Path(__file__).resolve().parent
router = APIRouter()

_DATA_PATH = HERE / "data" / "matchups.json"
_CALC_PATH = HERE / "calc.js"
_PAGE_PATH = HERE / "page.html"
_STYLE_PATH = HERE / "style.css"
_APP_PATH = HERE / "app.js"

# Read once at import. A bad file should degrade this app only, never the whole site.
_STATE: dict = {"data": None, "page": None, "calc": None, "style": None, "app": None, "error": None}
try:
    _STATE["data"] = _DATA_PATH.read_bytes()
    json.loads(_STATE["data"])                      # validate
    _STATE["page"] = _PAGE_PATH.read_text(encoding="utf-8")
    _STATE["calc"] = _CALC_PATH.read_bytes()
    _STATE["style"] = _STYLE_PATH.read_bytes()
    _STATE["app"] = _APP_PATH.read_bytes()
except Exception as e:                              # noqa: BLE001
    _STATE["error"] = repr(e)
    print("matchups app failed to load:", _STATE["error"])


@router.get("/api/matchups")
def api_matchups():
    """Ratings, zone grids, scheme, QBs, players and this week's slate for all 32 teams."""
    if _STATE["data"] is None:
        raise HTTPException(503, "Matchup data is unavailable right now.")
    return Response(_STATE["data"], media_type="application/json", headers={"Cache-Control": "public, max-age=300"})


@router.get("/matchups/calc.js")
def calc_js():
    if _STATE["calc"] is None:
        raise HTTPException(503, "Matchup calculator is unavailable right now.")
    return Response(_STATE["calc"], media_type="application/javascript", headers={"Cache-Control": "public, max-age=300"})


@router.get("/matchups/style.css")
def style_css():
    if _STATE["style"] is None:
        raise HTTPException(503, "Matchup stylesheet is unavailable right now.")
    return Response(_STATE["style"], media_type="text/css", headers={"Cache-Control": "public, max-age=300"})


@router.get("/matchups/app.js")
def app_js():
    if _STATE["app"] is None:
        raise HTTPException(503, "Matchup script is unavailable right now.")
    return Response(_STATE["app"], media_type="application/javascript", headers={"Cache-Control": "public, max-age=300"})


@router.get("/matchups", response_class=HTMLResponse)
def matchups_page():
    if _STATE["page"] is None:
        raise HTTPException(503, "Matchups page is unavailable right now.")
    return _STATE["page"]


APP = {
    "slug": "matchups",
    "name": "Matchups",
    "category": "NFL",
    "url": "/matchups",
    "summary": "Pick any two teams: opponent-adjusted unit ratings, pass-zone and run-gap maps, and a blended prediction.",
    "pill": "32 teams",
    "cta": "Open Matchups",
    "nav": True,
    "order": 20,
    "hosts": [],
    "router": router,
}
