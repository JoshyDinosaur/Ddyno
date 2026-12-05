"""Download nflverse play-by-play and the games table.
Usage:  python fetch_data.py            # everything, 2018..current season (cached files are skipped)
        python fetch_data.py --current  # only re-download the current season (use this weekly)
"""
import os, sys, time, urllib.request
_HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get('MATCHUPS_WORK', os.path.join(_HERE, 'work'))
DATA = os.environ.get('NFL_DATA', os.path.join(WORK, 'nfl_data'))
SEASON = int(os.environ.get('SEASON', 2026)); FIRST = 2018
os.makedirs(DATA, exist_ok=True)
BASE = 'https://github.com/nflverse/nflverse-data/releases/download/pbp/play_by_play_%d.csv.gz'
GAMES = 'https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv'

def get(url, path, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=120) as r, open(path + '.part', 'wb') as f:
                while chunk := r.read(1 << 20): f.write(chunk)
            os.replace(path + '.part', path); print('ok', os.path.basename(path), os.path.getsize(path) // 1024, 'KB'); return
        except Exception as e:
            print('retry', os.path.basename(path), e, file=sys.stderr); time.sleep(3 * (i + 1))
    raise SystemExit('could not download ' + url)

current_only = '--current' in sys.argv
for y in range(FIRST, SEASON + 1):
    p = os.path.join(DATA, f'play_by_play_{y}.csv.gz')
    if current_only and y != SEASON: continue
    if os.path.exists(p) and y != SEASON: continue
    get(BASE % y, p)
get(GAMES, os.path.join(DATA, 'games.csv'))
