// Parity check: the live calculator must reproduce the Week 13 source-pack predictions (data through Week 12).
// Run from anywhere:  node pipeline/matchups/tests/test_parity.js
// After a weekly refresh the numbers legitimately move; this is a guard for code changes, not for new data.
const fs = require('fs'), path = require('path');
const APP = path.join(__dirname, '..', '..', '..', 'apps', 'matchups');
const D = JSON.parse(fs.readFileSync(path.join(APP, 'data', 'matchups.json'), 'utf8')), C = require(path.join(APP, 'calc.js'));
const rows = fs.readFileSync(path.join(__dirname, 'expected_final_predictions.csv'), 'utf8').trim().split('\n').slice(1).map(l => l.split(','));
const sched = Object.fromEntries(D.schedule.map(g => [g.away + '@' + g.home, g]));
let bad = 0, checked = 0;
rows.forEach(r => {
  const key = r[0].split(' ')[0], jones = r[0].includes('Jones'), g = sched[key];
  if (!g) { console.log('skip (not on this slate):', r[0]); return; }
  const out = C.predict(D, { away: g.away, home: g.home, awayQB: jones ? 'M.Jones' : null, restDiff: g.rest_diff, marketHomeMargin: g.market_home_margin });
  const want = { form: +r[5], matchup: +r[7], final: +r[8] }, got = { form: out.form.margin, matchup: out.matchup.margin, final: out.final };
  Object.keys(want).forEach(k => { checked++; const ok = Math.abs(got[k] - want[k]) <= 0.15; if (!ok) bad++; console.log((ok ? 'ok  ' : 'FAIL'), r[0].padEnd(24), k.padEnd(8), 'expected', want[k].toFixed(1), 'got', got[k].toFixed(2)); });
});
console.log(checked ? (bad ? bad + ' mismatches' : 'all ' + checked + ' checks ok') : 'nothing checked');
process.exit(bad ? 1 : 0);
