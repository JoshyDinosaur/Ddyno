/* Ddyno NFL Matchups: the light arithmetic. All heavy fitting happens offline (export_all.py).
   Works in the browser (window.MatchupCalc) and in node (module.exports) so it can be tested. */
(function (root) {
  'use strict';

  function erf(x) { // Abramowitz-Stegun 7.1.26, max error ~1.5e-7
    var s = x < 0 ? -1 : 1; x = Math.abs(x);
    var t = 1 / (1 + 0.3275911 * x);
    var y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-x * x);
    return s * y;
  }
  function winProb(margin, sd) { return 0.5 * (1 + erf(margin / (sd * Math.SQRT2))); }

  // Expected QB change vs the team's season-blend rating, in EPA per dropback.
  // The team rating already reflects every QB who played, weighted by dropbacks. Picking one QB swaps that blend for his own number.
  function qbAdjust(team, qbName) {
    if (!qbName || qbName === '__rated__') return 0;
    var mix = 0, pick = null;
    team.qbs.forEach(function (q) { mix += q.share * q.epa_shrunk; if (q.name === qbName) pick = q; });
    return pick ? pick.epa_shrunk - mix : 0;
  }

  function sideBreakdown(a, b, adjA, bootIdx) {
    var ra = a.ratings, rb = b.ratings, ba = a.boot, bb = b.boot, i = bootIdx;
    var po = (i == null ? ra.pass_epa_off : ba.pass_off[i]) + adjA;
    var pdf = i == null ? rb.pass_epa_def : bb.pass_def[i];
    var ro = i == null ? ra.run_epa_off : ba.run_off[i];
    var rd = i == null ? rb.run_epa_def : bb.run_def[i];
    return { pass: (po + pdf) * ra.db_pg, run: (ro + rd) * ra.run_pg,
             pass_rate: po + pdf, run_rate: ro + rd, db_pg: ra.db_pg, run_pg: ra.run_pg };
  }

  function matchupModel(D, away, home, adjA, adjH, bootIdx) {
    var A = D.teams[away], H = D.teams[home];
    var a = sideBreakdown(A, H, adjA, bootIdx), h = sideBreakdown(H, A, adjH, bootIdx);
    var awayPts = a.pass + a.run, homePts = h.pass + h.run;
    return { margin: homePts - awayPts + D.meta.hfa, away: a, home: h, awayPts: awayPts, homePts: homePts };
  }

  function formModel(D, away, home, restDiff, adjA, adjH) {
    var c = D.form_model.coefs, fa = D.teams[away].form, fh = D.teams[home].form;
    var stats = ['off_pass_epa', 'off_run_epa', 'off_hurry', 'def_pass_epa', 'def_run_epa', 'def_hurry'];
    var m = D.form_model.intercept, rows = [];
    stats.forEach(function (s) {
      var d = fh[s] - fa[s], pts = c['d_' + s] * d;
      m += pts; rows.push({ stat: s, home: fh[s], away: fa[s], diff: d, coef: c['d_' + s], pts: pts });
    });
    var restPts = c.rest_diff * (restDiff || 0); m += restPts;
    // Quarterback scenario: a different QB moves the passing-offense EPA the model sees.
    var qbPts = c.d_off_pass_epa * ((adjH || 0) - (adjA || 0)); m += qbPts;
    return { margin: m, rows: rows, rest_pts: restPts, qb_pts: qbPts, intercept: D.form_model.intercept };
  }

  function percentile(sorted, p) {
    var idx = (sorted.length - 1) * p, lo = Math.floor(idx), hi = Math.ceil(idx);
    return sorted[lo] + (sorted[hi] - sorted[lo]) * (idx - lo);
  }

  // marketHomeMargin: positive = home favored by that many points (nflverse convention); null/undefined = no line entered
  function predict(D, o) {
    var adjA = qbAdjust(D.teams[o.away], o.awayQB), adjH = qbAdjust(D.teams[o.home], o.homeQB);
    var mu = matchupModel(D, o.away, o.home, adjA, adjH, null);
    var fm = formModel(D, o.away, o.home, o.restDiff || 0, adjA, adjH);
    var draws = [];
    for (var i = 0; i < D.meta.boot_draws; i++) draws.push(matchupModel(D, o.away, o.home, adjA, adjH, i).margin);
    draws.sort(function (x, y) { return x - y; });
    var w = D.meta.weights, hasMkt = o.marketHomeMargin != null && !isNaN(o.marketHomeMargin);
    var final, used;
    if (hasMkt) { final = w.market * o.marketHomeMargin + w.form * fm.margin + w.matchup * mu.margin; used = { market: w.market, form: w.form, matchup: w.matchup }; }
    else { final = 0.5 * fm.margin + 0.5 * mu.margin; used = { market: 0, form: 0.5, matchup: 0.5 }; }
    return { adjA: adjA, adjH: adjH, matchup: mu, form: fm, market: hasMkt ? o.marketHomeMargin : null,
             final: final, weights: used, homeWinProb: winProb(final, D.meta.win_prob_sd),
             matchupLo: percentile(draws, 0.1), matchupHi: percentile(draws, 0.9), draws: draws };
  }

  // Edge for one cell: offense rating + defense allowed rating (both relative to the league average in that cell).
  // Positive favors the offense. Negative favors the defense.
  function edgeTable(D, offTeam, defTeam, keys, offKey, defKey) {
    var O = D.teams[offTeam][offKey], F = D.teams[defTeam][defKey];
    return keys.map(function (k) {
      var o = O[k] || [0, 0], d = F[k] || [0, 0];
      return { key: k, off_n: o[0], off_rel: o[1], def_n: d[0], def_rel: d[1], edge: o[1] + d[1], n: Math.min(o[0], d[0]) };
    });
  }

  var API = { erf: erf, winProb: winProb, qbAdjust: qbAdjust, matchupModel: matchupModel, formModel: formModel, predict: predict, edgeTable: edgeTable };
  if (typeof module !== 'undefined' && module.exports) module.exports = API; else root.MatchupCalc = API;
})(typeof window !== 'undefined' ? window : this);
