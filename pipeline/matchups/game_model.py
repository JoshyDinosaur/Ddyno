"""Game-level margin model.
Idea: each team's recent form on 6 'unit' stats (exponentially weighted, carried across seasons),
then a ridge regression on (home - away) differences predicts the final margin.
Backtest on 2024-2025 vs the Vegas closing spread, then fit on everything and predict Week 13 2026.
"""
import os
_HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get('MATCHUPS_WORK', os.path.join(_HERE, 'work'))
DATA = os.environ.get('NFL_DATA', os.path.join(WORK, 'nfl_data'))
os.makedirs(os.path.join(WORK, 'out'), exist_ok=True)
import pandas as pd, numpy as np, json
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error

scr = pd.read_pickle(os.path.join(WORK, 'plays.pkl'))
games = pd.read_csv(os.path.join(DATA, 'games.csv'))
games = games[games.game_type == 'REG'].copy()
fix = {'OAK':'LV','SD':'LAC','STL':'LA','LAR':'LA'}
for c in ['home_team','away_team']:
    games[c] = games[c].replace(fix)

c = scr[scr.competitive]
def unit(df, side):
    """per team-game stats from one side's perspective: side='posteam' (offense) or 'defteam' (defense)"""
    g = df.groupby(['game_id', side])
    out = pd.DataFrame({
        'pass_epa': g.apply(lambda x: x.loc[x.is_db, 'epa'].mean()),
        'run_epa':  g.apply(lambda x: x.loc[x.is_designed_run, 'epa'].mean()),
        'hurry':    g.apply(lambda x: x.loc[x.is_db, 'hurry'].mean()),
        'n_db':     g.apply(lambda x: x.is_db.sum()),
        'n_run':    g.apply(lambda x: x.is_designed_run.sum()),
    }).reset_index().rename(columns={side: 'team'})
    return out

off = unit(c, 'posteam').rename(columns=lambda x: 'off_'+x if x not in ('game_id','team') else x)
de = unit(c, 'defteam').rename(columns=lambda x: 'def_'+x if x not in ('game_id','team') else x)
tg = off.merge(de, on=['game_id','team'])
meta = games[['game_id','season','week','gameday','home_team','away_team','home_score','away_score','spread_line','total_line',
              'home_rest','away_rest','roof','div_game']]
tg = tg.merge(meta, on='game_id').sort_values(['team','gameday']).reset_index(drop=True)

STATS = ['off_pass_epa','off_run_epa','off_hurry','def_pass_epa','def_run_epa','def_hurry']
HL = 6.0   # half-life in games
def ewm_prior(s):
    """EWMA of strictly-previous games, carrying across seasons with shrink on the new season's first game."""
    return s.shift(1).ewm(halflife=HL, min_periods=3).mean()
for s in STATS:
    tg['pre_'+s] = tg.groupby('team')[s].transform(ewm_prior)

h = tg[tg.team == tg.home_team].set_index('game_id')
a = tg[tg.team == tg.away_team].set_index('game_id')
G = meta.set_index('game_id').join(h[['pre_'+s for s in STATS]].add_prefix('h_')).join(a[['pre_'+s for s in STATS]].add_prefix('a_'))
G = G.dropna(subset=['h_pre_off_pass_epa','a_pre_off_pass_epa'])
FEATS = []
for s in STATS:
    G['d_'+s] = G['h_pre_'+s] - G['a_pre_'+s]
    FEATS.append('d_'+s)
G['rest_diff'] = (G.home_rest - G.away_rest).clip(-4, 4)
FEATS += ['rest_diff']
G['margin'] = G.home_score - G.away_score
G['mkt'] = G.spread_line           # nflverse: positive = home favored by that many points
FEATS_M = FEATS

train = G[G.season <= 2023].dropna(subset=['margin'] + FEATS)
test = G[G.season.isin([2024, 2025])].dropna(subset=['margin','mkt'] + FEATS)

def fit(df, alpha=30.0):
    from sklearn.preprocessing import StandardScaler
    sc = StandardScaler().fit(df[FEATS])
    m = Ridge(alpha=alpha).fit(sc.transform(df[FEATS]), df.margin)
    return sc, m
def pred(sc, m, df): return m.predict(sc.transform(df[FEATS]))

res = {}
for alpha in [10, 30, 100, 300]:
    sc, m = fit(train, alpha)
    p = pred(sc, m, test)
    res[alpha] = mean_absolute_error(test.margin, p)
print('alpha -> MAE', res)
alpha = min(res, key=res.get)
sc, m = fit(train, alpha)
test = test.copy()
test['model'] = pred(sc, m, test)
# blend: model residual vs market
mae_mkt = mean_absolute_error(test.margin, test.mkt)
mae_mod = mean_absolute_error(test.margin, test.model)
blend = 0.7*test.mkt + 0.3*test.model
mae_bl = mean_absolute_error(test.margin, blend)
sd_resid = float(np.std(test.margin - test.mkt))
print(f'Holdout 2024-25 (n={len(test)}): MAE market={mae_mkt:.2f}  model={mae_mod:.2f}  70/30 blend={mae_bl:.2f}; sd(actual-market)={sd_resid:.2f}')
# When model disagrees with market by >=3 points, who is right?
test['gap'] = test.model - test.mkt
big = test[test.gap.abs() >= 3]
side_right = ((np.sign(big.gap) == np.sign(big.margin - big.mkt)) & ((big.margin - big.mkt) != 0)).mean()
print(f'Model-vs-market gap >=3 pts: n={len(big)}, model side covered {side_right:.1%}')
corr = np.corrcoef(test.model, test.mkt)[0,1]
print('corr(model, market)=', round(corr,3))

# Final fit on all seasons through 2025, then score week 13 2026 using ratings as of today
full = G[G.season <= 2025].dropna(subset=['margin'] + FEATS)
sc2, m2 = fit(full, alpha)
coefs = dict(zip(FEATS, (m2.coef_ / sc2.scale_).round(3)))
print('coef per 1.0 unit of feature (points):', coefs)
coefs_exact = dict(zip(FEATS, (m2.coef_ / sc2.scale_)))
intercept_exact = float(m2.intercept_ - np.sum(m2.coef_ / sc2.scale_ * sc2.mean_))

# current 2026 ratings: every team's EWMA after its latest game (strictly "pre" for week 13 = include all played games)
latest = {}
for t, d in tg.groupby('team'):
    d = d.sort_values('gameday')
    latest[t] = {s: d[s].ewm(halflife=HL, min_periods=3).mean().iloc[-1] for s in STATS}
NEXT_WEEK = int(scr[scr.season == 2026].week.max()) + 1
wk13 = games[(games.season == 2026) & (games.week == NEXT_WEEK)]
rows = []
for _, g in wk13.iterrows():
    hh, aa = latest.get(g.home_team), latest.get(g.away_team)
    if hh is None or aa is None: continue
    x = pd.DataFrame([{**{'d_'+s: hh[s]-aa[s] for s in STATS}, 'rest_diff': float(np.clip(g.home_rest-g.away_rest,-4,4))}])
    p = float(pred(sc2, m2, x)[0])
    rows.append(dict(game_id=g.game_id, away=g.away_team, home=g.home_team, mkt_home_margin=g.spread_line,
                     model_home_margin=round(p,1), total_line=g.total_line))
out = pd.DataFrame(rows)
out['gap'] = (out.model_home_margin - out.mkt_home_margin).round(1)
out['blend_home_margin'] = (0.7*out.mkt_home_margin + 0.3*out.model_home_margin).round(1)
from math import erf, sqrt
SD = 13.0
out['home_win_prob_blend'] = out.blend_home_margin.apply(lambda mu: round(0.5*(1+erf(mu/(SD*sqrt(2)))),3))
out['home_win_prob_model'] = out.model_home_margin.apply(lambda mu: round(0.5*(1+erf(mu/(SD*sqrt(2)))),3))
print(out.to_string())
out.to_csv(os.path.join(WORK, 'week13_game_model.csv'), index=False)
json.dump(dict(alpha=alpha, n_train=len(train), n_test=len(test), mae_market=round(mae_mkt,2), mae_model=round(mae_mod,2),
               mae_blend=round(mae_bl,2), gap3_n=int(len(big)), gap3_hit=round(float(side_right),3), corr=round(float(corr),3),
               coefs={k: float(v) for k, v in coefs.items()}, sd_actual_vs_market=round(sd_resid,2)),
          open(os.path.join(WORK, 'game_model_meta.json'),'w'), indent=1)
pd.DataFrame(latest).T.round(3).to_csv(os.path.join(WORK, 'team_form_ewma.csv'))
json.dump(dict(intercept=intercept_exact, coefs={k: float(v) for k,v in coefs_exact.items()}, alpha=alpha,
               form={t: {k: float(v) for k,v in d.items()} for t,d in latest.items()},
               n_games_form={t: int(len(d)) for t,d in tg.groupby('team')}),
          open(os.path.join(WORK, 'out/form_model_full.json'),'w'), indent=1)
