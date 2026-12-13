(function () {
  'use strict';

  var GOOD = '#2EE6A6';
  var BAD = '#F5653B';
  var GOLD = '#E5B85C';
  var MINUS = '−';
  var VER = (document.body && document.body.getAttribute('data-v')) || '5';

  var D = null;
  var WEEK_CACHE = {};
  var PLAYER_CACHE = {};

  var S = {
    view: 'off',       // 'off' | 'def' | 'teams'
    scope: 'whole',    // 'whole' | 'comp'
    pos: 'ALL',
    team: 'ALL',
    week: 'season',    // 'season' | number
    minPlays: 25,
    minUserSet: false,
    q: '',
    sortKey: 'epa_play',
    sortDir: 'desc',
    teamSortKey: 'net_epa',
    teamSortDir: 'desc',
    drawer: null,      // { id, side, data, activeGame }
    logDesc: true
  };

  var $ = function (sel) { return document.querySelector(sel); };
  var esc = function (s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  };
  var sgn = function (v, d) {
    if (v == null || isNaN(v)) return '—';
    d = d == null ? 3 : d;
    return (v >= 0 ? '+' : MINUS) + Math.abs(v).toFixed(d);
  };
  var pct = function (v, d) {
    if (v == null || isNaN(v)) return '—';
    return (v * 100).toFixed(d == null ? 1 : d) + '%';
  };
  var num = function (v, d) {
    if (v == null || isNaN(v)) return '—';
    return d == null ? String(v) : Number(v).toFixed(d);
  };

  /* Team color luminance guard on #07080A */
  function hexRGB(h) { return [1, 3, 5].map(function (i) { return parseInt(h.substr(i, 2), 16); }); }
  function rgbHex(a) {
    return '#' + a.map(function (v) { return Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, '0'); }).join('');
  }
  function liftColor(hex) {
    if (!hex || hex.length < 7) return '#8B949E';
    var rgb = hexRGB(hex);
    var lum = 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2];
    if (lum >= 102) return hex;
    var t = Math.min(0.68, (108 - lum) / (230 - lum));
    var target = [220, 228, 240];
    return rgbHex([
      rgb[0] + (target[0] - rgb[0]) * t,
      rgb[1] + (target[1] - rgb[1]) * t,
      rgb[2] + (target[2] - rgb[2]) * t
    ]);
  }

  /* Column index helpers */
  var OFF_IDX = {};
  var DEF_IDX = {};
  var TOFF_IDX = {};
  var TDEF_IDX = {};
  function buildIndexes() {
    D.off_cols.forEach(function (c, i) { OFF_IDX[c] = i; });
    D.def_cols.forEach(function (c, i) { DEF_IDX[c] = i; });
    D.team_off_cols.forEach(function (c, i) { TOFF_IDX[c] = i; });
    D.team_def_cols.forEach(function (c, i) { TDEF_IDX[c] = i; });
  }

  function effectiveMinPlays() {
    if (S.minUserSet) return S.minPlays;
    return (S.team !== 'ALL' || S.week !== 'season') ? 1 : 25;
  }

  function defaultSortForView(view) {
    if (view === 'def') return { key: 'epa_play', dir: 'asc' }; // negative = better defense
    if (view === 'off') return { key: 'epa_play', dir: 'desc' };
    return { key: 'net_epa', dir: 'desc' };
  }

  /* ---------- Top Controls & 32-Team Strip ---------- */
  function renderTeamStrip() {
    var keys = Object.keys(D.teams).sort();
    var allHtml = '<button type="button" class="tm-chip' + (S.team === 'ALL' ? ' on' : '') + '" data-tm="ALL" style="' +
      (S.team === 'ALL' ? 'border-top-color:' + GOOD : '') + '">' +
      '<span class="tm-abbr">ALL 32</span><span class="tm-val">' + D.meta.season + ' NFL</span></button>';

    var chips = keys.map(function (k) {
      var t = D.teams[k];
      var col = liftColor(t.color);
      var on = S.team === k;
      var oArr = t[S.scope].off;
      var dArr = t[S.scope].def;
      var epa = S.view === 'def' ? dArr[TDEF_IDX.epa_play] : oArr[TOFF_IDX.epa_play];
      return '<button type="button" class="tm-chip' + (on ? ' on' : '') + '" data-tm="' + k + '" style="' +
        (on ? 'border-top-color:' + col : '') + '">' +
        '<span class="tm-abbr" style="color:' + (on ? col : '') + '">' + k + '</span>' +
        '<span class="tm-val">' + sgn(epa, 2) + '</span></button>';
    }).join('');
    $('#teamStrip').innerHTML = allHtml + chips;
    var active = $('#teamStrip .tm-chip.on');
    if (active && active.scrollIntoView) {
      active.scrollIntoView({ behavior: 'smooth', inline: 'center', block: 'nearest' });
    }
  }

  function renderIntroStats() {
    var M = D.meta;
    $('#metaLine').textContent = M.season + ' REGULAR SEASON · THROUGH WEEK ' + M.through_week + ' · UPDATED ' + M.generated;
    var plays = S.scope === 'whole' ? M.total_plays_whole : M.total_plays_comp;
    $('#leagueSummary').innerHTML =
      '<div class="istat"><div class="ik">OFF PLAYERS</div><div class="iv">' + M.off_count + '</div><div class="is">QB · RB · WR · TE</div></div>' +
      '<div class="istat"><div class="ik">DEF PLAYERS</div><div class="iv">' + M.def_count + '</div><div class="is">INVOLVED PLAYS</div></div>' +
      '<div class="istat"><div class="ik">SCRIMMAGE PLAYS</div><div class="iv">' + plays.toLocaleString() + '</div><div class="is">' + (S.scope === 'whole' ? 'Whole game' : '5–95% WP') + '</div></div>';
  }

  function renderPosPills() {
    var list = S.view === 'def' ? ['ALL', 'DL/EDGE', 'LB', 'CB', 'S'] : ['ALL', 'QB', 'RB', 'WR', 'TE'];
    if (list.indexOf(S.pos) === -1) S.pos = 'ALL';
    var wrap = $('#posPills');
    if (S.view === 'teams') {
      wrap.innerHTML = '<span class="mono muted" style="font-size:11px;padding:4px 6px">32-TEAM LEAGUE MATRIX</span>';
      return;
    }
    wrap.innerHTML = list.map(function (p) {
      return '<button type="button" class="pos-pill' + (S.pos === p ? ' on' : '') + '" data-pos="' + p + '">' + p + '</button>';
    }).join('');
  }

  function fillFilterSelects() {
    var wOpts = ['<option value="season">Full Season (Wk 1–' + D.meta.through_week + ')</option>'];
    for (var w = D.meta.through_week; w >= 1; w--) {
      wOpts.push('<option value="' + w + '">Week ' + w + ' Only</option>');
    }
    $('#weekSel').innerHTML = wOpts.join('');
    $('#weekSel').value = String(S.week);

    var mins = [1, 10, 25, 50, 100];
    $('#minPlaysSel').innerHTML = mins.map(function (m) {
      return '<option value="' + m + '">Min ' + m + '+ plays</option>';
    }).join('');
    $('#minPlaysSel').value = String(effectiveMinPlays());
  }

  function renderHonestyBar() {
    var bar = $('#honestyBar');
    var recLegend = S.week === 'season'
      ? '<div class="rec-legend"><span><strong>L3G TREND</strong> (3-game slope):</span>' +
        '<span><i class="key-dot good"></i>Rising (≥ +0.04/g)</span>' +
        '<span><i class="key-dot warn"></i>Steady</span>' +
        '<span><i class="key-dot bad"></i>Cooling (≤ −0.04/g)</span>' +
        '<span class="c-mute">·</span>' +
        '<span><strong>LAST G</strong> vs Season Avg (±0.05 EPA/p)</span></div>'
      : '';
    if (S.view === 'def') {
      bar.className = 'honesty-bar def-mode';
      bar.innerHTML = '<span><strong>DEFENSE EFFICIENCY (INVOLVED PLAYS):</strong> Public nflverse PBP tracks defenders on plays where they log a tackle, sack, QB hit, TFL, PBU, INT, or FF (snap-level coverage targets are not public). <strong>Negative EPA (−) = stronger defensive impact</strong>; Stop % = offense failure rate.</span>' + recLegend;
    } else if (S.view === 'teams') {
      bar.className = 'honesty-bar';
      bar.innerHTML = '<span><strong>32-TEAM MATRIX:</strong> Offense EPA (+) helps the offense; Defense EPA allowed (−) helps the defense; Net EPA = Off EPA/Play minus Def EPA/Play. Click any team to inspect its full roster.</span>' + recLegend;
    } else {
      bar.className = 'honesty-bar';
      bar.innerHTML = '<span><strong>OFFENSE EFFICIENCY:</strong> Positive EPA (+) favors the offense. Dropbacks include sacks and QB scrambles; <strong>EPA/Catch</strong> measures completed receptions only. Click any player for position percentiles and every-game logs.</span>' + recLegend;
    }
  }

  /* ---------- Recency Snapshot Helpers (L3G + Last Game) ---------- */
  var COL_HEX = { 'c-good': GOOD, 'c-warn': GOLD, 'c-bad': BAD };

  function trendInfo(slope, nGames) {
    if (nGames == null || nGames < 2 || slope == null) return { cls: 'c-warn', arrow: '→' };
    if (slope >= 0.04) return { cls: 'c-good', arrow: '↗' };
    if (slope <= -0.04) return { cls: 'c-bad', arrow: '↘' };
    return { cls: 'c-warn', arrow: '→' };
  }

  function lastGameInfo(lastEpa, seasonEpa, isDef, gp) {
    if (lastEpa == null) return { cls: 'c-mute', delta: null };
    if (gp != null && gp <= 1 || seasonEpa == null) return { cls: 'c-warn', delta: 0 };
    var delta = isDef ? -(lastEpa - seasonEpa) : (lastEpa - seasonEpa);
    var cls = delta >= 0.05 ? 'c-good' : delta <= -0.05 ? 'c-bad' : 'c-warn';
    return { cls: cls, delta: delta };
  }

  function renderL3Cell(rec) {
    if (!rec || rec[0] == null) return '<td>—</td>';
    var l3 = rec[0], slope = rec[2], seq = rec[3] || [];
    var ti = trendInfo(slope, seq.length);
    var seqStr = seq.map(function (v) { return v == null ? '—' : sgn(v, 2); }).join(' / ');
    return '<td><div class="rec-cell"><span class="rec-val ' + ti.cls + '">' + sgn(l3) + ' ' + ti.arrow + '</span>' +
      '<span class="rec-seq">' + seqStr + '</span></div></td>';
  }

  function renderLastCell(rec, seasonEpa, isDef, gp) {
    if (!rec || rec[4] == null) return '<td>—</td>';
    var lastEpa = rec[4], wk = rec[6], opp = rec[7];
    var li = lastGameInfo(lastEpa, seasonEpa, isDef, gp);
    var dTag = li.delta == null || gp <= 1 ? '' : ' · ' + (li.delta >= 0 ? '▲' : '▼') + Math.abs(li.delta).toFixed(2);
    return '<td><div class="rec-cell"><span class="rec-val ' + li.cls + '">' + sgn(lastEpa) + '</span>' +
      '<span class="rec-seq">W' + wk + ' ' + esc(opp) + dTag + '</span></div></td>';
  }

  function renderYdsPgCell(yrec) {
    if (!yrec || yrec[2] == null) return '<td>—</td>';
    return '<td>' + num(yrec[2], 1) + '</td>';
  }

  function renderL3YdsCell(yrec) {
    if (!yrec || yrec[0] == null) return '<td>—</td>';
    var gTag = yrec[4] ? (yrec[4] + 'G') : '';
    return '<td><div class="rec-cell"><span class="rec-val">' + num(yrec[0], 1) + '</span>' +
      (gTag ? '<span class="rec-seq">' + gTag + '</span>' : '') + '</div></td>';
  }

  function renderLastYdsCell(yrec) {
    if (!yrec || yrec[1] == null) return '<td>—</td>';
    var sub = yrec[5] != null ? ('W' + yrec[5] + (yrec[6] ? ' ' + esc(yrec[6]) : '')) : '';
    return '<td><div class="rec-cell"><span class="rec-val">' + yrec[1] + '</span>' +
      (sub ? '<span class="rec-seq">' + sub + '</span>' : '') + '</div></td>';
  }

  function teamRecency(teamObj, scope, side) {
    var wks = teamObj.by_week || [];
    if (!wks.length) return null;
    var last3 = wks.slice(-3);
    var idx = side === 'off' ? TOFF_IDX : TDEF_IDX;
    var sumP = 0, sumE = 0, seq = [];
    last3.forEach(function (wk) {
      var arr = wk[scope][side];
      var pl = arr[idx.plays] || 0;
      var te = arr[idx.total_epa] || 0;
      sumP += pl;
      sumE += te;
      seq.push(arr[idx.epa_play] == null ? null : Number(arr[idx.epa_play].toFixed(2)));
    });
    var l3Epa = sumP > 0 ? Number((sumE / sumP).toFixed(3)) : null;
    var trend = 0;
    if (seq.length >= 2 && seq[0] != null && seq[seq.length - 1] != null) {
      var fv = side === 'def' ? -seq[0] : seq[0];
      var lv = side === 'def' ? -seq[seq.length - 1] : seq[seq.length - 1];
      trend = Number(((lv - fv) / (seq.length - 1)).toFixed(3));
    }
    var lw = wks[wks.length - 1];
    var lArr = lw[scope][side];
    return [l3Epa, sumP, trend, seq, lArr[idx.epa_play], lArr[idx.plays], lw.w, lw.opp];
  }

  /* ---------- Team Efficiency Dossier Banner ---------- */
  function teamRank(tm, side, idx) {
    var keys = Object.keys(D.teams);
    var val = D.teams[tm][S.scope][side][idx];
    var better = 0;
    keys.forEach(function (k) {
      var v = D.teams[k][S.scope][side][idx];
      if (side === 'off' ? v > val : v < val) better++;
    });
    return '#' + String(better + 1).padStart(2, '0');
  }

  function renderTeamDossier() {
    var box = $('#teamDossier');
    if (S.team === 'ALL') {
      box.hidden = true;
      box.innerHTML = '';
      return;
    }
    box.hidden = false;
    var t = D.teams[S.team];
    var col = liftColor(t.color);
    var o = t[S.scope].off;
    var d = t[S.scope].def;
    var oEpa = o[TOFF_IDX.epa_play], dEpa = d[TDEF_IDX.epa_play];
    var oSucc = o[TOFF_IDX.succ], dStop = d[TDEF_IDX.stop_rate];

    /* Weekly sparkline SVG */
    var wks = t.by_week;
    var W = 560, H = 132, padL = 32, padR = 10, topY = 20, botY = 100;
    var midY = (topY + botY) / 2;
    var maxE = 0.28;
    wks.forEach(function (wk) {
      var vo = wk[S.scope].off[TOFF_IDX.epa_play] || 0;
      var vd = wk[S.scope].def[TDEF_IDX.epa_play] || 0;
      maxE = Math.max(maxE, Math.abs(vo), Math.abs(vd));
    });
    var slotW = (W - padL - padR) / Math.max(1, wks.length);
    var bw = Math.max(8, Math.min(20, slotW * 0.34));

    var barsSvg = wks.map(function (wk, i) {
      var cx = padL + i * slotW + slotW / 2;
      var vo = wk[S.scope].off[TOFF_IDX.epa_play] || 0;
      var vd = wk[S.scope].def[TDEF_IDX.epa_play] || 0;
      var ho = Math.max(2, Math.abs(vo) / maxE * (midY - topY));
      var hd = Math.max(2, Math.abs(vd) / maxE * (midY - topY));
      var yo = vo >= 0 ? midY - ho : midY;
      var yd = vd <= 0 ? midY - hd : midY; // Defense negative EPA allowed points UP (good)!
      var activeWk = Number(S.week) === wk.w;
      var wl = wk.pf != null && wk.pa != null ? (wk.pf > wk.pa ? 'W' : wk.pf < wk.pa ? 'L' : 'T') : '';
      return '<g class="wk-bar-hit" data-wk="' + wk.w + '" role="button" tabindex="0" aria-label="Filter to Week ' + wk.w + ' vs ' + wk.opp + '">' +
        '<rect class="wk-bg" x="' + (cx - slotW / 2 + 1).toFixed(1) + '" y="4" width="' + (slotW - 2).toFixed(1) + '" height="' + (H - 8) + '" fill="' + (activeWk ? 'rgba(46,230,166,0.12)' : 'transparent') + '"/>' +
        '<rect x="' + (cx - bw - 1).toFixed(1) + '" y="' + yo.toFixed(1) + '" width="' + bw.toFixed(1) + '" height="' + ho.toFixed(1) + '" fill="' + (vo >= 0 ? GOOD : BAD) + '" opacity="0.9"/>' +
        '<rect x="' + (cx + 1).toFixed(1) + '" y="' + yd.toFixed(1) + '" width="' + bw.toFixed(1) + '" height="' + hd.toFixed(1) + '" fill="' + (vd <= 0 ? '#58A6FF' : BAD) + '" opacity="0.78"/>' +
        '<text x="' + cx.toFixed(1) + '" y="114" font-family="JetBrains Mono, monospace" font-size="8.5" fill="' + (activeWk ? GOOD : '#9DA5B4') + '" text-anchor="middle">W' + wk.w + '</text>' +
        '<text x="' + cx.toFixed(1) + '" y="125" font-family="JetBrains Mono, monospace" font-size="7.5" fill="#646D7E" text-anchor="middle">' + (wl ? wl + ' ' : '') + (wk.home ? '' : '@') + wk.opp + '</text>' +
        '</g>';
    }).join('');

    var svg = '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + esc(t.name) + ' weekly efficiency">' +
      '<line x1="' + padL + '" x2="' + (W - padR) + '" y1="' + midY + '" y2="' + midY + '" stroke="#2A303E" stroke-width="1.2"/>' +
      '<text x="' + (padL - 5) + '" y="' + (topY + 4) + '" font-family="JetBrains Mono, monospace" font-size="8" fill="#646D7E" text-anchor="end">+' + maxE.toFixed(2) + '</text>' +
      '<text x="' + (padL - 5) + '" y="' + (midY + 3) + '" font-family="JetBrains Mono, monospace" font-size="8" fill="#9DA5B4" text-anchor="end">0.00</text>' +
      '<text x="' + (padL - 5) + '" y="' + (botY) + '" font-family="JetBrains Mono, monospace" font-size="8" fill="#646D7E" text-anchor="end">' + MINUS + maxE.toFixed(2) + '</text>' +
      barsSvg + '</svg>';

    var oRec = teamRecency(t, S.scope, 'off');
    var dRec = teamRecency(t, S.scope, 'def');
    var oTi = oRec ? trendInfo(oRec[2], oRec[3].length) : { cls: 'c-mute', arrow: '' };
    var dTi = dRec ? trendInfo(dRec[2], dRec[3].length) : { cls: 'c-mute', arrow: '' };
    var oLi = oRec ? lastGameInfo(oRec[4], oEpa, false, t.gp) : { cls: 'c-mute', delta: null };
    var dLi = dRec ? lastGameInfo(dRec[4], dEpa, true, t.gp) : { cls: 'c-mute', delta: null };
    var oSeq = oRec ? oRec[3].map(function (v) { return v == null ? '—' : sgn(v, 2); }).join(' / ') : '—';
    var dSeq = dRec ? dRec[3].map(function (v) { return v == null ? '—' : sgn(v, 2); }).join(' / ') : '—';

    box.innerHTML =
      '<div>' +
      '<div class="td-head"><div><h2 class="td-name">' + esc(t.name) + '</h2><i class="td-rule" style="background:' + col + '"></i></div>' +
      '<button type="button" class="micro-btn" id="clearTeamBtn">All 32 Teams</button></div>' +
      '<div class="td-kpis">' +
      '<div class="td-kpi"><div class="k">OFF EPA/PLAY</div><div class="v ' + (oEpa >= 0 ? 'c-good' : 'c-bad') + '">' + sgn(oEpa) + '</div><div class="r">Rank ' + teamRank(S.team, 'off', TOFF_IDX.epa_play) + ' · Succ ' + pct(oSucc) + '</div></div>' +
      '<div class="td-kpi"><div class="k">OFF L3G ' + oTi.arrow + '</div><div class="v ' + oTi.cls + '">' + (oRec ? sgn(oRec[0]) : '—') + '</div><div class="r">' + oSeq + '</div></div>' +
      '<div class="td-kpi"><div class="k">OFF LAST GAME</div><div class="v ' + oLi.cls + '">' + (oRec ? sgn(oRec[4]) : '—') + '</div><div class="r">' + (oRec ? 'W' + oRec[6] + ' ' + oRec[7] + ' · Pass ' + sgn(o[TOFF_IDX.epa_db], 2) : '—') + '</div></div>' +
      '<div class="td-kpi"><div class="k">DEF EPA/PLAY</div><div class="v ' + (dEpa <= 0 ? 'c-good' : 'c-bad') + '">' + sgn(dEpa) + '</div><div class="r">Rank ' + teamRank(S.team, 'def', TDEF_IDX.epa_play) + ' · Stop ' + pct(dStop) + '</div></div>' +
      '<div class="td-kpi"><div class="k">DEF L3G ' + dTi.arrow + '</div><div class="v ' + dTi.cls + '">' + (dRec ? sgn(dRec[0]) : '—') + '</div><div class="r">' + dSeq + '</div></div>' +
      '<div class="td-kpi"><div class="k">DEF LAST GAME</div><div class="v ' + dLi.cls + '">' + (dRec ? sgn(dRec[4]) : '—') + '</div><div class="r">' + (dRec ? 'W' + dRec[6] + ' ' + dRec[7] + ' · ' + d[TDEF_IDX.takeaways] + ' TK' : '—') + '</div></div>' +
      '</div></div>' +
      '<div class="td-chart-box">' +
      '<div class="td-chart-head"><span>WEEKLY TEAM EFFICIENCY (CLICK WEEK TO FILTER)</span><span><span style="color:' + GOOD + '">■</span> OFF EPA &nbsp; <span style="color:#58A6FF">■</span> DEF GOOD / <span style="color:' + BAD + '">■</span> POOR</span></div>' +
      svg + '</div>';
  }

  /* ---------- Leaderboard ---------- */
  function epaInlineBar(val, maxScale, isDef) {
    if (val == null || isNaN(val)) return '—';
    var good = isDef ? val <= 0 : val >= 0;
    /* Visually pull Mint right when good, Coral left when bad */
    var signedVisual = isDef ? -val : val;
    var w = Math.min(50, Math.abs(signedVisual) / maxScale * 50);
    var style = (signedVisual >= 0 ? 'left:50%;background:' + GOOD : 'right:50%;background:' + BAD) + ';width:' + Math.max(1.5, w).toFixed(1) + '%';
    return '<div class="epa-wrap"><div class="epa-bar"><span class="epa-bar-mid"></span><span class="epa-bar-fill" style="' + style + '"></span></div>' +
      '<span class="' + (good ? 'c-good' : 'c-bad') + '">' + sgn(val) + '</span></div>';
  }

  function currentPlayerRows() {
    var isSeason = S.week === 'season';
    var side = S.view === 'def' ? 'def' : 'off';
    var idxMap = side === 'off' ? OFF_IDX : DEF_IDX;
    var rows = [];

    if (isSeason) {
      var list = side === 'off' ? D.off_players : D.def_players;
      var recKey = S.scope === 'comp' ? 'rec_comp' : 'rec_whole';
      var ydsKey = S.scope === 'comp' ? 'yds_comp' : 'yds_whole';
      list.forEach(function (p) {
        var arr = p[S.scope];
        if (!arr) return;
        rows.push({
          id: p.id, name: p.name, short: p.short, pos: p.pos, grp: p.grp,
          num: p.num, team: p.team, gp: p.gp, opp: null, home: null, stats: arr,
          rec: p[recKey] || null,
          ydsRec: side === 'off' ? (p[ydsKey] || null) : null
        });
      });
    } else {
      var wkObj = WEEK_CACHE[Number(S.week)];
      if (!wkObj) return [];
      var wList = wkObj[side][S.scope] || [];
      var nStatCols = side === 'off' ? D.off_cols.length : D.def_cols.length;
      wList.forEach(function (r) {
        rows.push({
          id: r[0], name: r[1], short: r[2], pos: r[3], grp: r[4],
          num: r[5], team: r[6], opp: r[7], home: r[8], gid: r[9],
          gp: 1, stats: r.slice(10, 10 + nStatCols), rec: null,
          ydsRec: side === 'off' ? (r[10 + nStatCols] || null) : null
        });
      });
    }

    var minP = effectiveMinPlays();
    var q = S.q.trim().toLowerCase();
    rows = rows.filter(function (r) {
      if (S.team !== 'ALL' && r.team !== S.team) return false;
      if (S.pos !== 'ALL' && r.grp !== S.pos) return false;
      if (side === 'def' && S.pos === 'ALL' && r.grp === 'ST/OFF' && !q) return false;
      if (r.stats[idxMap.plays] < minP) return false;
      if (q) {
        var hay = (r.name + ' ' + r.short + ' ' + r.team + ' ' + r.pos).toLowerCase();
        if (hay.indexOf(q) === -1) return false;
      }
      return true;
    });

    var sk = S.sortKey;
    var dir = S.sortDir === 'asc' ? 1 : -1;
    var colIdx = idxMap[sk] != null ? idxMap[sk] : 0;
    rows.sort(function (a, b) {
      var va, vb;
      if (sk === '_l3') {
        va = a.rec ? a.rec[0] : null;
        vb = b.rec ? b.rec[0] : null;
      } else if (sk === '_last') {
        va = a.rec ? a.rec[4] : null;
        vb = b.rec ? b.rec[4] : null;
      } else if (sk === '_l3_yds') {
        va = a.ydsRec ? a.ydsRec[0] : null;
        vb = b.ydsRec ? b.ydsRec[0] : null;
      } else if (sk === '_last_yds') {
        va = a.ydsRec ? a.ydsRec[1] : null;
        vb = b.ydsRec ? b.ydsRec[1] : null;
      } else if (sk === '_yds_pg') {
        va = a.ydsRec ? a.ydsRec[2] : null;
        vb = b.ydsRec ? b.ydsRec[2] : null;
      } else {
        va = a.stats[colIdx];
        vb = b.stats[colIdx];
      }
      if (va == null && vb == null) return 0;
      if (va == null) return 1;
      if (vb == null) return -1;
      if (va !== vb) return (va - vb) * dir;
      return b.stats[0] - a.stats[0];
    });
    return rows;
  }

  function renderWeekGamesStrip() {
    var box = $('#weekGamesStrip');
    if (S.week === 'season' || !WEEK_CACHE[Number(S.week)]) {
      box.hidden = true;
      box.innerHTML = '';
      return;
    }
    var wkObj = WEEK_CACHE[Number(S.week)];
    box.hidden = false;
    box.innerHTML = wkObj.games.map(function (g) {
      return '<div class="wg-card"><b>' + g.away + ' ' + g.away_score + '</b> @ <b>' + g.home + ' ' + g.home_score + '</b></div>';
    }).join('');
  }

  function renderBoard() {
    renderWeekGamesStrip();

    if (S.view === 'teams') {
      renderTeamsBoard();
      return;
    }

    var side = S.view === 'def' ? 'def' : 'off';
    var I = side === 'off' ? OFF_IDX : DEF_IDX;
    var rows = currentPlayerRows();
    var minP = effectiveMinPlays();
    var tfText = S.week === 'season' ? 'Season (Wk 1–' + D.meta.through_week + ')' : 'Week ' + S.week;
    $('#boardCount').textContent = rows.length + ' ' + (side === 'off' ? 'OFFENSIVE' : 'DEFENSIVE') + ' PLAYERS · ' + tfText.toUpperCase() + ' · MIN ' + minP + ' PLAYS';

    var isSeason = S.week === 'season';
    var recCols = isSeason ? [{ k: '_l3', lbl: 'L3G EPA' }, { k: '_last', lbl: 'LAST G' }] : [];
    var offCols = [
      { k: '_rk', lbl: 'RK', nosort: true },
      { k: '_pl', lbl: 'PLAYER', nosort: true },
      { k: 'plays', lbl: 'PLAYS' },
      { k: 'epa_play', lbl: 'EPA/PLAY' }
    ].concat(recCols).concat([
      { k: 'total_epa', lbl: 'TOT EPA' },
      { k: 'succ', lbl: 'SUCC %' },
      { k: 'epa_db', lbl: 'EPA/DB', hiPos: 'QB' },
      { k: 'epa_rush', lbl: 'EPA/RUSH', hiPos: 'RB' },
      { k: 'epa_tgt', lbl: 'EPA/TGT', hiPos: 'WR' },
      { k: 'epa_catch', lbl: 'EPA/CATCH', hiPos: 'TE' },
      { k: 'expl', lbl: 'EXPL %' },
      { k: 'yards', lbl: 'YDS' },
      { k: '_yds_pg', lbl: 'YDS/G' },
      { k: '_l3_yds', lbl: 'L3G YDS/G' },
      { k: '_last_yds', lbl: 'LAST G YDS' },
      { k: 'tds', lbl: 'TD' }
    ]);
    var defCols = [
      { k: '_rk', lbl: 'RK', nosort: true },
      { k: '_pl', lbl: 'PLAYER', nosort: true },
      { k: 'plays', lbl: 'PLAYS' },
      { k: 'epa_play', lbl: 'EPA/PLAY' }
    ].concat(recCols).concat([
      { k: 'total_epa', lbl: 'TOT EPA' },
      { k: 'stop_rate', lbl: 'STOP %' },
      { k: 'epa_pass', lbl: 'PASS EPA' },
      { k: 'epa_run', lbl: 'RUN EPA' },
      { k: 'sacks', lbl: 'SACK' },
      { k: 'qb_hits', lbl: 'HIT' },
      { k: 'tfl', lbl: 'TFL' },
      { k: 'pbu', lbl: 'PBU' },
      { k: 'ints', lbl: 'INT' },
      { k: 'tackles', lbl: 'TKL' }
    ]);

    var cols = side === 'off' ? offCols : defCols;
    var thead = '<thead><tr>' + cols.map(function (c) {
      var sorted = S.sortKey === c.k;
      var arrow = sorted ? (S.sortDir === 'desc' ? ' ▼' : ' ▲') : '';
      var hi = c.hiPos && (S.pos === c.hiPos || (S.pos === 'TE' && c.k === 'epa_tgt')) ? ' col-hi' : '';
      return '<th class="' + (sorted ? 'sorted' : '') + hi + '" ' + (c.nosort ? '' : 'data-sort="' + c.k + '"') + '>' + c.lbl + arrow + '</th>';
    }).join('') + '</tr></thead>';

    var scale = 0.45;
    var tbody = '<tbody>' + (rows.length ? rows.map(function (r, idx) {
      var st = r.stats;
      var tCol = liftColor((D.teams[r.team] || {}).color || '#8B949E');
      var subMeta = (r.num ? '#' + r.num + ' · ' : '') + r.pos + ' · ' + r.team +
        (r.opp ? (' · ' + (r.home ? 'vs ' : '@ ') + r.opp) : (' · ' + r.gp + 'G'));
      var plCell = '<td><div class="pl-cell"><i class="pl-pip" style="background:' + tCol + '"></i><div class="pl-main">' +
        '<span class="pl-name">' + esc(r.name) + '</span><span class="pl-sub">' + esc(subMeta) + '</span></div></div></td>';
      var recHtml = isSeason ? (renderL3Cell(r.rec) + renderLastCell(r.rec, st[I.epa_play], side === 'def', r.gp)) : '';

      if (side === 'off') {
        var tot = st[I.total_epa];
        return '<tr data-pid="' + esc(r.id) + '" data-side="off" tabindex="0">' +
          '<td class="c-mute">' + (idx + 1) + '</td>' +
          plCell +
          '<td>' + st[I.plays] + '</td>' +
          '<td class="epa-cell">' + epaInlineBar(st[I.epa_play], scale, false) + '</td>' +
          recHtml +
          '<td class="' + (tot >= 0 ? 'c-good' : 'c-bad') + '">' + sgn(tot, 1) + '</td>' +
          '<td>' + pct(st[I.succ]) + '</td>' +
          '<td>' + sgn(st[I.epa_db]) + '</td>' +
          '<td>' + sgn(st[I.epa_rush]) + '</td>' +
          '<td>' + sgn(st[I.epa_tgt]) + '</td>' +
          '<td>' + sgn(st[I.epa_catch]) + '</td>' +
          '<td>' + pct(st[I.expl]) + '</td>' +
          '<td>' + st[I.yards] + '</td>' +
          renderYdsPgCell(r.ydsRec) +
          renderL3YdsCell(r.ydsRec) +
          renderLastYdsCell(r.ydsRec) +
          '<td>' + st[I.tds] + '</td>' +
          '</tr>';
      } else {
        var dtot = st[I.total_epa];
        return '<tr data-pid="' + esc(r.id) + '" data-side="def" tabindex="0">' +
          '<td class="c-mute">' + (idx + 1) + '</td>' +
          plCell +
          '<td>' + st[I.plays] + '</td>' +
          '<td class="epa-cell">' + epaInlineBar(st[I.epa_play], scale, true) + '</td>' +
          recHtml +
          '<td class="' + (dtot <= 0 ? 'c-good' : 'c-bad') + '">' + sgn(dtot, 1) + '</td>' +
          '<td>' + pct(st[I.stop_rate]) + '</td>' +
          '<td>' + sgn(st[I.epa_pass]) + '</td>' +
          '<td>' + sgn(st[I.epa_run]) + '</td>' +
          '<td>' + num(st[I.sacks], 1) + '</td>' +
          '<td>' + st[I.qb_hits] + '</td>' +
          '<td>' + st[I.tfl] + '</td>' +
          '<td>' + st[I.pbu] + '</td>' +
          '<td>' + st[I.ints] + '</td>' +
          '<td>' + st[I.tackles] + '</td>' +
          '</tr>';
      }
    }).join('') : '<tr><td colspan="' + cols.length + '" class="empty-row">No players match the current filters. Try lowering Min Plays or clearing your search.</td></tr>') + '</tbody>';

    $('#boardTbl').innerHTML = thead + tbody;
    rebuildStickyHeader();
  }

  function renderTeamsBoard() {
    var keys = Object.keys(D.teams);
    var q = S.q.trim().toLowerCase();
    var isSeason = S.week === 'season';
    var list = keys.map(function (k) {
      var t = D.teams[k];
      var o, d, gp = t.gp, oRec = null, dRec = null;
      if (isSeason) {
        o = t[S.scope].off;
        d = t[S.scope].def;
        oRec = teamRecency(t, S.scope, 'off');
        dRec = teamRecency(t, S.scope, 'def');
      } else {
        var wkObj = t.by_week.find(function (w) { return w.w === Number(S.week); });
        if (!wkObj) return null;
        o = wkObj[S.scope].off;
        d = wkObj[S.scope].def;
        gp = 1;
      }
      var offEpa = o[TOFF_IDX.epa_play] || 0;
      var defEpa = d[TDEF_IDX.epa_play] || 0;
      return {
        team: k,
        name: t.name,
        color: t.color,
        gp: gp,
        off_epa: offEpa,
        off_l3: oRec ? oRec[0] : null,
        off_last: oRec ? oRec[4] : null,
        off_rec: oRec,
        off_pass: o[TOFF_IDX.epa_db],
        off_rush: o[TOFF_IDX.epa_rush],
        off_succ: o[TOFF_IDX.succ],
        def_epa: defEpa,
        def_l3: dRec ? dRec[0] : null,
        def_last: dRec ? dRec[4] : null,
        def_rec: dRec,
        def_pass: d[TDEF_IDX.epa_db],
        def_rush: d[TDEF_IDX.epa_rush],
        stop_rate: d[TDEF_IDX.stop_rate],
        net_epa: offEpa - defEpa
      };
    }).filter(function (r) {
      if (!r) return false;
      if (q && (r.team + ' ' + r.name).toLowerCase().indexOf(q) === -1) return false;
      return true;
    });

    var sk = S.teamSortKey, dir = S.teamSortDir === 'asc' ? 1 : -1;
    list.sort(function (a, b) {
      var va = a[sk], vb = b[sk];
      if (va == null) return 1;
      if (vb == null) return -1;
      return (va - vb) * dir;
    });

    var tfText = isSeason ? 'Season' : 'Week ' + S.week;
    $('#boardCount').textContent = list.length + ' TEAMS · ' + tfText.toUpperCase() + ' · CLICK A TEAM TO BROWSE ROSTER';

    var cols = [
      { k: '_rk', lbl: 'RK', nosort: true },
      { k: '_tm', lbl: 'TEAM', nosort: true },
      { k: 'gp', lbl: 'GP' },
      { k: 'net_epa', lbl: 'NET EPA/P' },
      { k: 'off_epa', lbl: 'OFF EPA/P' }
    ].concat(isSeason ? [{ k: 'off_l3', lbl: 'OFF L3G' }, { k: 'off_last', lbl: 'OFF LAST' }] : []).concat([
      { k: 'off_pass', lbl: 'OFF PASS' },
      { k: 'off_rush', lbl: 'OFF RUSH' },
      { k: 'off_succ', lbl: 'OFF SUCC' },
      { k: 'def_epa', lbl: 'DEF EPA/P' }
    ]).concat(isSeason ? [{ k: 'def_l3', lbl: 'DEF L3G' }, { k: 'def_last', lbl: 'DEF LAST' }] : []).concat([
      { k: 'def_pass', lbl: 'DEF PASS' },
      { k: 'def_rush', lbl: 'DEF RUSH' },
      { k: 'stop_rate', lbl: 'DEF STOP' }
    ]);
    var thead = '<thead><tr>' + cols.map(function (c) {
      var sorted = S.teamSortKey === c.k;
      var arrow = sorted ? (S.teamSortDir === 'desc' ? ' ▼' : ' ▲') : '';
      return '<th class="' + (sorted ? 'sorted' : '') + '" ' + (c.nosort ? '' : 'data-tsort="' + c.k + '"') + '>' + c.lbl + arrow + '</th>';
    }).join('') + '</tr></thead>';

    var tbody = '<tbody>' + list.map(function (r, idx) {
      var col = liftColor(r.color);
      var offRecHtml = isSeason ? (renderL3Cell(r.off_rec) + renderLastCell(r.off_rec, r.off_epa, false, r.gp)) : '';
      var defRecHtml = isSeason ? (renderL3Cell(r.def_rec) + renderLastCell(r.def_rec, r.def_epa, true, r.gp)) : '';
      return '<tr data-tm-row="' + r.team + '" tabindex="0">' +
        '<td class="c-mute">' + (idx + 1) + '</td>' +
        '<td><div class="pl-cell"><i class="pl-pip" style="background:' + col + '"></i><div class="pl-main"><span class="pl-name">' + esc(r.name) + '</span><span class="pl-sub">' + r.team + '</span></div></div></td>' +
        '<td>' + r.gp + '</td>' +
        '<td class="epa-cell">' + epaInlineBar(r.net_epa, 0.3, false) + '</td>' +
        '<td class="' + (r.off_epa >= 0 ? 'c-good' : 'c-bad') + '">' + sgn(r.off_epa) + '</td>' +
        offRecHtml +
        '<td>' + sgn(r.off_pass) + '</td>' +
        '<td>' + sgn(r.off_rush) + '</td>' +
        '<td>' + pct(r.off_succ) + '</td>' +
        '<td class="' + (r.def_epa <= 0 ? 'c-good' : 'c-bad') + '">' + sgn(r.def_epa) + '</td>' +
        defRecHtml +
        '<td>' + sgn(r.def_pass) + '</td>' +
        '<td>' + sgn(r.def_rush) + '</td>' +
        '<td>' + pct(r.stop_rate) + '</td>' +
        '</tr>';
    }).join('') + '</tbody>';
    $('#boardTbl').innerHTML = thead + tbody;
    rebuildStickyHeader();
  }

  /* ---------- Synced Fixed Column Header Dock ---------- */
  var stickyRaf = 0;
  var syncingScroll = false;

  function syncStickyColWidths() {
    var srcTbl = $('#boardTbl'), dstTbl = $('#stickyHeadTbl');
    if (!srcTbl || !dstTbl) return;
    var srcThs = srcTbl.querySelectorAll('thead th');
    var dstThs = dstTbl.querySelectorAll('thead th');
    if (!srcThs.length || srcThs.length !== dstThs.length) return;
    dstTbl.style.width = srcTbl.getBoundingClientRect().width + 'px';
    for (var i = 0; i < srcThs.length; i++) {
      var w = srcThs[i].getBoundingClientRect().width + 'px';
      dstThs[i].style.width = w;
      dstThs[i].style.minWidth = w;
      dstThs[i].style.maxWidth = w;
    }
  }

  function updateStickyHeaderPosition() {
    var dock = $('#stickyHeadDock'), clip = $('#stickyHeadClip'), wrap = $('#boardWrap');
    var cmd = $('#cmdBar'), srcTbl = $('#boardTbl');
    if (!dock || !clip || !wrap || !cmd || !srcTbl) return;
    var thead = srcTbl.querySelector('thead');
    if (!thead || $('#app').hidden) {
      dock.hidden = true;
      return;
    }
    var cmdBottom = Math.round(cmd.getBoundingClientRect().bottom);
    var wrapRect = wrap.getBoundingClientRect();
    var theadRect = thead.getBoundingClientRect();
    var show = theadRect.top < cmdBottom && wrapRect.bottom > cmdBottom + theadRect.height + 16;
    if (!show) {
      dock.hidden = true;
      return;
    }
    var wasHidden = dock.hidden;
    dock.style.top = cmdBottom + 'px';
    clip.style.marginLeft = wrapRect.left + 'px';
    clip.style.width = wrapRect.width + 'px';
    if (wasHidden) {
      dock.hidden = false;
      syncStickyColWidths();
    }
    syncingScroll = true;
    clip.scrollLeft = wrap.scrollLeft;
    syncingScroll = false;
  }

  function scheduleStickyUpdate() {
    if (stickyRaf) return;
    stickyRaf = requestAnimationFrame(function () {
      stickyRaf = 0;
      updateStickyHeaderPosition();
    });
  }

  function rebuildStickyHeader() {
    var srcThead = $('#boardTbl thead'), dstTbl = $('#stickyHeadTbl'), dock = $('#stickyHeadDock');
    if (!srcThead || !dstTbl || !dock) return;
    dstTbl.innerHTML = '';
    dstTbl.appendChild(srcThead.cloneNode(true));
    syncStickyColWidths();
    updateStickyHeaderPosition();
  }

  /* ---------- Player Efficiency Drawer ---------- */
  function computePercentile(side, grp, idx, val, lowerIsBetter) {
    if (val == null || isNaN(val)) return null;
    var pool = (side === 'off' ? D.off_players : D.def_players).filter(function (p) {
      return p.grp === grp && p[S.scope] && p[S.scope][0] >= 25 && p[S.scope][idx] != null;
    });
    if (pool.length < 6) {
      pool = (side === 'off' ? D.off_players : D.def_players).filter(function (p) {
        return p.grp === grp && p[S.scope] && p[S.scope][0] >= 5 && p[S.scope][idx] != null;
      });
    }
    if (!pool.length) return null;
    var beaten = 0;
    pool.forEach(function (p) {
      var v = p[S.scope][idx];
      if (lowerIsBetter ? v > val : v < val) beaten++;
    });
    return { pct: Math.round((beaten / Math.max(1, pool.length - 1)) * 100), n: pool.length };
  }

  function openPlayerDrawer(pid, sideHint) {
    var key = pid + ':' + (sideHint || 'auto');
    var drawer = $('#drawer'), backdrop = $('#drawerBackdrop');
    drawer.hidden = false;
    backdrop.hidden = false;
    $('#drawerBody').innerHTML = '<div style="padding:24px 0;color:var(--ink2)" class="mono">Loading every-game log…</div>';
    document.body.style.overflow = 'hidden';

    var finish = function (data) {
      S.drawer = { id: pid, side: data.side, data: data, activeGame: null };
      history.replaceState(null, '', '#player/' + data.side + '/' + pid);
      renderDrawer();
    };

    if (PLAYER_CACHE[key]) {
      finish(PLAYER_CACHE[key]);
      return;
    }
    var url = '/api/efficiency/player/' + encodeURIComponent(pid) + '?v=' + encodeURIComponent(VER) + (sideHint ? ('&side=' + sideHint) : '');
    fetch(url)
      .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
      .then(function (j) { PLAYER_CACHE[key] = j; finish(j); })
      .catch(function (e) {
        $('#drawerBody').innerHTML = '<div class="alert-err">Could not load player data (' + esc(e.message) + ').</div>';
      });
  }

  function closeDrawer() {
    $('#drawer').hidden = true;
    $('#drawerBackdrop').hidden = true;
    document.body.style.overflow = '';
    S.drawer = null;
    if (location.hash.indexOf('#player/') === 0) {
      history.replaceState(null, '', '#');
    }
  }

  function renderDrawer() {
    if (!S.drawer) return;
    var d = S.drawer.data, p = d.player, side = d.side;
    var t = D.teams[p.team] || { name: p.team, color: '#8B949E' };
    var col = liftColor(t.color);
    var st = p[S.scope];
    var logs = (d[S.scope] || []).slice();
    var I = side === 'off' ? OFF_IDX : DEF_IDX;

    $('#drawerMeta').textContent = (side === 'off' ? 'OFFENSE' : 'DEFENSE (INVOLVED PLAYS)') + ' · ' + D.meta.season + ' THROUGH WK ' + D.meta.through_week;
    $('#drawerName').textContent = p.name;
    $('#drawerSub').textContent = (p.num ? '#' + p.num + ' · ' : '') + p.pos + ' (' + p.grp + ') · ' + t.name + ' · ' + p.gp + ' games';
    $('#drawerRule').style.background = col;

    var sideBtn = $('#drawerSideBtn');
    sideBtn.hidden = !d.has_other_side;
    sideBtn.textContent = side === 'off' ? 'View Defense Log' : 'View Offense Log';

    $('#drawerScopeTabs').querySelectorAll('button').forEach(function (b) {
      b.classList.toggle('on', b.getAttribute('data-scope') === S.scope);
    });

    if (!st) {
      $('#drawerBody').innerHTML = '<div class="honesty-bar">No plays recorded in the <strong>' + (S.scope === 'comp' ? 'Competitive (5–95% WP)' : 'Whole Game') + '</strong> scope.</div>';
      return;
    }

    /* 1. Role-tailored KPI blocks */
    var kpis = [];
    if (side === 'off') {
      kpis.push({ k: 'EPA / PLAY', v: sgn(st[I.epa_play]), c: st[I.epa_play] >= 0 ? GOOD : BAD, s: st[I.plays] + ' plays' });
      kpis.push({ k: 'TOTAL EPA', v: sgn(st[I.total_epa], 1), c: st[I.total_epa] >= 0 ? GOOD : BAD, s: st[I.yards] + ' yds · ' + st[I.tds] + ' TD' });
      kpis.push({ k: 'SUCCESS %', v: pct(st[I.succ]), c: '#F2F4F8', s: st[I.first_downs] + ' 1st downs · ' + pct(st[I.expl]) + ' expl' });
      if (p.grp === 'QB') {
        kpis.push({ k: 'EPA / DROPBACK', v: sgn(st[I.epa_db]), c: (st[I.epa_db] || 0) >= 0 ? GOOD : BAD, s: st[I.db] + ' db · CPOE ' + (st[I.cpoe] == null ? '—' : sgn(st[I.cpoe], 1)) });
        if (st[I.rushes] > 0) kpis.push({ k: 'EPA / RUSH', v: sgn(st[I.epa_rush]), c: (st[I.epa_rush] || 0) >= 0 ? GOOD : BAD, s: st[I.rushes] + ' rush att' });
      } else if (p.grp === 'RB') {
        kpis.push({ k: 'EPA / RUSH', v: sgn(st[I.epa_rush]), c: (st[I.epa_rush] || 0) >= 0 ? GOOD : BAD, s: st[I.rushes] + ' carries' });
        if (st[I.targets] > 0) {
          kpis.push({ k: 'EPA / TARGET', v: sgn(st[I.epa_tgt]), c: (st[I.epa_tgt] || 0) >= 0 ? GOOD : BAD, s: st[I.rec] + '/' + st[I.targets] + ' rec' });
          kpis.push({ k: 'EPA / CATCH', v: sgn(st[I.epa_catch]), c: (st[I.epa_catch] || 0) >= 0 ? GOOD : BAD, s: 'YAC ' + num(st[I.yac], 1) });
        }
      } else {
        kpis.push({ k: 'EPA / TARGET', v: sgn(st[I.epa_tgt]), c: (st[I.epa_tgt] || 0) >= 0 ? GOOD : BAD, s: st[I.rec] + ' / ' + st[I.targets] + ' rec' });
        kpis.push({ k: 'EPA / CATCH', v: sgn(st[I.epa_catch]), c: (st[I.epa_catch] || 0) >= 0 ? GOOD : BAD, s: 'aDOT ' + num(st[I.adot], 1) + ' · YAC ' + num(st[I.yac], 1) });
      }
    } else {
      kpis.push({ k: 'EPA / PLAY', v: sgn(st[I.epa_play]), c: st[I.epa_play] <= 0 ? GOOD : BAD, s: st[I.plays] + ' involved plays' });
      kpis.push({ k: 'TOTAL EPA', v: sgn(st[I.total_epa], 1), c: st[I.total_epa] <= 0 ? GOOD : BAD, s: 'negative = stronger defense' });
      kpis.push({ k: 'STOP RATE', v: pct(st[I.stop_rate]), c: '#F2F4F8', s: st[I.tackles] + ' tkl · ' + st[I.disruptions] + ' disr' });
      kpis.push({ k: 'PASS vs RUN EPA', v: sgn(st[I.epa_pass], 2), c: (st[I.epa_pass] || 0) <= 0 ? GOOD : BAD, s: 'Run ' + sgn(st[I.epa_run], 2) + ' (' + st[I.pass_plays] + 'p/' + st[I.run_plays] + 'r)' });
    }

    var kpiHtml = (function () {
      var rec = p[S.scope === 'comp' ? 'rec_comp' : 'rec_whole'];
      if (rec) {
        var ti = trendInfo(rec[2], rec[3].length);
        var li = lastGameInfo(rec[4], st[I.epa_play], side === 'def', p.gp);
        var seqStr = rec[3].map(function (v) { return v == null ? '—' : sgn(v, 2); }).join(' / ');
        var dSub = li.delta == null || p.gp <= 1 ? (rec[5] + ' plays') : ((li.delta >= 0 ? '▲' : '▼') + Math.abs(li.delta).toFixed(2) + ' vs avg · ' + rec[5] + ' pl');
        kpis.push({ k: 'L3G SNAPSHOT ' + ti.arrow, v: sgn(rec[0]), c: COL_HEX[ti.cls] || '#F2F4F8', s: seqStr });
        kpis.push({ k: 'LAST G (W' + rec[6] + ' ' + rec[7] + ')', v: sgn(rec[4]), c: COL_HEX[li.cls] || '#F2F4F8', s: dSub });
      }
      return '<div class="d-kpis">' + kpis.map(function (kp) {
        return '<div class="d-kpi"><div class="k">' + kp.k + '</div><div class="v" style="color:' + kp.c + '">' + kp.v + '</div><div class="s">' + kp.s + '</div></div>';
      }).join('') + '</div>';
    })();

    /* 2. Position Percentiles */
    var pctSpecs = side === 'off' ? [
      ['EPA / Play', I.epa_play, false],
      ['Total EPA', I.total_epa, false],
      ['Success %', I.succ, false]
    ] : [
      ['EPA / Play (impact)', I.epa_play, true],
      ['Total EPA (impact)', I.total_epa, true],
      ['Stop Rate', I.stop_rate, false],
      ['Disruptions', I.disruptions, false]
    ];
    if (side === 'off') {
      if (p.grp === 'QB') pctSpecs.push(['EPA / Dropback', I.epa_db, false]);
      else if (p.grp === 'RB') pctSpecs.push(['EPA / Rush', I.epa_rush, false]);
      else { pctSpecs.push(['EPA / Target', I.epa_tgt, false]); pctSpecs.push(['EPA / Catch', I.epa_catch, false]); }
    }

    var pctRows = pctSpecs.map(function (sp) {
      var res = computePercentile(side, p.grp, sp[1], st[sp[1]], sp[2]);
      if (!res) return '';
      var pCol = res.pct >= 65 ? GOOD : res.pct <= 30 ? BAD : '#F2F4F8';
      return '<div class="pct-row"><span>' + sp[0] + '</span>' +
        '<div class="pct-track"><span class="pct-mid"></span>' +
        '<span class="pct-fill" style="width:' + res.pct + '%;background:' + pCol + ';opacity:0.45"></span>' +
        '<span class="pct-dot" style="left:' + res.pct + '%;background:' + pCol + '"></span></div>' +
        '<span class="mono" style="text-align:right;font-weight:700;color:' + pCol + '">' + res.pct + '%ile</span></div>';
    }).filter(Boolean).join('');

    var pctHtml = pctRows ? '<div class="pct-grid"><div class="d-sec-head"><span>POSITION PERCENTILES (' + p.grp + ')</span><span>VS QUALIFIED PEERS</span></div><div class="pct-rows">' + pctRows + '</div></div>' : '';

    /* 3. Signature SVG: Every-Game EPA Timeline */
    var ascLogs = logs.slice().sort(function (a, b) { return a[0] - b[0]; });
    var W = 680, H = 164, padL = 38, padR = 14, topY = 18, botY = 122;
    var midY = (topY + botY) / 2;
    var epaColOffset = 5 + I.epa_play;
    var maxE = 0.35;
    ascLogs.forEach(function (g) { maxE = Math.max(maxE, Math.abs(g[epaColOffset] || 0)); });
    var nG = Math.max(1, ascLogs.length);
    var slot = (W - padL - padR) / nG;
    var bw = Math.max(10, Math.min(28, slot * 0.56));
    var seasonAvg = st[I.epa_play] || 0;
    var avgLineVal = side === 'def' ? -seasonAvg : seasonAvg;
    var avgY = midY - Math.max(-1, Math.min(1, avgLineVal / maxE)) * (midY - topY);

    var tlBars = ascLogs.map(function (g, i) {
      var wk = g[0], gid = g[1], tm = g[2], opp = g[3], home = g[4], plays = g[5];
      var epaVal = g[epaColOffset] || 0;
      var visualVal = side === 'def' ? -epaVal : epaVal;
      var h = Math.max(3, Math.abs(visualVal) / maxE * (midY - topY));
      var y = visualVal >= 0 ? midY - h : midY;
      var good = visualVal >= 0;
      var cx = padL + i * slot + slot / 2;
      var gm = D.games[gid];
      var wl = '';
      if (gm) {
        var myPts = gm.home === tm ? gm.home_score : gm.away_score;
        var opPts = gm.home === tm ? gm.away_score : gm.home_score;
        wl = myPts > opPts ? 'W' : myPts < opPts ? 'L' : 'T';
      }
      var isAct = S.drawer.activeGame === gid;
      var lblY = visualVal >= 0 ? (y - 5) : (y + h + 10);
      return '<g class="tl-bar-grp' + (isAct ? ' active' : '') + '" data-gid="' + esc(gid) + '" tabindex="0" role="button" aria-label="Week ' + wk + ' vs ' + opp + ', EPA/play ' + sgn(epaVal) + '">' +
        '<rect class="tl-hi" x="' + (cx - slot / 2 + 1).toFixed(1) + '" y="2" width="' + (slot - 2).toFixed(1) + '" height="' + (H - 4) + '" fill="' + (isAct ? 'rgba(255,255,255,0.06)' : 'transparent') + '"/>' +
        '<rect x="' + (cx - bw / 2).toFixed(1) + '" y="' + y.toFixed(1) + '" width="' + bw.toFixed(1) + '" height="' + h.toFixed(1) + '" fill="' + (good ? GOOD : BAD) + '" opacity="' + (plays < 5 ? '0.45' : '0.88') + '"/>' +
        '<text x="' + cx.toFixed(1) + '" y="' + lblY.toFixed(1) + '" font-family="JetBrains Mono, monospace" font-size="8.5" font-weight="600" fill="' + (good ? GOOD : BAD) + '" text-anchor="middle">' + sgn(epaVal, 2) + '</text>' +
        '<text x="' + cx.toFixed(1) + '" y="140" font-family="JetBrains Mono, monospace" font-size="8.5" fill="#F2F4F8" text-anchor="middle">W' + wk + (plays < 5 ? '*' : '') + '</text>' +
        '<text x="' + cx.toFixed(1) + '" y="152" font-family="JetBrains Mono, monospace" font-size="7.5" fill="#646D7E" text-anchor="middle">' + (wl ? wl + ' ' : '') + (home ? '' : '@') + opp + '</text>' +
        '</g>';
    }).join('');

    var tlSvg = '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Every-game EPA per play timeline">' +
      '<line x1="' + padL + '" x2="' + (W - padR) + '" y1="' + midY + '" y2="' + midY + '" stroke="#2A303E" stroke-width="1.2"/>' +
      '<line x1="' + padL + '" x2="' + (W - padR) + '" y1="' + avgY.toFixed(1) + '" y2="' + avgY.toFixed(1) + '" stroke="#E5B85C" stroke-width="1" stroke-dasharray="4 3" opacity="0.75"/>' +
      '<text x="' + (padL - 5) + '" y="' + (topY + 4) + '" font-family="JetBrains Mono, monospace" font-size="8" fill="#646D7E" text-anchor="end">' + (side === 'def' ? MINUS : '+') + maxE.toFixed(2) + '</text>' +
      '<text x="' + (padL - 5) + '" y="' + (midY + 3) + '" font-family="JetBrains Mono, monospace" font-size="8" fill="#9DA5B4" text-anchor="end">0.00</text>' +
      '<text x="' + (padL - 5) + '" y="' + botY + '" font-family="JetBrains Mono, monospace" font-size="8" fill="#646D7E" text-anchor="end">' + (side === 'def' ? '+' : MINUS) + maxE.toFixed(2) + '</text>' +
      tlBars + '</svg>';

    var tlHtml = '<div class="tl-box"><div class="d-sec-head"><span>EVERY-GAME EPA/PLAY TIMELINE (' + ascLogs.length + ' GAMES)</span><span><span style="color:' + GOLD + '">---</span> SEASON AVG (' + sgn(seasonAvg) + ') · * &lt;5 PLAYS</span></div>' + tlSvg + '</div>';

    /* 4. Every-Game Efficiency Log Table */
    var sortedLogs = ascLogs.slice();
    if (S.logDesc) sortedLogs.reverse();

    var logCols = side === 'off'
      ? ['WK', 'MATCHUP', 'PL', 'EPA/P', 'TOT', 'SUCC%', 'DB', 'EPA/DB', 'RU', 'EPA/RU', 'TGT', 'REC', 'EPA/TGT', 'EPA/CAT', 'YDS', 'TD', 'CPOE', 'aDOT', 'YAC']
      : ['WK', 'MATCHUP', 'PL', 'EPA/P', 'TOT', 'STOP%', 'PASS P', 'PASS EPA', 'RUN P', 'RUN EPA', 'TKL', 'SACK', 'HIT', 'TFL', 'PBU', 'INT', 'FF'];

    var logRowsHtml = sortedLogs.map(function (g) {
      var wk = g[0], gid = g[1], tm = g[2], opp = g[3], home = g[4], stg = g.slice(5);
      var gm = D.games[gid];
      var resStr = '';
      if (gm) {
        var myPts = gm.home === tm ? gm.home_score : gm.away_score;
        var opPts = gm.home === tm ? gm.away_score : gm.home_score;
        var w = myPts > opPts;
        resStr = '<span class="' + (w ? 'res-w' : myPts < opPts ? 'res-l' : '') + '">' + (w ? 'W' : myPts < opPts ? 'L' : 'T') + ' ' + myPts + '-' + opPts + '</span> ';
      }
      var matchLbl = resStr + (home ? 'vs ' : '@ ') + opp + (tm !== p.team ? ' (' + tm + ')' : '');
      var isAct = S.drawer.activeGame === gid;
      var lowMark = stg[0] < 5 ? '<span class="low-tag" title="Under 5 plays">*</span>' : '';

      var cells = '';
      if (side === 'off') {
        cells = '<td>' + stg[I.plays] + lowMark + '</td>' +
          '<td class="' + (stg[I.epa_play] >= 0 ? 'c-good' : 'c-bad') + '">' + sgn(stg[I.epa_play]) + '</td>' +
          '<td class="' + (stg[I.total_epa] >= 0 ? 'c-good' : 'c-bad') + '">' + sgn(stg[I.total_epa], 1) + '</td>' +
          '<td>' + pct(stg[I.succ]) + '</td>' +
          '<td>' + stg[I.db] + '</td><td>' + sgn(stg[I.epa_db]) + '</td>' +
          '<td>' + stg[I.rushes] + '</td><td>' + sgn(stg[I.epa_rush]) + '</td>' +
          '<td>' + stg[I.targets] + '</td><td>' + stg[I.rec] + '</td>' +
          '<td>' + sgn(stg[I.epa_tgt]) + '</td><td>' + sgn(stg[I.epa_catch]) + '</td>' +
          '<td>' + stg[I.yards] + '</td><td>' + stg[I.tds] + '</td>' +
          '<td>' + (stg[I.cpoe] == null ? '—' : sgn(stg[I.cpoe], 1)) + '</td>' +
          '<td>' + num(stg[I.adot], 1) + '</td><td>' + num(stg[I.yac], 1) + '</td>';
      } else {
        cells = '<td>' + stg[I.plays] + lowMark + '</td>' +
          '<td class="' + (stg[I.epa_play] <= 0 ? 'c-good' : 'c-bad') + '">' + sgn(stg[I.epa_play]) + '</td>' +
          '<td class="' + (stg[I.total_epa] <= 0 ? 'c-good' : 'c-bad') + '">' + sgn(stg[I.total_epa], 1) + '</td>' +
          '<td>' + pct(stg[I.stop_rate]) + '</td>' +
          '<td>' + stg[I.pass_plays] + '</td><td>' + sgn(stg[I.epa_pass]) + '</td>' +
          '<td>' + stg[I.run_plays] + '</td><td>' + sgn(stg[I.epa_run]) + '</td>' +
          '<td>' + stg[I.tackles] + '</td><td>' + num(stg[I.sacks], 1) + '</td>' +
          '<td>' + stg[I.qb_hits] + '</td><td>' + stg[I.tfl] + '</td>' +
          '<td>' + stg[I.pbu] + '</td><td>' + stg[I.ints] + '</td><td>' + stg[I.ff] + '</td>';
      }

      var rowHtml = '<tr class="g-row' + (isAct ? ' active' : '') + '" data-gid="' + esc(gid) + '" tabindex="0">' +
        '<td class="mono">W' + wk + '</td><td>' + matchLbl + '</td>' + cells + '</tr>';

      if (isAct) {
        var tmObj = (D.teams[tm] && D.teams[tm].by_week.find(function (bw) { return bw.gid === gid; })) || null;
        var ctxStr = 'No team context available.';
        if (tmObj) {
          var tmSplit = tmObj[S.scope][side];
          var tmEpa = side === 'off' ? tmSplit[TOFF_IDX.epa_play] : tmSplit[TDEF_IDX.epa_play];
          var tmSucc = side === 'off' ? tmSplit[TOFF_IDX.succ] : tmSplit[TDEF_IDX.stop_rate];
          ctxStr = '<strong>Week ' + wk + ' Team Context (' + tm + ' ' + (side === 'off' ? 'Offense' : 'Defense') + '):</strong> ' +
            tm + ' logged <span class="mono">' + sgn(tmEpa) + '</span> EPA/play (' + (side === 'off' ? 'Succ ' : 'Stop ') + pct(tmSucc) + ' on ' + tmSplit[0] + ' plays) vs ' +
            esc(p.short) + ' <span class="mono">' + sgn(stg[I.epa_play]) + '</span> EPA/play on ' + stg[0] + ' plays.';
        }
        rowHtml += '<tr class="g-ctx"><td colspan="' + logCols.length + '">' + ctxStr + '</td></tr>';
      }
      return rowHtml;
    }).join('');

    var logHtml = '<div>' +
      '<div class="d-sec-head"><span>GAME-BY-GAME EFFICIENCY LOG (CLICK ROW FOR TEAM CONTEXT)</span>' +
      '<button type="button" class="micro-btn" id="logOrderBtn">' + (S.logDesc ? 'Newest First ↓' : 'Chronological ↑') + '</button></div>' +
      '<div class="glog-wrap"><table class="glog-tbl"><thead><tr>' +
      logCols.map(function (c) { return '<th>' + c + '</th>'; }).join('') +
      '</tr></thead><tbody>' + logRowsHtml + '</tbody></table></div></div>';

    $('#drawerBody').innerHTML = kpiHtml + pctHtml + tlHtml + logHtml;
  }

  /* ---------- Week Loading & Render Loop ---------- */
  function ensureWeekAndRender() {
    if (S.week === 'season') {
      renderAll();
      return;
    }
    var wk = Number(S.week);
    if (WEEK_CACHE[wk]) {
      renderAll();
      return;
    }
    $('#boardCount').textContent = 'LOADING WEEK ' + wk + ' DATA…';
    fetch('/api/efficiency/week/' + wk + '?v=' + encodeURIComponent(VER))
      .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
      .then(function (j) {
        WEEK_CACHE[wk] = j;
        renderAll();
      })
      .catch(function (e) {
        $('#boardCount').textContent = 'FAILED TO LOAD WEEK ' + wk + ' (' + e.message + ')';
      });
  }

  function renderAll() {
    renderTeamStrip();
    renderIntroStats();
    renderTeamDossier();
    renderPosPills();
    fillFilterSelects();
    renderHonestyBar();
    renderBoard();
    if (S.drawer) renderDrawer();
  }

  /* ---------- Init & Event Wiring ---------- */
  function init() {
    buildIndexes();
    $('#skel').hidden = true;
    $('#app').hidden = false;

    /* Check URL hash (#player/off/<id> or #team/<TM>) */
    var h = location.hash || '';
    if (h.indexOf('#team/') === 0) {
      var tm = h.slice(6).toUpperCase();
      if (D.teams[tm]) S.team = tm;
    }
    renderAll();
    if (h.indexOf('#player/') === 0) {
      var parts = h.slice(8).split('/');
      if (parts.length >= 2) openPlayerDrawer(parts[1], parts[0]);
    }

    $('#teamStrip').addEventListener('click', function (e) {
      var b = e.target.closest('.tm-chip');
      if (!b) return;
      S.team = b.getAttribute('data-tm');
      if (S.view === 'teams' && S.team !== 'ALL') S.view = 'off';
      if (!S.minUserSet) S.minPlays = effectiveMinPlays();
      syncViewTabs();
      renderAll();
    });

    function syncViewTabs() {
      $('#viewTabs').querySelectorAll('button').forEach(function (b) {
        var on = b.getAttribute('data-view') === S.view;
        b.classList.toggle('on', on);
        b.setAttribute('aria-selected', on);
      });
    }

    $('#viewTabs').addEventListener('click', function (e) {
      var b = e.target.closest('button');
      if (!b) return;
      S.view = b.getAttribute('data-view');
      var defS = defaultSortForView(S.view);
      if (S.view !== 'teams') {
        S.sortKey = defS.key;
        S.sortDir = defS.dir;
      }
      syncViewTabs();
      renderAll();
    });

    $('#posPills').addEventListener('click', function (e) {
      var b = e.target.closest('.pos-pill');
      if (!b) return;
      S.pos = b.getAttribute('data-pos');
      /* Smart position-primary default sort when clicking a position group */
      if (S.view === 'off') {
        if (S.pos === 'QB') { S.sortKey = 'epa_db'; S.sortDir = 'desc'; }
        else if (S.pos === 'RB') { S.sortKey = 'epa_rush'; S.sortDir = 'desc'; }
        else if (S.pos === 'WR' || S.pos === 'TE') { S.sortKey = 'epa_tgt'; S.sortDir = 'desc'; }
        else { S.sortKey = 'epa_play'; S.sortDir = 'desc'; }
      }
      renderAll();
    });

    $('#scopeTabs').addEventListener('click', function (e) {
      var b = e.target.closest('button');
      if (!b) return;
      S.scope = b.getAttribute('data-scope');
      $('#scopeTabs').querySelectorAll('button').forEach(function (btn) {
        btn.classList.toggle('on', btn.getAttribute('data-scope') === S.scope);
      });
      renderAll();
    });

    $('#searchInput').addEventListener('input', function (e) {
      S.q = e.target.value;
      renderBoard();
    });

    $('#weekSel').addEventListener('change', function (e) {
      S.week = e.target.value === 'season' ? 'season' : Number(e.target.value);
      if (!S.minUserSet) S.minPlays = effectiveMinPlays();
      ensureWeekAndRender();
    });

    $('#minPlaysSel').addEventListener('change', function (e) {
      S.minPlays = Number(e.target.value);
      S.minUserSet = true;
      renderBoard();
    });

    $('#teamDossier').addEventListener('click', function (e) {
      if (e.target.id === 'clearTeamBtn') {
        S.team = 'ALL';
        if (!S.minUserSet) S.minPlays = effectiveMinPlays();
        renderAll();
        return;
      }
      var wkEl = e.target.closest('.wk-bar-hit');
      if (wkEl) {
        var wk = Number(wkEl.getAttribute('data-wk'));
        S.week = S.week === wk ? 'season' : wk;
        if (!S.minUserSet) S.minPlays = effectiveMinPlays();
        ensureWeekAndRender();
      }
    });

    function handleHeaderSortClick(e) {
      var th = e.target.closest('th[data-sort]');
      if (th) {
        var k = th.getAttribute('data-sort');
        if (S.sortKey === k) S.sortDir = S.sortDir === 'desc' ? 'asc' : 'desc';
        else { S.sortKey = k; S.sortDir = (S.view === 'def' && (k === 'epa_play' || k === 'total_epa' || k === 'epa_pass' || k === 'epa_run' || k === '_l3' || k === '_last')) ? 'asc' : 'desc'; }
        renderBoard();
        return true;
      }
      var tth = e.target.closest('th[data-tsort]');
      if (tth) {
        var tk = tth.getAttribute('data-tsort');
        if (S.teamSortKey === tk) S.teamSortDir = S.teamSortDir === 'desc' ? 'asc' : 'desc';
        else { S.teamSortKey = tk; S.teamSortDir = tk.indexOf('def_') === 0 ? 'asc' : 'desc'; }
        renderBoard();
        return true;
      }
      return false;
    }

    $('#stickyHeadTbl').addEventListener('click', function (e) {
      handleHeaderSortClick(e);
    });

    $('#boardWrap').addEventListener('scroll', function () {
      if (syncingScroll || $('#stickyHeadDock').hidden) return;
      syncingScroll = true;
      $('#stickyHeadClip').scrollLeft = $('#boardWrap').scrollLeft;
      syncingScroll = false;
    }, { passive: true });

    $('#stickyHeadClip').addEventListener('scroll', function () {
      if (syncingScroll) return;
      syncingScroll = true;
      $('#boardWrap').scrollLeft = $('#stickyHeadClip').scrollLeft;
      syncingScroll = false;
    }, { passive: true });

    window.addEventListener('scroll', scheduleStickyUpdate, { passive: true });
    window.addEventListener('resize', function () {
      syncStickyColWidths();
      scheduleStickyUpdate();
    }, { passive: true });
    if (typeof ResizeObserver !== 'undefined') {
      var ro = new ResizeObserver(function () {
        syncStickyColWidths();
        scheduleStickyUpdate();
      });
      ro.observe($('#cmdBar'));
      ro.observe($('#boardWrap'));
    }

    $('#boardTbl').addEventListener('click', function (e) {
      if (handleHeaderSortClick(e)) return;
      var tmRow = e.target.closest('tr[data-tm-row]');
      if (tmRow) {
        S.team = tmRow.getAttribute('data-tm-row');
        S.view = 'off';
        if (!S.minUserSet) S.minPlays = effectiveMinPlays();
        syncViewTabs();
        renderAll();
        return;
      }
      var pRow = e.target.closest('tr[data-pid]');
      if (pRow) {
        openPlayerDrawer(pRow.getAttribute('data-pid'), pRow.getAttribute('data-side'));
      }
    });

    $('#boardTbl').addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') {
        var tr = e.target.closest('tr[data-pid], tr[data-tm-row]');
        if (tr) { e.preventDefault(); tr.click(); }
      }
    });

    /* Drawer Events */
    $('#drawerClose').addEventListener('click', closeDrawer);
    $('#drawerBackdrop').addEventListener('click', closeDrawer);
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && S.drawer) closeDrawer();
    });
    $('#drawerScopeTabs').addEventListener('click', function (e) {
      var b = e.target.closest('button');
      if (!b) return;
      S.scope = b.getAttribute('data-scope');
      $('#scopeTabs').querySelectorAll('button').forEach(function (btn) {
        btn.classList.toggle('on', btn.getAttribute('data-scope') === S.scope);
      });
      renderAll();
    });
    $('#drawerSideBtn').addEventListener('click', function () {
      if (!S.drawer) return;
      var nextSide = S.drawer.side === 'off' ? 'def' : 'off';
      openPlayerDrawer(S.drawer.id, nextSide);
    });
    $('#drawerCopyBtn').addEventListener('click', function () {
      var btn = $('#drawerCopyBtn');
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(location.href).then(function () {
          btn.textContent = 'Copied';
          btn.classList.add('copied');
          setTimeout(function () { btn.textContent = 'Copy link'; btn.classList.remove('copied'); }, 1500);
        }).catch(function () {});
      }
    });
    $('#drawerBody').addEventListener('click', function (e) {
      if (e.target.id === 'logOrderBtn') {
        S.logDesc = !S.logDesc;
        renderDrawer();
        return;
      }
      var gEl = e.target.closest('[data-gid]');
      if (gEl && S.drawer) {
        var gid = gEl.getAttribute('data-gid');
        S.drawer.activeGame = S.drawer.activeGame === gid ? null : gid;
        renderDrawer();
      }
    });
  }

  fetch('/api/efficiency?v=' + encodeURIComponent(VER))
    .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
    .then(function (j) { D = j; init(); })
    .catch(function (e) {
      $('#skel').hidden = true;
      var el = $('#err');
      el.hidden = false;
      el.textContent = 'Could not load efficiency data (' + e.message + '). Try refreshing in a moment.';
    });
})();
