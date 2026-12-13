"""Export 2026 season and every-game NFL efficiency stats for teams and all offensive & defensive players.

Outputs two compact JSON files into apps/efficiency/data/:
  - efficiency_season.json: meta, games lookup, 32-team season + weekly splits, season player totals (whole & comp)
  - efficiency_games.json: every-game efficiency logs per player (whole & comp) for drill-down & week filtering

Run standalone or weekly after refreshing nflverse data:
  python pipeline/efficiency/export_efficiency.py
"""
from __future__ import annotations

import datetime
import json
import os
import ssl
import sys
import time
import urllib.request
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
WORK = Path(os.environ.get("EFFICIENCY_WORK", HERE / "work"))
DEFAULT_NFL_DATA = ROOT / "pipeline" / "matchups" / "work" / "nfl_data"
DATA = Path(os.environ.get("NFL_DATA", DEFAULT_NFL_DATA if DEFAULT_NFL_DATA.exists() else WORK / "nfl_data"))
OUT = Path(os.environ.get("EFFICIENCY_OUT", ROOT / "apps" / "efficiency" / "data"))
SEASON = int(os.environ.get("SEASON", 2026))

DATA.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)

PBP_URL = f"https://github.com/nflverse/nflverse-data/releases/download/pbp/play_by_play_{SEASON}.csv.gz"
ROSTER_URL = f"https://github.com/nflverse/nflverse-data/releases/download/rosters/roster_{SEASON}.csv"
GAMES_URL = "https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv"

TEAM_FIX = {"OAK": "LV", "SD": "LAC", "STL": "LA", "LAR": "LA"}

NAMES = {
    "ARI": "Arizona Cardinals", "ATL": "Atlanta Falcons", "BAL": "Baltimore Ravens", "BUF": "Buffalo Bills",
    "CAR": "Carolina Panthers", "CHI": "Chicago Bears", "CIN": "Cincinnati Bengals", "CLE": "Cleveland Browns",
    "DAL": "Dallas Cowboys", "DEN": "Denver Broncos", "DET": "Detroit Lions", "GB": "Green Bay Packers",
    "HOU": "Houston Texans", "IND": "Indianapolis Colts", "JAX": "Jacksonville Jaguars", "KC": "Kansas City Chiefs",
    "LA": "Los Angeles Rams", "LAC": "Los Angeles Chargers", "LV": "Las Vegas Raiders", "MIA": "Miami Dolphins",
    "MIN": "Minnesota Vikings", "NE": "New England Patriots", "NO": "New Orleans Saints", "NYG": "New York Giants",
    "NYJ": "New York Jets", "PHI": "Philadelphia Eagles", "PIT": "Pittsburgh Steelers", "SEA": "Seattle Seahawks",
    "SF": "San Francisco 49ers", "TB": "Tampa Bay Buccaneers", "TEN": "Tennessee Titans", "WAS": "Washington Commanders",
}
COLORS = {
    "ARI": "#97233F", "ATL": "#A71930", "BAL": "#7B5FC7", "BUF": "#2F6FD0", "CAR": "#0085CA", "CHI": "#E8743B",
    "CIN": "#FB4F14", "CLE": "#FF6A13", "DAL": "#4A7FC1", "DEN": "#FB4F14", "DET": "#0076B6", "GB": "#3FA66B",
    "HOU": "#C8374F", "IND": "#3E7CC9", "JAX": "#00A6B8", "KC": "#E31837", "LA": "#3A78D4", "LAC": "#0080C6",
    "LV": "#A5ACAF", "MIA": "#00A7B5", "MIN": "#8F5DC8", "NE": "#3B6FB5", "NO": "#D3BC8D", "NYG": "#3F6DD1",
    "NYJ": "#2E9B6E", "PHI": "#2A9D78", "PIT": "#FFB612", "SEA": "#69BE28", "SF": "#D1253B", "TB": "#D50A0A",
    "TEN": "#4B92DB", "WAS": "#C4313F",
}

OFF_COLS = [
    "plays", "total_epa", "epa_play", "succ", "db", "epa_db", "rushes", "epa_rush",
    "targets", "rec", "epa_tgt", "epa_catch", "yards", "tds", "first_downs", "expl",
    "cpoe", "adot", "yac",
]
DEF_COLS = [
    "plays", "total_epa", "epa_play", "stop_rate", "pass_plays", "epa_pass",
    "run_plays", "epa_run", "tackles", "sacks", "qb_hits", "tfl", "pbu", "ints",
    "ff", "disruptions",
]
TEAM_OFF_COLS = [
    "plays", "total_epa", "epa_play", "db", "epa_db", "rushes", "epa_rush",
    "succ", "expl", "first_down", "cpoe", "pass_rate",
]
TEAM_DEF_COLS = [
    "plays", "total_epa", "epa_play", "db", "epa_db", "rushes", "epa_rush",
    "succ", "stop_rate", "expl", "sack_hit_rate", "takeaways",
]


def _ssl_context():
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        ctx = ssl.create_default_context()
        return ctx


def fetch_file(url: str, dest: Path, max_age_hours: float = 4.0) -> Path:
    if dest.exists() and (os.environ.get("OFFLINE_CACHE") == "1" or (time.time() - dest.stat().st_mtime) < max_age_hours * 3600):
        return dest
    ctx = _ssl_context()
    for i in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "ddyno-efficiency/1.0"})
            try:
                resp = urllib.request.urlopen(req, timeout=120, context=ctx)
            except ssl.SSLError:
                # Local macOS Python frameworks sometimes lack system root store; fallback keeps CI strict.
                unverified = ssl.create_default_context()
                unverified.check_hostname = False
                unverified.verify_mode = ssl.CERT_NONE
                resp = urllib.request.urlopen(req, timeout=120, context=unverified)
            with resp, open(str(dest) + ".part", "wb") as f:
                while chunk := resp.read(1 << 20):
                    f.write(chunk)
            os.replace(str(dest) + ".part", dest)
            print(f"fetched {dest.name} ({dest.stat().st_size // 1024} KB)", file=sys.stderr)
            return dest
        except Exception as e:
            print(f"retry {dest.name}: {e}", file=sys.stderr)
            time.sleep(2 * (i + 1))
    if dest.exists():
        return dest
    raise SystemExit(f"Could not download {url}")


def norm_off_pos(raw_pos: str | None, fallback: str) -> str:
    p = (raw_pos or "").strip().upper()
    if p in ("QB",):
        return "QB"
    if p in ("RB", "FB", "HB"):
        return "RB"
    if p in ("WR",):
        return "WR"
    if p in ("TE",):
        return "TE"
    return fallback


def norm_def_group(raw_pos: str | None, ngs_pos: str | None = None) -> str:
    p = (raw_pos or "").strip().upper()
    ngs = (ngs_pos or "").strip().upper()
    if p in ("DE", "DT", "NT", "DL", "EDGE") or (p in ("OLB", "LB", "") and ngs == "EDGE"):
        return "DL/EDGE"
    if p in ("LB", "ILB", "MLB", "OLB"):
        return "LB"
    if p in ("CB",) or (p in ("DB", "") and ngs in ("CB", "SLOT_CB")):
        return "CB"
    if p in ("S", "FS", "SS", "SAF", "DB") or ngs == "SAFETY":
        return "S"
    return "ST/OFF"


def r_or_none(num: float, den: int, ndigits: int = 3):
    if den <= 0 or not np.isfinite(num):
        return None
    return round(float(num / den), ndigits)


def build():
    pbp_path = fetch_file(PBP_URL, DATA / f"play_by_play_{SEASON}.csv.gz")
    roster_path = fetch_file(ROSTER_URL, DATA / f"roster_{SEASON}.csv")
    games_path = fetch_file(GAMES_URL, DATA / "games.csv")

    # 1. Roster lookup
    roster = pd.read_csv(roster_path, low_memory=False)
    roster_by_id: dict[str, dict] = {}
    roster_by_name: dict[tuple[str, str], dict] = {}
    for _, r in roster.iterrows():
        gid = str(r.get("gsis_id") or "").strip()
        full = str(r.get("full_name") or "").strip()
        dpos = str(r.get("depth_chart_position") or "").strip().upper()
        bpos = str(r.get("position") or "").strip().upper()
        ngs = str(r.get("ngs_position") or "").strip().upper()
        pos = dpos if (dpos and dpos != "NAN") else bpos
        if pos == "NAN":
            pos = ""
        team = TEAM_FIX.get(str(r.get("team") or "").strip(), str(r.get("team") or "").strip())
        raw_num = str(r.get("jersey_number") or "").strip()
        num = raw_num.split(".", 1)[0] if raw_num and raw_num != "NA" else ""
        if not num.isdigit():
            num = ""
        info = {"full": full, "pos": pos, "ngs": ("" if ngs == "NAN" else ngs), "num": num, "team": team}
        if gid and gid != "nan":
            roster_by_id[gid] = info
        if full and full != "nan":
            roster_by_name[(full.lower(), team)] = info
            roster_by_name.setdefault((full.lower(), ""), info)

    # 2. Games lookup (scores & metadata)
    games_df = pd.read_csv(games_path, low_memory=False)
    for col in ("home_team", "away_team"):
        games_df[col] = games_df[col].replace(TEAM_FIX)
    games_26 = games_df[(games_df.season == SEASON) & (games_df.game_type == "REG")].copy()
    games_meta: dict[str, dict] = {}
    for _, g in games_26.iterrows():
        if pd.isna(g.away_score) or pd.isna(g.home_score):
            continue
        games_meta[str(g.game_id)] = {
            "w": int(g.week),
            "day": str(g.gameday),
            "away": str(g.away_team),
            "home": str(g.home_team),
            "away_score": int(g.away_score),
            "home_score": int(g.home_score),
        }

    # 3. Load 2026 regular season PBP
    want_cols = {
        "game_id", "season", "week", "season_type", "posteam", "defteam", "home_team", "away_team",
        "play_type", "epa", "wp", "qb_dropback", "pass_attempt", "rush_attempt", "sack", "qb_hit",
        "qb_scramble", "success", "air_yards", "yards_gained", "yards_after_catch", "complete_pass",
        "cpoe", "first_down", "touchdown", "pass_touchdown", "rush_touchdown", "interception",
        "fumble_lost", "fumble_forced", "tackled_for_loss", "two_point_attempt", "qb_kneel", "qb_spike",
        "passer_player_id", "passer_player_name", "rusher_player_id", "rusher_player_name",
        "receiver_player_id", "receiver_player_name",
        "solo_tackle_1_player_id", "solo_tackle_1_player_name",
        "solo_tackle_2_player_id", "solo_tackle_2_player_name",
        "assist_tackle_1_player_id", "assist_tackle_1_player_name",
        "assist_tackle_2_player_id", "assist_tackle_2_player_name",
        "assist_tackle_3_player_id", "assist_tackle_3_player_name",
        "assist_tackle_4_player_id", "assist_tackle_4_player_name",
        "tackle_with_assist_1_player_id", "tackle_with_assist_1_player_name",
        "tackle_with_assist_2_player_id", "tackle_with_assist_2_player_name",
        "sack_player_id", "sack_player_name",
        "half_sack_1_player_id", "half_sack_1_player_name",
        "half_sack_2_player_id", "half_sack_2_player_name",
        "qb_hit_1_player_id", "qb_hit_1_player_name",
        "qb_hit_2_player_id", "qb_hit_2_player_name",
        "tackle_for_loss_1_player_id", "tackle_for_loss_1_player_name",
        "tackle_for_loss_2_player_id", "tackle_for_loss_2_player_name",
        "pass_defense_1_player_id", "pass_defense_1_player_name",
        "pass_defense_2_player_id", "pass_defense_2_player_name",
        "interception_player_id", "interception_player_name",
        "forced_fumble_player_1_player_id", "forced_fumble_player_1_player_name",
        "forced_fumble_player_2_player_id", "forced_fumble_player_2_player_name",
        "fumble_recovery_1_player_id", "fumble_recovery_1_player_name", "fumble_recovery_1_team",
        "fumble_recovery_2_player_id", "fumble_recovery_2_player_name", "fumble_recovery_2_team",
        "safety_player_id", "safety_player_name",
    }
    df = pd.read_csv(pbp_path, usecols=lambda c: c in want_cols, low_memory=False)
    df = df[(df.season_type == "REG") & df.posteam.notna() & df.defteam.notna()].copy()
    for col in ("posteam", "defteam", "home_team", "away_team", "fumble_recovery_1_team", "fumble_recovery_2_team"):
        if col in df.columns:
            df[col] = df[col].replace(TEAM_FIX)

    df["two_point_attempt"] = df["two_point_attempt"].fillna(0)
    df = df[
        df.play_type.isin(["pass", "run"])
        & df.epa.notna()
        & (df.two_point_attempt == 0)
        & (df.qb_kneel.fillna(0) == 0)
        & (df.qb_spike.fillna(0) == 0)
    ].copy().reset_index(drop=True)

    df["is_db"] = (df.qb_dropback.fillna(0) == 1).astype(int)
    df["is_rush"] = (df.rush_attempt.fillna(0) == 1).astype(int)
    df["is_pass_att"] = (df.pass_attempt.fillna(0) == 1).astype(int)
    df["is_comp"] = (df.complete_pass.fillna(0) == 1).astype(int)
    df["is_sack"] = (df.sack.fillna(0) == 1).astype(int)
    df["is_hurry"] = ((df.sack.fillna(0) == 1) | (df.qb_hit.fillna(0) == 1)).astype(int)
    df["is_succ"] = (df.success.fillna(0) == 1).astype(int)
    df["is_fd"] = (df.first_down.fillna(0) == 1).astype(int)
    df["is_expl"] = (
        ((df.is_pass_att == 1) & (df.is_comp == 1) & (df.yards_gained.fillna(0) >= 20))
        | ((df.is_rush == 1) & (df.yards_gained.fillna(0) >= 10))
    ).astype(int)
    df["is_takeaway"] = ((df.interception.fillna(0) == 1) | (df.fumble_lost.fillna(0) == 1)).astype(int)
    df["competitive"] = df.wp.between(0.05, 0.95).fillna(False)

    through_week = int(df.week.max())
    teams_sorted = sorted(NAMES.keys())

    # 4. Aggregate 32 Teams (season + by_week for whole & comp)
    def agg_team_slice(sub: pd.DataFrame, side_col: str, is_def: bool):
        if len(sub) == 0:
            return [0, 0.0, None, 0, None, 0, None, None, None, None, None, None]
        n = int(len(sub))
        tot = float(sub.epa.sum())
        db = sub[sub.is_db == 1]
        ru = sub[sub.is_rush == 1]
        succ = float(sub.is_succ.mean())
        expl = float(sub.is_expl.mean())
        if not is_def:
            cpoe_s = sub.loc[(sub.is_pass_att == 1) & sub.cpoe.notna(), "cpoe"]
            return [
                n,
                round(tot, 2),
                round(tot / n, 3),
                int(len(db)),
                r_or_none(float(db.epa.sum()), len(db)),
                int(len(ru)),
                r_or_none(float(ru.epa.sum()), len(ru)),
                round(succ, 3),
                round(expl, 3),
                round(float(sub.is_fd.mean()), 3),
                round(float(cpoe_s.mean()), 1) if len(cpoe_s) else None,
                round(len(db) / n, 3),
            ]
        else:
            hurry = float(db.is_hurry.mean()) if len(db) else None
            return [
                n,
                round(tot, 2),
                round(tot / n, 3),
                int(len(db)),
                r_or_none(float(db.epa.sum()), len(db)),
                int(len(ru)),
                r_or_none(float(ru.epa.sum()), len(ru)),
                round(succ, 3),
                round(1.0 - succ, 3),
                round(expl, 3),
                round(hurry, 3) if hurry is not None else None,
                int(sub.is_takeaway.sum()),
            ]

    teams_out = {}
    for tm in teams_sorted:
        tm_off = df[df.posteam == tm]
        tm_def = df[df.defteam == tm]
        tm_off_c = tm_off[tm_off.competitive]
        tm_def_c = tm_def[tm_def.competitive]

        # All games played by this team
        tm_games = sorted(set(tm_off.game_id.unique()) | set(tm_def.game_id.unique()),
                          key=lambda g: (int(games_meta.get(g, {}).get("w", 0)), g))
        by_week = []
        for gid in tm_games:
            gm = games_meta.get(gid)
            go = tm_off[tm_off.game_id == gid]
            gd = tm_def[tm_def.game_id == gid]
            goc = go[go.competitive]
            gdc = gd[gd.competitive]
            w = int(go.week.iloc[0]) if len(go) else int(gd.week.iloc[0])
            home = bool((go.home_team.iloc[0] if len(go) else gd.home_team.iloc[0]) == tm)
            opp = str(go.defteam.iloc[0] if len(go) else gd.posteam.iloc[0])
            pts_for = (gm["home_score"] if home else gm["away_score"]) if gm else None
            pts_ag = (gm["away_score"] if home else gm["home_score"]) if gm else None
            by_week.append({
                "w": w,
                "gid": gid,
                "opp": opp,
                "home": home,
                "pf": pts_for,
                "pa": pts_ag,
                "whole": {
                    "off": agg_team_slice(go, "posteam", False),
                    "def": agg_team_slice(gd, "defteam", True),
                },
                "comp": {
                    "off": agg_team_slice(goc, "posteam", False),
                    "def": agg_team_slice(gdc, "defteam", True),
                },
            })

        teams_out[tm] = {
            "name": NAMES[tm],
            "color": COLORS[tm],
            "gp": len(tm_games),
            "whole": {
                "off": agg_team_slice(tm_off, "posteam", False),
                "def": agg_team_slice(tm_def, "defteam", True),
            },
            "comp": {
                "off": agg_team_slice(tm_off_c, "posteam", False),
                "def": agg_team_slice(tm_def_c, "defteam", True),
            },
            "by_week": by_week,
        }

    # 5. Aggregate Offensive & Defensive Players (Season + Every-Game)
    # Build lightweight numpy arrays for fast iteration over ~30k plays
    n_plays = len(df)
    gids_arr = df.game_id.astype(str).values
    weeks_arr = df.week.astype(int).values
    pos_team_arr = df.posteam.astype(str).values
    def_team_arr = df.defteam.astype(str).values
    home_team_arr = df.home_team.astype(str).values
    epa_arr = df.epa.astype(float).values
    succ_arr = df.is_succ.values
    fd_arr = df.is_fd.values
    expl_arr = df.is_expl.values
    db_arr = df.is_db.values
    rush_arr = df.is_rush.values
    pass_att_arr = df.is_pass_att.values
    comp_arr = df.is_comp.values
    sack_arr = df.is_sack.values
    scramble_arr = df.qb_scramble.fillna(0).astype(int).values
    yds_arr = df.yards_gained.fillna(0).astype(float).values
    pass_td_arr = df.pass_touchdown.fillna(0).astype(int).values
    rush_td_arr = df.rush_touchdown.fillna(0).astype(int).values
    air_arr = df.air_yards.values
    yac_arr = df.yards_after_catch.values
    cpoe_arr = df.cpoe.values
    comp_scope_arr = df.competitive.values

    def make_off_acc():
        return {
            "plays": 0, "epa": 0.0, "succ": 0, "db": 0, "db_epa": 0.0,
            "rushes": 0, "rush_epa": 0.0, "targets": 0, "rec": 0,
            "tgt_epa": 0.0, "catch_epa": 0.0, "pass_yds": 0.0, "rush_yds": 0.0, "rec_yds": 0.0, "tds": 0,
            "fd": 0, "expl": 0, "cpoe_sum": 0.0, "cpoe_n": 0,
            "adot_sum": 0.0, "adot_n": 0, "yac_sum": 0.0, "yac_n": 0,
        }

    def pos_yards(a: dict, grp: str) -> float:
        if grp == "QB":
            return a["pass_yds"] + a["rush_yds"]
        return a["rush_yds"] + a["rec_yds"]

    def pack_off(a: dict, grp: str = "WR") -> list:
        p = a["plays"]
        return [
            p,
            round(a["epa"], 2),
            r_or_none(a["epa"], p),
            r_or_none(a["succ"], p),
            a["db"],
            r_or_none(a["db_epa"], a["db"]),
            a["rushes"],
            r_or_none(a["rush_epa"], a["rushes"]),
            a["targets"],
            a["rec"],
            r_or_none(a["tgt_epa"], a["targets"]),
            r_or_none(a["catch_epa"], a["rec"]),
            int(round(pos_yards(a, grp))),
            int(a["tds"]),
            int(a["fd"]),
            r_or_none(a["expl"], p),
            round(a["cpoe_sum"] / a["cpoe_n"], 1) if a["cpoe_n"] else None,
            round(a["adot_sum"] / a["adot_n"], 1) if a["adot_n"] else None,
            round(a["yac_sum"] / a["yac_n"], 1) if a["yac_n"] else None,
        ]

    def make_def_acc():
        return {
            "plays": 0, "epa": 0.0, "stops": 0, "pass_plays": 0, "pass_epa": 0.0,
            "run_plays": 0, "run_epa": 0.0, "tackles": 0, "sacks": 0.0,
            "qb_hits": 0, "tfl": 0, "pbu": 0, "ints": 0, "ff": 0,
        }

    def pack_def(a: dict) -> list:
        p = a["plays"]
        dis = a["sacks"] + a["qb_hits"] + a["tfl"] + a["pbu"] + a["ints"] + a["ff"]
        return [
            p,
            round(a["epa"], 2),
            r_or_none(a["epa"], p),
            r_or_none(a["stops"], p),
            a["pass_plays"],
            r_or_none(a["pass_epa"], a["pass_plays"]),
            a["run_plays"],
            r_or_none(a["run_epa"], a["run_plays"]),
            int(a["tackles"]),
            round(a["sacks"], 1),
            int(a["qb_hits"]),
            int(a["tfl"]),
            int(a["pbu"]),
            int(a["ints"]),
            int(a["ff"]),
            round(dis, 1),
        ]

    off_meta: dict[str, dict] = {}
    off_season = {sc: defaultdict(make_off_acc) for sc in ("whole", "comp")}
    off_games = {sc: defaultdict(dict) for sc in ("whole", "comp")}  # pid -> {gid -> (w, tm, opp, home, acc)}

    def_meta: dict[str, dict] = {}
    def_season = {sc: defaultdict(make_def_acc) for sc in ("whole", "comp")}
    def_games = {sc: defaultdict(dict) for sc in ("whole", "comp")}

    def touch_player_meta(store: dict, pid: str, short_name: str, team: str, fallback_pos: str, is_def: bool):
        info = roster_by_id.get(pid)
        if not info and short_name:
            info = roster_by_name.get((short_name.lower(), team)) or roster_by_name.get((short_name.lower(), ""))
        if pid not in store:
            raw_pos = (info["pos"] if info and info["pos"] else fallback_pos)
            ngs_pos = info.get("ngs", "") if info else ""
            grp = norm_def_group(raw_pos, ngs_pos) if is_def else norm_off_pos(raw_pos, fallback_pos)
            store[pid] = {
                "id": pid,
                "name": info["full"] if info and info["full"] else (short_name or pid),
                "short": short_name or (info["full"] if info else pid),
                "pos": raw_pos if raw_pos else grp,
                "grp": grp,
                "num": info["num"] if info else "",
                "team": team,
                "role_counts": defaultdict(int),
            }
        else:
            store[pid]["team"] = team
            if short_name and store[pid]["short"] == pid:
                store[pid]["short"] = short_name

    # Pre-extract offensive ID/name arrays
    passer_id = df.passer_player_id.values
    passer_nm = df.passer_player_name.values
    rusher_id = df.rusher_player_id.values
    rusher_nm = df.rusher_player_name.values
    rec_id = df.receiver_player_id.values
    rec_nm = df.receiver_player_name.values

    # Defensive column groups
    tackle_cols = [
        ("solo_tackle_1_player_id", "solo_tackle_1_player_name"),
        ("solo_tackle_2_player_id", "solo_tackle_2_player_name"),
        ("assist_tackle_1_player_id", "assist_tackle_1_player_name"),
        ("assist_tackle_2_player_id", "assist_tackle_2_player_name"),
        ("assist_tackle_3_player_id", "assist_tackle_3_player_name"),
        ("assist_tackle_4_player_id", "assist_tackle_4_player_name"),
        ("tackle_with_assist_1_player_id", "tackle_with_assist_1_player_name"),
        ("tackle_with_assist_2_player_id", "tackle_with_assist_2_player_name"),
    ]
    sack_cols = [
        ("sack_player_id", "sack_player_name", 1.0),
        ("half_sack_1_player_id", "half_sack_1_player_name", 0.5),
        ("half_sack_2_player_id", "half_sack_2_player_name", 0.5),
    ]
    hit_cols = [("qb_hit_1_player_id", "qb_hit_1_player_name"), ("qb_hit_2_player_id", "qb_hit_2_player_name")]
    tfl_cols = [("tackle_for_loss_1_player_id", "tackle_for_loss_1_player_name"), ("tackle_for_loss_2_player_id", "tackle_for_loss_2_player_name")]
    pbu_cols = [("pass_defense_1_player_id", "pass_defense_1_player_name"), ("pass_defense_2_player_id", "pass_defense_2_player_name")]
    int_cols = [("interception_player_id", "interception_player_name")]
    ff_cols = [("forced_fumble_player_1_player_id", "forced_fumble_player_1_player_name"), ("forced_fumble_player_2_player_id", "forced_fumble_player_2_player_name")]
    fr_cols = [
        ("fumble_recovery_1_player_id", "fumble_recovery_1_player_name", "fumble_recovery_1_team"),
        ("fumble_recovery_2_player_id", "fumble_recovery_2_player_name", "fumble_recovery_2_team"),
    ]
    saf_cols = [("safety_player_id", "safety_player_name")]

    def col_arrs(pairs):
        out = []
        for item in pairs:
            idc = item[0]
            nmc = item[1]
            if idc in df.columns and nmc in df.columns:
                out.append((df[idc].values, df[nmc].values) + tuple(item[2:]))
        return out

    tackle_arrs = col_arrs(tackle_cols)
    sack_arrs = col_arrs(sack_cols)
    hit_arrs = col_arrs(hit_cols)
    tfl_arrs = col_arrs(tfl_cols)
    pbu_arrs = col_arrs(pbu_cols)
    int_arrs = col_arrs(int_cols)
    ff_arrs = col_arrs(ff_cols)
    saf_arrs = col_arrs(saf_cols)
    fr_arrs = [
        (df[idc].values, df[nmc].values, df[tmc].values)
        for idc, nmc, tmc in fr_cols
        if idc in df.columns and nmc in df.columns and tmc in df.columns
    ]

    def valid_id(v) -> str | None:
        if v is None or (isinstance(v, float) and np.isnan(v)):
            return None
        s = str(v).strip()
        return None if (not s or s == "nan" or s == "None") else s

    def clean_nm(v) -> str:
        if v is None or (isinstance(v, float) and np.isnan(v)):
            return ""
        s = str(v).strip()
        return "" if s in ("nan", "None") else s

    for i in range(n_plays):
        gid = gids_arr[i]
        wk = int(weeks_arr[i])
        ptm = pos_team_arr[i]
        dtm = def_team_arr[i]
        htm = home_team_arr[i]
        epa = float(epa_arr[i])
        succ = int(succ_arr[i])
        fd = int(fd_arr[i])
        expl = int(expl_arr[i])
        is_db = int(db_arr[i])
        is_rush = int(rush_arr[i])
        is_pa = int(pass_att_arr[i])
        is_cp = int(comp_arr[i])
        is_sk = int(sack_arr[i])
        is_scr = int(scramble_arr[i])
        yds = float(yds_arr[i])
        ptd = int(pass_td_arr[i])
        rtd = int(rush_td_arr[i])
        air = air_arr[i]
        yac = yac_arr[i]
        cpoe = cpoe_arr[i]
        scopes = ("whole", "comp") if comp_scope_arr[i] else ("whole",)

        # ---- Offense player attribution ----
        pid_p = valid_id(passer_id[i])
        pid_r = valid_id(rusher_id[i])
        pid_c = valid_id(rec_id[i])

        # Roles per unique offensive player on this play
        off_roles: dict[str, dict] = {}
        if pid_p and (is_db == 1 or is_pa == 1):
            touch_player_meta(off_meta, pid_p, clean_nm(passer_nm[i]), ptm, "QB", False)
            off_meta[pid_p]["role_counts"]["QB"] += 1
            r_entry = off_roles.setdefault(pid_p, {"db": 0, "rush": 0, "tgt": 0, "rec": 0, "pass_yds": 0.0, "rush_yds": 0.0, "rec_yds": 0.0, "td": 0, "cpoe": None, "adot": None, "yac": None})
            r_entry["db"] = 1
            if is_cp == 1:
                r_entry["pass_yds"] += yds
            if ptd == 1:
                r_entry["td"] = 1
            if is_pa == 1 and cpoe is not None and not np.isnan(cpoe):
                r_entry["cpoe"] = float(cpoe)

        if pid_r and is_rush == 1:
            fb = "QB" if is_scr == 1 else "RB"
            touch_player_meta(off_meta, pid_r, clean_nm(rusher_nm[i]), ptm, fb, False)
            off_meta[pid_r]["role_counts"][fb] += 1
            r_entry = off_roles.setdefault(pid_r, {"db": 0, "rush": 0, "tgt": 0, "rec": 0, "pass_yds": 0.0, "rush_yds": 0.0, "rec_yds": 0.0, "td": 0, "cpoe": None, "adot": None, "yac": None})
            if is_scr == 1:
                r_entry["db"] = 1
            r_entry["rush"] = 1
            r_entry["rush_yds"] += yds
            if rtd == 1:
                r_entry["td"] = 1

        if pid_c and is_pa == 1:
            touch_player_meta(off_meta, pid_c, clean_nm(rec_nm[i]), ptm, "WR", False)
            off_meta[pid_c]["role_counts"]["WR"] += 1
            r_entry = off_roles.setdefault(pid_c, {"db": 0, "rush": 0, "tgt": 0, "rec": 0, "pass_yds": 0.0, "rush_yds": 0.0, "rec_yds": 0.0, "td": 0, "cpoe": None, "adot": None, "yac": None})
            r_entry["tgt"] = 1
            if air is not None and not np.isnan(air):
                r_entry["adot"] = float(air)
            if is_cp == 1:
                r_entry["rec"] = 1
                r_entry["rec_yds"] += yds
                if ptd == 1:
                    r_entry["td"] = 1
                if yac is not None and not np.isnan(yac):
                    r_entry["yac"] = float(yac)

        if off_roles:
            is_home_off = ptm == htm
            for pid, role in off_roles.items():
                for sc in scopes:
                    for target in (
                        off_season[sc][pid],
                        off_games[sc][pid].setdefault(gid, [wk, ptm, dtm, is_home_off, make_off_acc()])[4],
                    ):
                        target["plays"] += 1
                        target["epa"] += epa
                        target["succ"] += succ
                        target["fd"] += fd
                        target["expl"] += expl
                        target["pass_yds"] += role["pass_yds"]
                        target["rush_yds"] += role["rush_yds"]
                        target["rec_yds"] += role["rec_yds"]
                        target["tds"] += role["td"]
                        if role["db"]:
                            target["db"] += 1
                            target["db_epa"] += epa
                        if role["rush"]:
                            target["rushes"] += 1
                            target["rush_epa"] += epa
                        if role["tgt"]:
                            target["targets"] += 1
                            target["tgt_epa"] += epa
                        if role["rec"]:
                            target["rec"] += 1
                            target["catch_epa"] += epa
                        if role["cpoe"] is not None:
                            target["cpoe_sum"] += role["cpoe"]
                            target["cpoe_n"] += 1
                        if role["adot"] is not None:
                            target["adot_sum"] += role["adot"]
                            target["adot_n"] += 1
                        if role["yac"] is not None:
                            target["yac_sum"] += role["yac"]
                            target["yac_n"] += 1

        # ---- Defense player attribution (honest involved-play EPA) ----
        def_roles: dict[str, dict] = {}
        def get_d(pid: str, nm: str):
            touch_player_meta(def_meta, pid, nm, dtm, "LB", True)
            return def_roles.setdefault(pid, {"tkl": 0, "sack": 0.0, "hit": 0, "tfl": 0, "pbu": 0, "int": 0, "ff": 0})

        for id_a, nm_a in tackle_arrs:
            pid = valid_id(id_a[i])
            if pid:
                get_d(pid, clean_nm(nm_a[i]))["tkl"] = 1
        for id_a, nm_a, wt in sack_arrs:
            pid = valid_id(id_a[i])
            if pid:
                get_d(pid, clean_nm(nm_a[i]))["sack"] += wt
        for id_a, nm_a in hit_arrs:
            pid = valid_id(id_a[i])
            if pid:
                get_d(pid, clean_nm(nm_a[i]))["hit"] = 1
        for id_a, nm_a in tfl_arrs:
            pid = valid_id(id_a[i])
            if pid:
                get_d(pid, clean_nm(nm_a[i]))["tfl"] = 1
        for id_a, nm_a in pbu_arrs:
            pid = valid_id(id_a[i])
            if pid:
                get_d(pid, clean_nm(nm_a[i]))["pbu"] = 1
        for id_a, nm_a in int_arrs:
            pid = valid_id(id_a[i])
            if pid:
                get_d(pid, clean_nm(nm_a[i]))["int"] = 1
        for id_a, nm_a in ff_arrs:
            pid = valid_id(id_a[i])
            if pid:
                get_d(pid, clean_nm(nm_a[i]))["ff"] = 1
        for id_a, nm_a in saf_arrs:
            pid = valid_id(id_a[i])
            if pid:
                get_d(pid, clean_nm(nm_a[i]))
        for id_a, nm_a, tm_a in fr_arrs:
            pid = valid_id(id_a[i])
            if pid and str(tm_a[i]) == dtm:
                get_d(pid, clean_nm(nm_a[i]))

        if def_roles:
            is_home_def = dtm == htm
            stop = 1 - succ
            is_pass_play = 1 if (is_db == 1 or is_pa == 1 or is_sk == 1) else 0
            is_run_play = 1 - is_pass_play
            for pid, role in def_roles.items():
                for sc in scopes:
                    for target in (
                        def_season[sc][pid],
                        def_games[sc][pid].setdefault(gid, [wk, dtm, ptm, is_home_def, make_def_acc()])[4],
                    ):
                        target["plays"] += 1
                        target["epa"] += epa
                        target["stops"] += stop
                        if is_pass_play:
                            target["pass_plays"] += 1
                            target["pass_epa"] += epa
                        else:
                            target["run_plays"] += 1
                            target["run_epa"] += epa
                        target["tackles"] += role["tkl"]
                        target["sacks"] += role["sack"]
                        target["qb_hits"] += role["hit"]
                        target["tfl"] += role["tfl"]
                        target["pbu"] += role["pbu"]
                        target["ints"] += role["int"]
                        target["ff"] += role["ff"]

    # 6. Build packed season & game payloads
    def pack_recency(g_list, is_def: bool):
        if not g_list:
            return None
        last3 = g_list[-3:]
        l3_plays = sum(v[4]["plays"] for _, v in last3)
        l3_epa_sum = sum(v[4]["epa"] for _, v in last3)
        l3_epa = r_or_none(l3_epa_sum, l3_plays)
        g_epas = [r_or_none(v[4]["epa"], v[4]["plays"], 2) for _, v in last3]
        if len(g_epas) >= 2 and g_epas[0] is not None and g_epas[-1] is not None:
            first_v = -g_epas[0] if is_def else g_epas[0]
            last_v = -g_epas[-1] if is_def else g_epas[-1]
            trend = round((last_v - first_v) / (len(g_epas) - 1), 3)
        else:
            trend = 0.0
        last_wk, _, last_opp, _, last_acc = g_list[-1][1]
        last_plays = int(last_acc["plays"])
        last_epa = r_or_none(last_acc["epa"], last_plays)
        return [l3_epa, int(l3_plays), trend, g_epas, last_epa, last_plays, int(last_wk), str(last_opp)]

    def pack_off_yds(g_list, grp: str):
        if not g_list:
            return None
        last3 = g_list[-3:]
        l3_sum = sum(pos_yards(v[4], grp) for _, v in last3)
        tot_sum = sum(pos_yards(v[4], grp) for _, v in g_list)
        last_wk, _, last_opp, _, last_acc = g_list[-1][1]
        # [l3_yds_pg, last_g_yds, yds_pg, gp, l3_g, last_wk, last_opp]
        return [
            round(l3_sum / len(last3), 1),
            int(round(pos_yards(last_acc, grp))),
            round(tot_sum / len(g_list), 1),
            len(g_list),
            len(last3),
            int(last_wk),
            str(last_opp),
        ]

    off_players_out = []
    off_games_out = {}
    for pid, meta in off_meta.items():
        w_acc = off_season["whole"][pid]
        if w_acc["plays"] == 0:
            continue
        # Ensure fallback pos group matches actual dominant play role if roster lacked pos
        if meta["grp"] not in ("QB", "RB", "WR", "TE") and meta["role_counts"]:
            meta["grp"] = max(meta["role_counts"], key=meta["role_counts"].get)
        grp = meta["grp"]
        c_acc = off_season["comp"].get(pid)
        g_whole = sorted(off_games["whole"][pid].items(), key=lambda kv: (kv[1][0], kv[0]))
        g_comp = sorted(off_games["comp"][pid].items(), key=lambda kv: (kv[1][0], kv[0]))
        off_players_out.append({
            "id": pid,
            "name": meta["name"],
            "short": meta["short"],
            "pos": meta["pos"],
            "grp": grp,
            "num": meta["num"],
            "team": meta["team"],
            "gp": len(g_whole),
            "whole": pack_off(w_acc, grp),
            "comp": pack_off(c_acc, grp) if c_acc and c_acc["plays"] > 0 else None,
            "rec_whole": pack_recency(g_whole, False),
            "rec_comp": pack_recency(g_comp, False),
            "yds_whole": pack_off_yds(g_whole, grp),
            "yds_comp": pack_off_yds(g_comp, grp),
        })
        off_games_out[pid] = {
            "whole": [[v[0], gid, v[1], v[2], v[3]] + pack_off(v[4], grp) for gid, v in g_whole],
            "comp": [[v[0], gid, v[1], v[2], v[3]] + pack_off(v[4], grp) for gid, v in g_comp],
        }
    off_players_out.sort(key=lambda p: (-p["whole"][0], -(p["whole"][1] or 0)))

    def_players_out = []
    def_games_out = {}
    for pid, meta in def_meta.items():
        w_acc = def_season["whole"][pid]
        if w_acc["plays"] == 0:
            continue
        c_acc = def_season["comp"].get(pid)
        g_whole = sorted(def_games["whole"][pid].items(), key=lambda kv: (kv[1][0], kv[0]))
        g_comp = sorted(def_games["comp"][pid].items(), key=lambda kv: (kv[1][0], kv[0]))
        def_players_out.append({
            "id": pid,
            "name": meta["name"],
            "short": meta["short"],
            "pos": meta["pos"],
            "grp": meta["grp"],
            "num": meta["num"],
            "team": meta["team"],
            "gp": len(g_whole),
            "whole": pack_def(w_acc),
            "comp": pack_def(c_acc) if c_acc and c_acc["plays"] > 0 else None,
            "rec_whole": pack_recency(g_whole, True),
            "rec_comp": pack_recency(g_comp, True),
        })
        def_games_out[pid] = {
            "whole": [[v[0], gid, v[1], v[2], v[3]] + pack_def(v[4]) for gid, v in g_whole],
            "comp": [[v[0], gid, v[1], v[2], v[3]] + pack_def(v[4]) for gid, v in g_comp],
        }
    def_players_out.sort(key=lambda p: (-p["whole"][0], p["whole"][1] or 0))

    season_payload = {
        "meta": {
            "season": SEASON,
            "through_week": through_week,
            "generated": str(datetime.date.today()),
            "total_plays_whole": int(n_plays),
            "total_plays_comp": int(df.competitive.sum()),
            "off_count": len(off_players_out),
            "def_count": len(def_players_out),
        },
        "games": games_meta,
        "off_cols": OFF_COLS,
        "def_cols": DEF_COLS,
        "rec_cols": ["l3_epa", "l3_plays", "trend", "g_epas", "last_epa", "last_plays", "last_wk", "last_opp"],
        "yds_cols": ["l3_yds_pg", "last_g_yds", "yds_pg", "gp", "l3_g", "last_wk", "last_opp"],
        "team_off_cols": TEAM_OFF_COLS,
        "team_def_cols": TEAM_DEF_COLS,
        "teams": teams_out,
        "off_players": off_players_out,
        "def_players": def_players_out,
    }
    games_payload = {
        "season": SEASON,
        "through_week": through_week,
        "game_prefix": ["w", "gid", "team", "opp", "home"],
        "off_cols": OFF_COLS,
        "def_cols": DEF_COLS,
        "off": off_games_out,
        "def": def_games_out,
    }

    season_path = OUT / "efficiency_season.json"
    games_out_path = OUT / "efficiency_games.json"
    with open(season_path, "w", encoding="utf-8") as f:
        json.dump(season_payload, f, separators=(",", ":"))
    with open(games_out_path, "w", encoding="utf-8") as f:
        json.dump(games_payload, f, separators=(",", ":"))

    print(
        f"Exported {SEASON} through Week {through_week}: "
        f"{len(off_players_out)} off players, {len(def_players_out)} def players | "
        f"season={season_path.stat().st_size / 1024:.1f} KB, "
        f"games={games_out_path.stat().st_size / 1024:.1f} KB",
        file=sys.stderr,
    )


if __name__ == "__main__":
    build()
