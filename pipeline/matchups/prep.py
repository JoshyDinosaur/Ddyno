"""Load nflverse play-by-play 2018-2026 and keep only the columns/plays we model."""
import os
_HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get('MATCHUPS_WORK', os.path.join(_HERE, 'work'))
DATA = os.environ.get('NFL_DATA', os.path.join(WORK, 'nfl_data'))
os.makedirs(WORK, exist_ok=True)
import pandas as pd, numpy as np, glob, sys

COLS = ['game_id','season','week','season_type','posteam','defteam','home_team','away_team',
        'play_type','epa','wp','qb_dropback','pass_attempt','rush_attempt','sack','qb_hit','qb_scramble',
        'success','air_yards','pass_location','pass_length','run_gap','run_location','yards_gained',
        'receiver_player_name','receiver_player_id','rusher_player_name','rusher_player_id',
        'passer_player_name','passer_player_id','pass_defense_1_player_name','pass_defense_2_player_name',
        'interception','complete_pass','cpoe','xpass','pass_oe','shotgun','no_huddle','down','ydstogo',
        'score_differential','half_seconds_remaining','game_seconds_remaining','yards_after_catch','two_point_attempt',
        'qb_kneel','qb_spike','touchdown','fumble_lost','penalty','yardline_100','qtr']

frames = []
for f in sorted(glob.glob(f'{DATA}/play_by_play_*.csv.gz')):
    d = pd.read_csv(f, usecols=lambda c: c in COLS, low_memory=False)
    d = d[(d.season_type == 'REG')]
    frames.append(d)
    print(f, len(d), file=sys.stderr)
pbp = pd.concat(frames, ignore_index=True)
pbp = pbp[pbp.posteam.notna() & pbp.defteam.notna()]
# standardise a few team codes across seasons
fix = {'OAK':'LV','SD':'LAC','STL':'LA','LAR':'LA'}
for c in ['posteam','defteam','home_team','away_team']:
    pbp[c] = pbp[c].replace(fix)
pbp['two_point_attempt'] = pbp['two_point_attempt'].fillna(0)
scr = pbp[(pbp.play_type.isin(['pass','run'])) & pbp.epa.notna() & (pbp.two_point_attempt == 0)
          & (pbp.qb_kneel.fillna(0) == 0) & (pbp.qb_spike.fillna(0) == 0)].copy()
scr['is_db'] = (scr.qb_dropback == 1)
scr['is_designed_run'] = (scr.rush_attempt == 1) & (scr.qb_scramble.fillna(0) == 0) & (~scr.is_db)
scr['competitive'] = scr.wp.between(0.05, 0.95)
scr['hurry'] = ((scr.sack.fillna(0) == 1) | (scr.qb_hit.fillna(0) == 1)).astype(int)
scr.to_pickle(os.path.join(WORK, 'plays.pkl'))
print(scr.shape, scr.season.value_counts().sort_index().to_dict())
