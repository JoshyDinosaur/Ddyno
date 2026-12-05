"""Export everything the Ddyno 'NFL Matchups' page needs, for all 32 teams, as one JSON file.

Heavy work (ridge fits, bootstrap, shrunk grids) happens here, offline. The web page only does light arithmetic.
Output: <WORK>/out/web/matchups.json (copy it to static/matchups/matchups.json)
Run weekly after refreshing plays.pkl (prep.py) and game_model.py.
"""
import os
_HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get('MATCHUPS_WORK', os.path.join(_HERE, 'work'))
DATA = os.environ.get('NFL_DATA', os.path.join(WORK, 'nfl_data'))
os.makedirs(WORK, exist_ok=True)
import pandas as pd, numpy as np, json, os, sys, datetime
from scipy import sparse
from sklearn.linear_model import Ridge

OUT = os.path.join(WORK, 'out/web'); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)
HFA, SD, NB = 1.5, 13.0, 120
K_PASS, K_RUN, K_QB, QB_REPL_GAP = 50, 40, 150, 0.10

scr = pd.read_pickle(os.path.join(WORK, 'plays.pkl'))
s26 = scr[scr.season == 2026].copy()
comp = s26[s26.competitive].copy()
TEAMS = sorted(s26.posteam.unique())
assert len(TEAMS) == 32, len(TEAMS)
through_week = int(s26.week.max())
gp = s26.groupby('posteam').game_id.nunique().to_dict()

# ---------- 1. opponent-adjusted ridge ratings (same as matchups.py) ----------
def design(df):
    idx = {t: i for i, t in enumerate(TEAMS)}; n = len(df); T = len(TEAMS); r = np.arange(n)
    o = sparse.csr_matrix((np.ones(n), (r, df.posteam.map(idx).values)), shape=(n, T))
    d = sparse.csr_matrix((np.ones(n), (r, df.defteam.map(idx).values)), shape=(n, T))
    home = sparse.csr_matrix(df.posteam.eq(df.home_team).astype(float).values.reshape(-1, 1))
    return sparse.hstack([o, d, home]).tocsr()

def fit_ratings(df, y, alpha):
    m = Ridge(alpha=alpha).fit(design(df), df[y].values); T = len(TEAMS)
    return pd.Series(m.coef_[:T], index=TEAMS), pd.Series(m.coef_[T:2*T], index=TEAMS)

UNITS = {'pass_epa': (comp[comp.is_db], 'epa', 200), 'run_epa': (comp[comp.is_designed_run], 'epa', 300),
         'hurry': (comp[comp.is_db], 'hurry', 180), 'pass_succ': (comp[comp.is_db], 'success', 200),
         'run_succ': (comp[comp.is_designed_run], 'success', 300)}
R = pd.DataFrame(index=TEAMS)
for name, (df, y, alpha) in UNITS.items():
    o, d = fit_ratings(df.dropna(subset=[y]), y, alpha)
    R[f'{name}_off'], R[f'{name}_def'] = o, d
R['db_pg'] = pd.Series({t: ((comp.posteam == t) & comp.is_db).sum() / gp[t] for t in TEAMS})
R['run_pg'] = pd.Series({t: ((comp.posteam == t) & comp.is_designed_run).sum() / gp[t] for t in TEAMS})
rk = pd.DataFrame(index=TEAMS)
for u in ['pass_epa', 'run_epa', 'pass_succ', 'run_succ']:
    rk[f'{u}_off'] = R[f'{u}_off'].rank(ascending=False).astype(int)     # 1 = best offense
    rk[f'{u}_def'] = R[f'{u}_def'].rank(ascending=True).astype(int)      # 1 = best defense (allows least)
rk['hurry_off'] = R['hurry_off'].rank(ascending=True).astype(int)        # 1 = protects best
rk['hurry_def'] = R['hurry_def'].rank(ascending=False).astype(int)       # 1 = pressures most

# ---------- 2. bootstrap: resample whole games ----------
gids = comp.game_id.unique(); comp_i = comp.set_index('game_id')
boot = {t: {k: [] for k in ('pass_off', 'pass_def', 'run_off', 'run_def')} for t in TEAMS}
for b in range(NB):
    samp = rng.choice(gids, size=len(gids), replace=True)
    bb = comp_i.loc[samp].reset_index()
    po, pdf = fit_ratings(bb[bb.is_db], 'epa', 200); ro, rdf = fit_ratings(bb[bb.is_designed_run], 'epa', 300)
    for t in TEAMS:
        boot[t]['pass_off'].append(round(float(po[t]), 4)); boot[t]['pass_def'].append(round(float(pdf[t]), 4))
        boot[t]['run_off'].append(round(float(ro[t]), 4)); boot[t]['run_def'].append(round(float(rdf[t]), 4))
print('bootstrap done', file=sys.stderr)

# ---------- 3. pass grids: depth x side, shrunk toward the league cell ----------
att = comp[comp.is_db & (comp.pass_attempt == 1) & comp.air_yards.notna() & (comp.sack.fillna(0) == 0)].copy()
att['depth'] = pd.cut(att.air_yards, [-100, -0.01, 9.99, 19.99, 100],
                      labels=['behind LOS', 'short 0-9', 'mid 10-19', 'deep 20+']).astype(str)
att = att[att.pass_location.isin(['left', 'middle', 'right'])]
att['cell'] = att.depth + '|' + att.pass_location

def shrunk(df, side, by, k, val='epa'):
    lg = df.groupby(by)[val].mean()
    g = df.groupby([side, by])[val].agg(['sum', 'count']).reset_index()
    g['lg'] = g[by].map(lg)
    g['rel'] = (g['sum'] + k * g['lg']) / (g['count'] + k) - g['lg']
    return g, lg

def to_dict(g, side, by):
    out = {}
    for t, d in g.groupby(side):
        out[t] = {r[by]: [int(r['count']), round(float(r['rel']), 4)] for _, r in d.iterrows()}
    return out

cell_o, lg_cell = shrunk(att, 'posteam', 'cell', K_PASS); cell_d, _ = shrunk(att, 'defteam', 'cell', K_PASS)
dep_o, lg_dep = shrunk(att, 'posteam', 'depth', K_PASS);  dep_d, _ = shrunk(att, 'defteam', 'depth', K_PASS)
loc_o, lg_loc = shrunk(att, 'posteam', 'pass_location', K_PASS); loc_d, _ = shrunk(att, 'defteam', 'pass_location', K_PASS)
P = {k: to_dict(*a) for k, a in {'cell_off': (cell_o, 'posteam', 'cell'), 'cell_def': (cell_d, 'defteam', 'cell'),
     'dep_off': (dep_o, 'posteam', 'depth'), 'dep_def': (dep_d, 'defteam', 'depth'),
     'loc_off': (loc_o, 'posteam', 'pass_location'), 'loc_def': (loc_d, 'defteam', 'pass_location')}.items()}

# ---------- 4. run direction ----------
rr = comp[comp.is_designed_run & comp.run_location.notna()].copy()
rr['dir'] = np.where(rr.run_location == 'middle', 'middle', rr.run_location + ' ' + rr.run_gap.fillna('?'))
rr = rr[~rr.dir.str.contains(r'\?')]
rr['explosive'] = (rr.yards_gained >= 10).astype(int); rr['stuff'] = (rr.yards_gained <= 0).astype(int)
run_o, lg_run = shrunk(rr, 'posteam', 'dir', K_RUN); run_d, _ = shrunk(rr, 'defteam', 'dir', K_RUN)
RUN_O, RUN_D = to_dict(run_o, 'posteam', 'dir'), to_dict(run_d, 'defteam', 'dir')
def run_profile(t):
    o, d = rr[rr.posteam == t], rr[rr.defteam == t]
    return dict(off_explosive=round(o.explosive.mean(), 3), off_stuff=round(o.stuff.mean(), 3),
                def_explosive_allowed=round(d.explosive.mean(), 3), def_stuff=round(d.stuff.mean(), 3))

# ---------- 5. scheme ----------
neutral = s26[(s26.down.isin([1, 2])) & s26.wp.between(0.2, 0.8) & (s26.half_seconds_remaining > 120)]
def scheme(t):
    n = neutral[neutral.posteam == t]; al = s26[s26.posteam == t]; db = al[al.is_db]
    d_db = s26[(s26.defteam == t) & s26.is_db]
    return dict(neutral_pass_rate=round(n.is_db.mean(), 3), proe=round(n.pass_oe.mean(), 1),
        shotgun=round(al.shotgun.mean(), 3), no_huddle=round(al.no_huddle.mean(), 3),
        plays_pg=round(len(al) / gp[t], 1),
        explosive_pass_off=round(((db.yards_gained >= 20) & (db.complete_pass == 1)).mean(), 3),
        explosive_pass_allowed=round(((d_db.yards_gained >= 20) & (d_db.complete_pass == 1)).mean(), 3),
        air_yards_off=round(al[al.pass_attempt == 1].air_yards.mean(), 2),
        air_yards_allowed=round(s26[(s26.defteam == t) & (s26.pass_attempt == 1)].air_yards.mean(), 2))
lgd = s26[s26.is_db]
league_scheme = dict(neutral_pass_rate=round(neutral.is_db.mean(), 3), shotgun=round(s26.shotgun.mean(), 3),
    no_huddle=round(s26.no_huddle.mean(), 3), explosive_pass=round(((lgd.yards_gained >= 20) & (lgd.complete_pass == 1)).mean(), 3),
    air_yards=round(s26[s26.pass_attempt == 1].air_yards.mean(), 2), plays_pg=round(len(s26) / (len(TEAMS) * np.mean(list(gp.values()))), 1))

# ---------- 6. quarterbacks (shrunk) ----------
cdb = comp[comp.is_db]; lg_db_epa = float(cdb.epa.mean())
def qbs(t):
    d = cdb[cdb.posteam == t]; out = []
    for name, q in d.groupby('passer_player_name'):
        n = len(q)
        if n < 10: continue
        prior = lg_db_epa if n >= 100 else lg_db_epa - QB_REPL_GAP     # backup-level prior for small samples
        est = (q.epa.sum() + K_QB * prior) / (n + K_QB)
        out.append(dict(name=name, dropbacks=int(n), epa_raw=round(float(q.epa.mean()), 3), epa_shrunk=round(float(est), 5),
            cpoe=round(float(q.cpoe.mean()), 1) if q.cpoe.notna().any() else None,
            sack_or_hit_rate=round(float(q.hurry.mean()), 3),
            epa_clean=round(float(q[q.hurry == 0].epa.mean()), 3), epa_hit=round(float(q[q.hurry == 1].epa.mean()), 3) if (q.hurry == 1).sum() >= 8 else None,
            last_week=int(q.week.max())))
    out.sort(key=lambda x: -x['dropbacks'])
    tot = sum(x['dropbacks'] for x in out)
    for x in out: x['share'] = round(x['dropbacks'] / tot, 5)
    return out

# ---------- 7. players ----------
tg_all = s26[(s26.pass_attempt == 1) & s26.receiver_player_name.notna()]; lg_tgt = float(tg_all.epa.mean())
def receivers(t, top=5):
    d = tg_all[tg_all.posteam == t]; tot = len(d)
    g = d.groupby('receiver_player_name').agg(targets=('epa', 'size'), rec=('complete_pass', 'sum'), adot=('air_yards', 'mean'),
        yac=('yards_after_catch', 'mean'), epa_sum=('epa', 'sum'))
    g['yds'] = d[d.complete_pass == 1].groupby('receiver_player_name').yards_gained.sum()
    g = g.fillna(0).sort_values('targets', ascending=False).head(top)
    return [dict(name=n, targets=int(r.targets), target_share=round(r.targets / tot, 3), catch_rate=round(r.rec / r.targets, 3),
                 yds=int(r.yds), adot=round(float(r.adot), 1), epa_tgt_shrunk=round((r.epa_sum + 40 * lg_tgt) / (r.targets + 40), 3))
            for n, r in g.iterrows()]
rush = s26[s26.is_designed_run & s26.rusher_player_name.notna()]
def rushers(t, top=3):
    d = rush[rush.posteam == t]
    g = d.groupby('rusher_player_name').agg(carries=('epa', 'size'), ypc=('yards_gained', 'mean'), epa=('epa', 'mean'),
        success=('success', 'mean'), explosive=('yards_gained', lambda x: (x >= 10).mean()))
    g = g.sort_values('carries', ascending=False).head(top)
    return [dict(name=n, carries=int(r.carries), ypc=round(float(r.ypc), 2), epa_per_rush=round(float(r.epa), 3),
                 success=round(float(r.success), 3), explosive=round(float(r.explosive), 3)) for n, r in g.iterrows()]

# ---------- 8. assemble ----------
form = json.load(open(os.path.join(WORK, 'out/form_model_full.json')))
meta_gm = json.load(open(os.path.join(WORK, 'game_model_meta.json')))
NAMES = {'ARI': 'Arizona Cardinals', 'ATL': 'Atlanta Falcons', 'BAL': 'Baltimore Ravens', 'BUF': 'Buffalo Bills', 'CAR': 'Carolina Panthers',
 'CHI': 'Chicago Bears', 'CIN': 'Cincinnati Bengals', 'CLE': 'Cleveland Browns', 'DAL': 'Dallas Cowboys', 'DEN': 'Denver Broncos',
 'DET': 'Detroit Lions', 'GB': 'Green Bay Packers', 'HOU': 'Houston Texans', 'IND': 'Indianapolis Colts', 'JAX': 'Jacksonville Jaguars',
 'KC': 'Kansas City Chiefs', 'LA': 'Los Angeles Rams', 'LAC': 'Los Angeles Chargers', 'LV': 'Las Vegas Raiders', 'MIA': 'Miami Dolphins',
 'MIN': 'Minnesota Vikings', 'NE': 'New England Patriots', 'NO': 'New Orleans Saints', 'NYG': 'New York Giants', 'NYJ': 'New York Jets',
 'PHI': 'Philadelphia Eagles', 'PIT': 'Pittsburgh Steelers', 'SEA': 'Seattle Seahawks', 'SF': 'San Francisco 49ers', 'TB': 'Tampa Bay Buccaneers',
 'TEN': 'Tennessee Titans', 'WAS': 'Washington Commanders'}
COLORS = {'ARI': '#97233F', 'ATL': '#A71930', 'BAL': '#7B5FC7', 'BUF': '#2F6FD0', 'CAR': '#0085CA', 'CHI': '#E8743B', 'CIN': '#FB4F14', 'CLE': '#FF6A13',
 'DAL': '#4A7FC1', 'DEN': '#FB4F14', 'DET': '#0076B6', 'GB': '#3FA66B', 'HOU': '#C8374F', 'IND': '#3E7CC9', 'JAX': '#00A6B8', 'KC': '#E31837',
 'LA': '#3A78D4', 'LAC': '#0080C6', 'LV': '#A5ACAF', 'MIA': '#00A7B5', 'MIN': '#8F5DC8', 'NE': '#3B6FB5', 'NO': '#D3BC8D', 'NYG': '#3F6DD1',
 'NYJ': '#2E9B6E', 'PHI': '#2A9D78', 'PIT': '#FFB612', 'SEA': '#69BE28', 'SF': '#D1253B', 'TB': '#D50A0A', 'TEN': '#4B92DB', 'WAS': '#C4313F'}
assert set(NAMES) == set(TEAMS), set(TEAMS) ^ set(NAMES)

teams = {}
for t in TEAMS:
    teams[t] = dict(name=NAMES[t], color=COLORS[t], games=int(gp[t]),
        ratings={k: round(float(v), 4) for k, v in R.loc[t].items()}, ranks={k: int(v) for k, v in rk.loc[t].items()},
        cell_off=P['cell_off'][t], cell_def=P['cell_def'][t], dep_off=P['dep_off'][t], dep_def=P['dep_def'][t],
        loc_off=P['loc_off'][t], loc_def=P['loc_def'][t], run_off=RUN_O[t], run_def=RUN_D[t],
        run_profile=run_profile(t), scheme=scheme(t), qbs=qbs(t), receivers=receivers(t), rushers=rushers(t),
        form={k: round(v, 5) for k, v in form['form'][t].items()}, boot=boot[t])

games = pd.read_csv(os.path.join(DATA, 'games.csv'))
fix = {'OAK': 'LV', 'SD': 'LAC', 'STL': 'LA', 'LAR': 'LA'}
for c in ['home_team', 'away_team']: games[c] = games[c].replace(fix)
nxt = games[(games.season == 2026) & (games.week == through_week + 1)]
schedule = [dict(id=g.game_id, week=int(g.week), away=g.away_team, home=g.home_team, day=str(g.gameday), time=str(g.gametime) if 'gametime' in g else '',
                 market_home_margin=None if pd.isna(g.spread_line) else float(g.spread_line),
                 total=None if pd.isna(g.total_line) else float(g.total_line),
                 rest_diff=float(np.clip((g.home_rest - g.away_rest) if not (pd.isna(g.home_rest) or pd.isna(g.away_rest)) else 0, -4, 4)))
            for _, g in nxt.iterrows()]

data = dict(
    meta=dict(season=2026, through_week=through_week, generated=str(datetime.date.today()), hfa=HFA, win_prob_sd=SD,
        weights=dict(market=0.5, form=0.25, matchup=0.25), k_pass=K_PASS, k_run=K_RUN, k_qb=K_QB, qb_replacement_gap=QB_REPL_GAP, boot_draws=NB,
        backtest=dict(n=meta_gm['n_test'], mae_market=meta_gm['mae_market'], mae_form=meta_gm['mae_model'], mae_blend_70_30=meta_gm['mae_blend'],
            gap3_n=meta_gm['gap3_n'], gap3_hit=meta_gm['gap3_hit'], corr_with_market=meta_gm['corr'])),
    league=dict(lg_db_epa=round(lg_db_epa, 4), hurry_rate=round(float(cdb.hurry.mean()), 4), cell={k: round(float(v), 4) for k, v in lg_cell.items()},
        depth={k: round(float(v), 4) for k, v in lg_dep.items()}, loc={k: round(float(v), 4) for k, v in lg_loc.items()},
        run={k: round(float(v), 4) for k, v in lg_run.items()},
        run_explosive=round(rr.explosive.mean(), 3), run_stuff=round(rr.stuff.mean(), 3), scheme=league_scheme),
    form_model=dict(intercept=form['intercept'], coefs=form['coefs']),
    teams=teams, schedule=schedule)
json.dump(data, open(os.path.join(OUT, 'matchups.json'), 'w'), separators=(',', ':'))
print('wrote', os.path.getsize(os.path.join(OUT, 'matchups.json')) / 1024, 'KB; games in schedule:', len(schedule), 'through week', through_week)
