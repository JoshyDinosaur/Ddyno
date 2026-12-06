(function () {
  'use strict';

  var OFF = '#2EE6A6';
  var DEF = '#F5653B';
  var GOLD = '#E5B85C';
  var MINUS = '−';

  var D = null;
  var S = {
    away: 'KC',
    home: 'LA',
    awayQB: '__rated__',
    homeQB: '__rated__',
    fav: 'none',
    pts: '',
    view: 'away',
    rest: 0,
    ratingMode: 'epa',
    selPass: null,
    selRun: null,
    lastFinal: null
  };

  var $ = function (s) { return document.querySelector(s); };
  var esc = function (s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  };
  var sgn = function (v, d) {
    if (v == null || isNaN(v)) return '—';
    d = d == null ? 2 : d;
    return (v >= 0 ? '+' : MINUS) + Math.abs(v).toFixed(d);
  };
  var pct = function (v, d) {
    if (v == null || isNaN(v)) return '—';
    return (v * 100).toFixed(d == null ? 1 : d) + '%';
  };
  var ord = function (n) {
    var s = ['th', 'st', 'nd', 'rd'], v = n % 100;
    return '#' + String(n).padStart(2, '0');
  };
  var ordWord = function (n) {
    var s = ['th', 'st', 'nd', 'rd'], v = n % 100;
    return n + (s[(v - 20) % 10] || s[v] || s[0]);
  };
  var T = function (k) { return D.teams[k]; };
  var other = function (k) { return k === 'away' ? 'home' : 'away'; };

  /* Luminance guard for team colors on #07080A obsidian background */
  function hexRGB(h) {
    return [1, 3, 5].map(function (i) { return parseInt(h.substr(i, 2), 16); });
  }
  function rgbHex(a) {
    return '#' + a.map(function (v) {
      return Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, '0');
    }).join('');
  }
  function luma(rgb) { return 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]; }
  function liftColor(hex) {
    var rgb = hexRGB(hex || '#8b949e');
    var lum = luma(rgb);
    if (lum >= 102) return hex;
    var t = Math.min(0.68, (108 - lum) / (230 - lum));
    var target = [220, 228, 240];
    return rgbHex([
      rgb[0] + (target[0] - rgb[0]) * t,
      rgb[1] + (target[1] - rgb[1]) * t,
      rgb[2] + (target[2] - rgb[2]) * t
    ]);
  }
  function colorDist(a, b) {
    var x = hexRGB(a), y = hexRGB(b);
    return Math.sqrt(Math.pow(x[0] - y[0], 2) + Math.pow(x[1] - y[1], 2) + Math.pow(x[2] - y[2], 2));
  }
  function teamColors() {
    var a = liftColor(T(S.away).color);
    var h = liftColor(T(S.home).color);
    if (colorDist(a, h) < 88) {
      h = colorDist(a, '#9FB0C7') > 80 ? '#9FB0C7' : '#D9B464';
    }
    return [a, h];
  }

  function fmtMargin(m) {
    if (Math.abs(m) < 0.05) return 'Pick’em';
    return (m >= 0 ? S.home : S.away) + ' by ' + Math.abs(m).toFixed(1);
  }
  function fmtLineCode(m) {
    if (m == null || isNaN(m)) return 'NO LINE';
    if (Math.abs(m) < 0.05) return 'PK';
    var team = m >= 0 ? S.home : S.away;
    return team + ' ' + MINUS + Math.abs(m).toFixed(1);
  }
  function fmtSlateLine(g) {
    if (g.market_home_margin == null) return '—';
    if (Math.abs(g.market_home_margin) < 0.05) return 'PK';
    var fav = g.market_home_margin > 0 ? g.home : g.away;
    return fav + ' ' + MINUS + Math.abs(g.market_home_margin).toFixed(1);
  }
  function fmtDayTime(day, time) {
    if (!day) return '';
    var parts = day.split('-').map(Number);
    var d = new Date(Date.UTC(parts[0], parts[1] - 1, parts[2]));
    var wds = ['SUN', 'MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT'];
    return wds[d.getUTCDay()] + (time ? ' ' + time : '');
  }
  function marketMargin() {
    if (S.fav === 'none' || S.pts === '' || isNaN(parseFloat(S.pts))) return null;
    var p = Math.abs(parseFloat(S.pts));
    return S.fav === 'home' ? p : -p;
  }
  function game() {
    return D.schedule.find(function (g) { return g.away === S.away && g.home === S.home; });
  }

  /* ---------- Controls & Slate Ticker ---------- */
  function fillTeams() {
    var keys = Object.keys(D.teams).sort(function (a, b) {
      return D.teams[a].name.localeCompare(D.teams[b].name);
    });
    var opt = keys.map(function (k) {
      return '<option value="' + k + '">' + esc(D.teams[k].name) + ' (' + k + ')</option>';
    }).join('');
    $('#away').innerHTML = opt;
    $('#home').innerHTML = opt;
  }

  function fillQBs() {
    ['away', 'home'].forEach(function (side) {
      var t = T(S[side]);
      var sel = $('#' + side + 'QB');
      sel.innerHTML = '<option value="__rated__">As rated (season mix)</option>' +
        t.qbs.map(function (q) {
          return '<option value="' + esc(q.name) + '">' + esc(q.name) + ' · ' + q.dropbacks + ' db · ' + sgn(q.epa_shrunk) + '</option>';
        }).join('');
      sel.value = S[side + 'QB'];
      $('#' + side + 'QBl').textContent = S[side] + ' QUARTERBACK';
    });
  }

  function fillFav() {
    $('#fav').innerHTML =
      '<option value="none">No line entered</option>' +
      '<option value="away">' + esc(S.away) + ' favored</option>' +
      '<option value="home">' + esc(S.home) + ' favored</option>';
    $('#fav').value = S.fav;
  }

  function prefillFromSchedule() {
    var g = game();
    S.rest = g ? g.rest_diff : 0;
    if (g && g.market_home_margin != null) {
      var m = g.market_home_margin;
      if (Math.abs(m) < 0.05) { S.fav = 'none'; S.pts = ''; }
      else { S.fav = m >= 0 ? 'home' : 'away'; S.pts = String(Math.abs(m)); }
    } else {
      S.fav = 'none';
      S.pts = '';
    }
  }

  function renderTicker() {
    var tk = $('#ticker');
    tk.innerHTML = D.schedule.map(function (g) {
      var on = (g.away === S.away && g.home === S.home);
      var ca = liftColor(T(g.away).color), ch = liftColor(T(g.home).color);
      return '<button type="button" class="tick-chip' + (on ? ' on' : '') + '" data-g="' + g.away + '@' + g.home + '">' +
        '<span class="tc-split"><i style="flex:1;background:' + ca + '"></i><i style="flex:1;background:' + ch + '"></i></span>' +
        '<span class="tc-teams">' + g.away + ' @ ' + g.home + '</span>' +
        '<span class="tc-meta"><span>' + fmtDayTime(g.day, g.time) + '</span>' +
        '<span class="tc-line">' + fmtSlateLine(g) + '</span>' +
        (g.total ? '<span>O/U ' + g.total + '</span>' : '') +
        '</span></button>';
    }).join('');
    var active = tk.querySelector('.tick-chip.on');
    if (active && active.scrollIntoView) {
      active.scrollIntoView({ behavior: 'smooth', inline: 'center', block: 'nearest' });
    }
  }

  function syncControls() {
    var c = teamColors();
    $('#away').value = S.away;
    $('#home').value = S.home;
    $('#awayCode').textContent = S.away;
    $('#awayFull').textContent = T(S.away).name;
    $('#awayRule').style.background = c[0];
    $('#homeCode').textContent = S.home;
    $('#homeFull').textContent = T(S.home).name;
    $('#homeRule').style.background = c[1];

    fillQBs();
    fillFav();
    $('#pts').value = S.pts;
    renderTicker();

    var seg = $('#seg');
    seg.innerHTML = ['away', 'home'].map(function (v, idx) {
      var on = S.view === v;
      var col = idx === 0 ? c[0] : c[1];
      return '<button type="button" role="tab" aria-selected="' + on + '" class="pos-tab' + (on ? ' on' : '') + '" data-v="' + v + '" style="' + (on ? 'border-bottom-color:' + col : '') + '">' +
        S[v] + ' OFFENSE vs ' + S[other(v)] + ' DEFENSE</button>';
    }).join('');

    history.replaceState(null, '', '#' + S.away + '@' + S.home);
  }

  /* ---------- Hero: Telemetry, Tweened Call, Ruler, Desk ---------- */
  var tweenId = 0;
  function animateCall(targetFinal, flashChanged) {
    var fig = $('#callFig');
    var sub = $('#callSub');
    var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var startVal = S.lastFinal;
    S.lastFinal = targetFinal;

    if (flashChanged && !reduce) {
      fig.classList.remove('flash');
      void fig.offsetWidth;
      fig.classList.add('flash');
    }

    if (startVal == null || reduce || Math.abs(targetFinal - startVal) < 0.05) {
      fig.textContent = fmtLineCode(targetFinal);
      sub.textContent = fmtMargin(targetFinal);
      return;
    }

    cancelAnimationFrame(tweenId);
    var t0 = performance.now(), dur = 260;
    function step(now) {
      var u = Math.min(1, (now - t0) / dur);
      var ease = 1 - Math.pow(1 - u, 3);
      var cur = startVal + (targetFinal - startVal) * ease;
      fig.textContent = fmtLineCode(cur);
      sub.textContent = fmtMargin(cur);
      if (u < 1) tweenId = requestAnimationFrame(step);
    }
    tweenId = requestAnimationFrame(step);
  }

  function renderRuler(r, c) {
    var maxAbs = Math.max(
      14,
      Math.abs(r.final),
      Math.abs(r.matchup.margin),
      Math.abs(r.form.margin),
      r.market != null ? Math.abs(r.market) : 0,
      Math.abs(r.matchupLo),
      Math.abs(r.matchupHi)
    );
    var bound = Math.max(17, Math.ceil(maxAbs / 3) * 3 + 2);
    var W = 620, H = 128, padL = 22, padR = 22;
    var x = function (v) {
      var cl = Math.max(-bound, Math.min(bound, v));
      return padL + (cl + bound) / (2 * bound) * (W - padL - padR);
    };
    var baseY = 74;

    /* Binned histogram of the 120 bootstrap draws */
    var histHtml = '';
    if (r.draws && r.draws.length) {
      var bins = {};
      r.draws.forEach(function (d) {
        var b = Math.round(d);
        if (b >= -bound && b <= bound) bins[b] = (bins[b] || 0) + 1;
      });
      var maxBin = Math.max(1, Math.max.apply(null, Object.keys(bins).map(function (k) { return bins[k]; })));
      var bw = Math.max(3, (W - padL - padR) / (2 * bound) - 1.5);
      Object.keys(bins).forEach(function (k) {
        var val = Number(k), cnt = bins[k];
        var bh = 4 + (cnt / maxBin) * 24;
        var col = val >= 0 ? c[1] : c[0];
        histHtml += '<rect x="' + (x(val) - bw / 2).toFixed(1) + '" y="' + (baseY - bh).toFixed(1) + '" width="' + bw.toFixed(1) + '" height="' + bh.toFixed(1) + '" fill="' + col + '" opacity="0.28"/>';
      });
    }

    var ticks = [-14, -10, -7, -3, 0, 3, 7, 10, 14];
    if (bound >= 22) ticks = [-21].concat(ticks).concat([21]);
    var tickHtml = ticks.map(function (tv) {
      var tx = x(tv).toFixed(1);
      var lbl = tv === 0 ? 'PK' : (tv > 0 ? '+' + tv : MINUS + Math.abs(tv));
      return '<line x1="' + tx + '" x2="' + tx + '" y1="' + (baseY - 4) + '" y2="' + (baseY + 5) + '" stroke="' + (tv === 0 ? '#9DA5B4' : '#2A303E') + '" stroke-width="' + (tv === 0 ? 1.4 : 1) + '"/>' +
        '<text x="' + tx + '" y="' + (baseY + 18) + '" fill="' + (tv === 0 ? '#F2F4F8' : '#646D7E') + '" font-size="9.5" font-family="JetBrains Mono, monospace" text-anchor="middle">' + lbl + '</text>';
    }).join('');

    /* Stagger marker tags cleanly so labels don't overlap */
    var markers = [
      { id: 'MU', val: r.matchup.margin, col: '#9DA5B4', kind: 'dot' },
      { id: 'FRM', val: r.form.margin, col: '#D9B464', kind: 'tri' }
    ];
    if (r.market != null) markers.push({ id: 'MKT', val: r.market, col: '#F2F4F8', kind: 'ring' });
    markers.push({ id: 'BLEND', val: r.final, col: '#FFFFFF', kind: 'dia' });
    markers.sort(function (a, b) { return a.val - b.val; });

    var placedX = [];
    var guideLines = [];
    var markerShapes = [];
    var markerLabels = [];
    markers.forEach(function (m) {
      var mx = x(m.val);
      var row = 0;
      for (var i = 0; i < placedX.length; i++) {
        if (Math.abs(mx - placedX[i].x) < 46 && placedX[i].row === row) row++;
      }
      placedX.push({ x: mx, row: row });
      var lblY = 18 + row * 13;
      var sx = mx.toFixed(1);
      var tw = m.id.length * 6.5 + 8;
      guideLines.push('<line x1="' + sx + '" x2="' + sx + '" y1="' + (lblY + 3) + '" y2="' + (baseY - 9) + '" stroke="' + m.col + '" stroke-width="0.9" stroke-dasharray="2 2" opacity="0.5"/>');
      if (m.kind === 'dot') {
        markerShapes.push('<circle cx="' + sx + '" cy="' + baseY + '" r="4.5" fill="' + m.col + '" stroke="#07080A" stroke-width="1.2"/>');
      } else if (m.kind === 'tri') {
        markerShapes.push('<path d="M' + sx + ' ' + (baseY - 6) + ' l5 9 h-10z" fill="' + m.col + '" stroke="#07080A" stroke-width="1"/>');
      } else if (m.kind === 'ring') {
        markerShapes.push('<rect x="' + (mx - 1.5).toFixed(1) + '" y="' + (baseY - 8) + '" width="3" height="16" fill="' + m.col + '"/>');
      } else {
        markerShapes.push('<path d="M' + sx + ' ' + (baseY - 9) + ' l6.5 9 l-6.5 9 l-6.5 -9z" fill="#FFFFFF" stroke="#07080A" stroke-width="1.4"/>');
      }
      markerLabels.push(
        '<rect x="' + (mx - tw / 2).toFixed(1) + '" y="' + (lblY - 9) + '" width="' + tw.toFixed(1) + '" height="12" rx="2" fill="#0D0F14"/>' +
        '<text x="' + sx + '" y="' + lblY + '" fill="' + m.col + '" font-size="9.5" font-weight="' + (m.id === 'BLEND' ? '700' : '600') + '" font-family="JetBrains Mono, monospace" text-anchor="middle">' + m.id + '</text>'
      );
    });
    var markSvg = guideLines.join('') + markerShapes.join('') + markerLabels.join('');

    var loX = x(r.matchupLo).toFixed(1), hiX = x(r.matchupHi).toFixed(1);
    var loW = Math.max(3, x(r.matchupHi) - x(r.matchupLo)).toFixed(1);

    $('#rulerSvg').innerHTML =
      '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Spread distribution ruler">' +
      histHtml +
      '<line x1="' + padL + '" x2="' + (W - padR) + '" y1="' + baseY + '" y2="' + baseY + '" stroke="#2A303E" stroke-width="1.5"/>' +
      '<rect x="' + loX + '" y="' + (baseY - 3) + '" width="' + loW + '" height="6" fill="#9DA5B4" opacity="0.45"/>' +
      '<line x1="' + loX + '" x2="' + loX + '" y1="' + (baseY - 7) + '" y2="' + (baseY + 7) + '" stroke="#9DA5B4" stroke-width="1.5"/>' +
      '<line x1="' + hiX + '" x2="' + hiX + '" y1="' + (baseY - 7) + '" y2="' + (baseY + 7) + '" stroke="#9DA5B4" stroke-width="1.5"/>' +
      tickHtml +
      markSvg +
      '<text x="' + padL + '" y="114" fill="' + c[0] + '" font-size="10.5" font-weight="700" font-family="JetBrains Mono, monospace">← ' + S.away + ' MARGIN</text>' +
      '<text x="' + (W - padR) + '" y="114" fill="' + c[1] + '" font-size="10.5" font-weight="700" font-family="JetBrains Mono, monospace" text-anchor="end">' + S.home + ' MARGIN →</text>' +
      '</svg>';
  }

  function renderResult(flashChanged) {
    var mm = marketMargin();
    var r = MatchupCalc.predict(D, {
      away: S.away,
      home: S.home,
      awayQB: S.awayQB,
      homeQB: S.homeQB,
      restDiff: S.rest,
      marketHomeMargin: mm
    });
    S.res = r;
    var c = teamColors(), hp = r.homeWinProb, w = r.weights, g = game(), B = D.meta.backtest;

    /* Telemetry strip */
    var tel = [
      g ? 'WEEK ' + g.week + ' · ' + fmtDayTime(g.day, g.time) : 'CUSTOM MATCHUP',
      '2026 THROUGH WK ' + D.meta.through_week
    ];
    if (g && g.total) tel.push('<span class="tel-tag">O/U ' + g.total + '</span>');
    if (S.rest) {
      var restSide = S.rest > 0 ? S.home : S.away;
      tel.push('<span class="tel-rest">' + restSide + ' +' + Math.abs(S.rest).toFixed(0) + 'd REST</span>');
    }
    $('#telemetry').innerHTML = tel.join('<span class="tel-sep">/</span>') +
      '<button type="button" class="copy-btn" id="copyLink">Copy link</button>';

    animateCall(r.final, flashChanged);

    $('#callProb').innerHTML =
      '<span class="prob-item"><i class="prob-sw" style="background:' + c[0] + '"></i><span>' + S.away + '</span><span class="prob-val">' + pct(1 - hp, 0) + '</span></span>' +
      '<span class="prob-item"><span class="prob-val">' + pct(hp, 0) + '</span><span>' + S.home + '</span><i class="prob-sw" style="background:' + c[1] + '"></i></span>';

    $('#probRail').innerHTML =
      '<div class="prob-seg" style="width:' + ((1 - hp) * 100).toFixed(2) + '%;background:' + c[0] + '"></div>' +
      '<div class="prob-seg" style="width:' + (hp * 100).toFixed(2) + '%;background:' + c[1] + '"></div>';

    $('#bootCount').textContent = D.meta.boot_draws;
    $('#rangePill').textContent = '80% RANGE: ' + fmtMargin(r.matchupLo) + ' TO ' + fmtMargin(r.matchupHi);
    renderRuler(r, c);

    /* Desk header & slate reset button */
    $('#deskSlateTag').textContent = g ? ('SLATE WK ' + g.week) : 'CUSTOM';
    var resetBtn = $('#resetLine');
    var hasSlateLine = g && g.market_home_margin != null;
    resetBtn.hidden = !(hasSlateLine && (mm !== g.market_home_margin));

    /* QB Delta alert inside desk */
    var qbMsgs = [];
    [['away', r.adjA], ['home', r.adjH]].forEach(function (p) {
      if (Math.abs(p[1]) > 1e-6) {
        var tm = T(S[p[0]]);
        var muShift = p[1] * tm.ratings.db_pg;
        var fmShift = D.form_model.coefs.d_off_pass_epa * p[1];
        qbMsgs.push('<strong>' + esc(S[p[0] + 'QB']) + ' (' + S[p[0]] + ')</strong>: ' +
          sgn(p[1], 3) + ' EPA/db vs mix → <span class="mono">' + sgn(muShift, 1) + '</span> pts matchup, <span class="mono">' + sgn(fmShift, 1) + '</span> pts form.');
      }
    });
    var qbEl = $('#qbDelta');
    if (qbMsgs.length) {
      qbEl.hidden = false;
      qbEl.innerHTML = qbMsgs.join('<br>') + '<br><span style="color:var(--mute)">Betting line is not auto-adjusted for QB swaps.</span>';
    } else {
      qbEl.hidden = true;
      qbEl.innerHTML = '';
    }

    /* Blend Ledger */
    var maxL = 14;
    function ledgerRow(name, val, wt) {
      var pts = val == null ? null : wt * val;
      var barW = val == null ? 0 : Math.min(50, Math.abs(val) / maxL * 50);
      var barStyle = val == null ? '' :
        (val >= 0 ? 'left:50%;width:' + barW.toFixed(1) + '%;background:' + c[1] :
                    'right:50%;width:' + barW.toFixed(1) + '%;background:' + c[0]);
      return '<tr>' +
        '<td>' + name + '</td>' +
        '<td class="mono">' + (val == null ? '<span style="color:var(--mute)">none</span>' : fmtLineCode(val)) + '</td>' +
        '<td class="mono">' + (wt * 100).toFixed(0) + '%</td>' +
        '<td class="mono">' + (pts == null ? '—' : sgn(pts, 1)) + '</td>' +
        '<td class="ledger-bar-cell"><div class="lbar"><span class="lbar-mid"></span><span class="lbar-fill" style="' + barStyle + '"></span></div></td>' +
        '</tr>';
    }
    var finalW = Math.min(50, Math.abs(r.final) / maxL * 50);
    var finalBar = r.final >= 0
      ? 'left:50%;width:' + finalW.toFixed(1) + '%;background:' + c[1]
      : 'right:50%;width:' + finalW.toFixed(1) + '%;background:' + c[0];

    $('#ledger').innerHTML =
      '<table class="ledger-tbl"><thead><tr><th>INPUT</th><th>CALL</th><th>WT</th><th>ADDS</th><th>PULL</th></tr></thead><tbody>' +
      ledgerRow('Betting line', r.market, w.market) +
      ledgerRow('Form model', r.form.margin, w.form) +
      ledgerRow('Matchup model', r.matchup.margin, w.matchup) +
      '<tr class="total-row"><td>Blend (' + S.home + ' margin)</td><td>' + fmtLineCode(r.final) + '</td><td>100%</td><td>' + sgn(r.final, 1) + '</td>' +
      '<td class="ledger-bar-cell"><div class="lbar"><span class="lbar-mid"></span><span class="lbar-fill" style="' + finalBar + '"></span></div></td></tr>' +
      '</tbody></table>';

    /* Model Point Decomposition Accordion */
    var mu = r.matchup, fm = r.form;
    var statLabels = {
      off_pass_epa: 'Off pass EPA',
      off_run_epa: 'Off run EPA',
      off_hurry: 'Off sack/hit rate',
      def_pass_epa: 'Def pass EPA',
      def_run_epa: 'Def run EPA',
      def_hurry: 'Def pass rush rate'
    };
    var wasOpen = $('#decomp details') && $('#decomp details').open;
    $('#decomp').innerHTML =
      '<details class="decomp-box"' + (wasOpen ? ' open' : '') + '>' +
      '<summary>MODEL POINT DECOMPOSITION</summary>' +
      '<div class="decomp-grid">' +
      '<div><div class="decomp-subh">MATCHUP MODEL (' + sgn(mu.margin, 1) + ' PTS TO ' + S.home + ')</div>' +
      '<table class="mini-tbl"><tbody>' +
      '<tr><td>' + S.away + ' pass vs ' + S.home + ' def</td><td>' + sgn(mu.away.pass, 2) + '</td></tr>' +
      '<tr><td>' + S.away + ' run vs ' + S.home + ' def</td><td>' + sgn(mu.away.run, 2) + '</td></tr>' +
      '<tr><td>' + S.home + ' pass vs ' + S.away + ' def</td><td>' + sgn(mu.home.pass, 2) + '</td></tr>' +
      '<tr><td>' + S.home + ' run vs ' + S.away + ' def</td><td>' + sgn(mu.home.run, 2) + '</td></tr>' +
      '<tr><td>Home field bump</td><td>' + sgn(D.meta.hfa, 1) + '</td></tr>' +
      '</tbody></table></div>' +
      '<div><div class="decomp-subh">FORM MODEL (' + sgn(fm.margin, 1) + ' PTS TO ' + S.home + ')</div>' +
      '<table class="mini-tbl"><thead><tr><th>Stat</th><th>Diff</th><th>Pts</th></tr></thead><tbody>' +
      fm.rows.map(function (rw) {
        return '<tr><td>' + (statLabels[rw.stat] || rw.stat) + '</td><td>' + sgn(rw.diff, 3) + '</td><td>' + sgn(rw.pts, 2) + '</td></tr>';
      }).join('') +
      '<tr><td>Rest differential</td><td>' + sgn(S.rest, 0) + 'd</td><td>' + sgn(fm.rest_pts, 2) + '</td></tr>' +
      (Math.abs(fm.qb_pts) > 1e-4 ? '<tr><td>QB override shift</td><td>—</td><td>' + sgn(fm.qb_pts, 2) + '</td></tr>' : '') +
      '<tr><td>Home intercept</td><td>—</td><td>' + sgn(fm.intercept, 2) + '</td></tr>' +
      '</tbody></table></div>' +
      '</div></details>';

    /* Honest limits marginalia */
    var noMktHtml = mm == null
      ? '<div class="limits-warn"><strong>No betting line entered:</strong> using 50% Form / 50% Matchup. The market line is the strongest single input, so treat this without-line blend with extra caution.</div>'
      : '';
    $('#limitsBar').innerHTML = noMktHtml +
      '<div class="limits-note"><b>Honest limits:</b> In ' + B.n + ' backtested games (2024–25), the form model did not beat the betting line (MAE ' + B.mae_form + ' pts vs ' + B.mae_market + ' market; a 70/30 blend scored ' + B.mae_blend_70_30 + '; market correlation ' + B.corr_with_market + '). The 50/25/25 weights are a judgment call and were not backtested. Use this as a lens on <i>why</i> a matchup differs from the line, not as a lock.</div>';
  }

  /* ---------- Section 1: 32-Team Unit Ratings Spectrum ---------- */
  function unitDomain(key, hi) {
    var vals = Object.keys(D.teams).map(function (k) { return D.teams[k].ratings[key]; });
    var min = Math.min.apply(null, vals), max = Math.max.apply(null, vals);
    var span = Math.max(Math.abs(min), Math.abs(max), 0.01);
    return { min: -span, max: span, vals: vals, hi: hi };
  }
  function pctOnRail(val, span, hi) {
    /* Right side = better (Rank #1). Left side = worse (Rank #32). */
    var norm = hi ? val / span : -val / span;
    return Math.max(2, Math.min(98, 50 + norm * 46));
  }
  function renderRatings() {
    var mode = S.ratingMode;
    var rows = mode === 'epa' ? [
      ['Pass offense', 'pass_epa_off', 1, 'EPA per dropback vs avg', 'away_pass'],
      ['Pass defense', 'pass_epa_def', 0, 'EPA allowed per dropback vs avg', 'home_pass'],
      ['Run offense', 'run_epa_off', 1, 'EPA per designed run vs avg', 'away_run'],
      ['Run defense', 'run_epa_def', 0, 'EPA allowed per run vs avg', 'home_run'],
      ['Pass protection', 'hurry_off', 0, 'Sack-or-hit allowed vs avg', 'away_prot'],
      ['Pass rush', 'hurry_def', 1, 'Sack-or-hit created vs avg', 'home_rush']
    ] : [
      ['Pass success (off)', 'pass_succ_off', 1, 'Success rate per dropback vs avg', 'away_pass'],
      ['Pass success (def)', 'pass_succ_def', 0, 'Success rate allowed vs avg', 'home_pass'],
      ['Run success (off)', 'run_succ_off', 1, 'Success rate per run vs avg', 'away_run'],
      ['Run success (def)', 'run_succ_def', 0, 'Success rate allowed vs avg', 'home_run']
    ];

    var a = T(S.away), h = T(S.home), c = teamColors();
    var activeOff = S[S.view], activeDef = S[other(S.view)];

    var body = rows.map(function (r) {
      var key = r[1], hi = r[2], isH = key.indexOf('hurry') === 0 || key.indexOf('succ') > 0;
      var dom = unitDomain(key, hi);
      var va = a.ratings[key], vh = h.ratings[key];
      var ra = a.ranks[key], rh = h.ranks[key];
      var goodA = hi ? va >= 0 : va <= 0;
      var goodH = hi ? vh >= 0 : vh <= 0;
      var posA = pctOnRail(va, dom.max, hi);
      var posH = pctOnRail(vh, dom.max, hi);

      /* Check if this row is one half of the currently selected possession battle */
      var isOffUnit = key.indexOf('_off') > 0;
      var isFocus = (isOffUnit && S.view === 'away') || (!isOffUnit && S.view === 'home')
        ? (isOffUnit ? S.away === activeOff : S.away === activeDef)
        : false;
      var focusTag = '';
      if (isOffUnit && (key.indexOf('pass') === 0 || key.indexOf('run') === 0 || key === 'hurry_off')) {
        focusTag = activeOff + ' OFF';
      } else {
        focusTag = activeDef + ' DEF';
      }

      var pips = dom.vals.map(function (v) {
        return '<i class="spec-pip" style="left:' + pctOnRail(v, dom.max, hi).toFixed(1) + '%"></i>';
      }).join('');

      var closeShift = Math.abs(posA - posH) < 8;
      var lblAStyle = '';
      var lblHStyle = closeShift ? 'top:14px' : '';

      function fmtU(v) { return isH ? sgn(v * 100, 1) + 'p' : sgn(v, 3); }

      return '<div class="spec-row">' +
        '<div class="spec-label"><strong>' + r[0] + '</strong><span>' + r[3] + '</span>' +
        '<span class="spec-focus-badge">' + focusTag + '</span></div>' +
        '<div class="spec-rail-wrap"><div class="spec-rail">' +
        '<span class="spec-axis"></span><span class="spec-avg" style="left:50%"></span>' + pips +
        '<span class="spec-mark" style="left:' + posA.toFixed(1) + '%;background:' + c[0] + '"><span class="spec-mark-lbl" style="color:' + c[0] + ';' + lblAStyle + '">' + S.away + '</span></span>' +
        '<span class="spec-mark" style="left:' + posH.toFixed(1) + '%;background:' + c[1] + '"><span class="spec-mark-lbl" style="color:' + c[1] + ';' + lblHStyle + '">' + S.home + '</span></span>' +
        '</div></div>' +
        '<div class="spec-nums">' +
        '<span class="sn-pair"><span class="sn-tm">' + S.away + '</span><span class="' + (goodA ? 'c-good' : 'c-bad') + '">' + fmtU(va) + '</span><span class="sn-rk">' + ord(ra) + '</span></span>' +
        '<span class="sn-pair"><span class="sn-tm">' + S.home + '</span><span class="' + (goodH ? 'c-good' : 'c-bad') + '">' + fmtU(vh) + '</span><span class="sn-rk">' + ord(rh) + '</span></span>' +
        '</div></div>';
    }).join('');

    $('#ratings').innerHTML =
      '<div class="band-head"><div>' +
      '<div class="band-kicker">01 · OPPONENT-ADJUSTED LEAGUE SPECTRUM</div>' +
      '<h2 class="band-title">Unit Ratings (32 Teams)</h2>' +
      '<p class="band-sub">Each unit’s strength adjusted for opponent quality through Week ' + D.meta.through_week + '. Left tick = #32 worst, center = league average, right = #01 best.</p>' +
      '</div><div class="seg-mini" role="group" aria-label="Unit rating metric">' +
      '<button type="button" data-rm="epa" class="' + (mode === 'epa' ? 'on' : '') + '">EPA &amp; Pressure</button>' +
      '<button type="button" data-rm="succ" class="' + (mode === 'succ' ? 'on' : '') + '">Success Rate</button>' +
      '</div></div>' +
      '<div class="spec-hdr"><span>UNIT · WORST ← AVG → BEST</span><span>' + S.away + ' vs ' + S.home + '</span></div>' +
      body;

    $('#ratings').querySelectorAll('[data-rm]').forEach(function (b) {
      b.addEventListener('click', function () {
        S.ratingMode = b.getAttribute('data-rm');
        renderRatings();
      });
    });
  }

  /* ---------- Section 2: SIGNATURE GRAPHIC #1 — All-22 Pass-Zone Field ---------- */
  var DEPTHS = ['deep 20+', 'mid 10-19', 'short 0-9', 'behind LOS'];
  var SIDES = ['left', 'middle', 'right'];
  var DLAB = { 'deep 20+': 'Deep 20+ yds', 'mid 10-19': 'Intermediate 10–19 yds', 'short 0-9': 'Short 0–9 yds', 'behind LOS': 'Behind LOS' };
  var DSHORT = { 'deep 20+': '20+ YDS', 'mid 10-19': '10–19', 'short 0-9': '0–9', 'behind LOS': 'BEHIND' };

  function zoneTint(edge, n, scale) {
    var inten = Math.min(1, Math.abs(edge) / scale);
    var conf = 0.45 + 0.55 * Math.min(1, n / 30);
    return { col: edge >= 0 ? OFF : DEF, op: (0.09 + 0.62 * inten) * conf, inten: inten };
  }

  function passField(off, def, selKey) {
    var keys = [];
    DEPTHS.forEach(function (d) { SIDES.forEach(function (s) { keys.push(d + '|' + s); }); });
    var cells = MatchupCalc.edgeTable(D, off, def, keys, 'cell_off', 'cell_def');
    var byk = {};
    cells.forEach(function (c) { byk[c.key] = c; });
    var dep = MatchupCalc.edgeTable(D, off, def, DEPTHS, 'dep_off', 'dep_def');
    var loc = MatchupCalc.edgeTable(D, off, def, SIDES, 'loc_off', 'loc_def');

    var scale = Math.max(0.08, Math.max.apply(null, cells.map(function (c) { return Math.abs(c.edge); })));
    var mscale = Math.max(0.06, Math.max.apply(null, dep.concat(loc).map(function (c) { return Math.abs(c.edge); })));

    var W = 460, H = 472;
    var x0 = 26, cw = 98, gapX = 4;
    var gridW = 3 * cw + 2 * gapX; // 302
    var rowY = [34, 114, 194, 298]; // Extra gap between y=270 (end of short 0-9) and y=298 (start of behind LOS) for authentic LOS
    var rowH = [76, 76, 76, 70];
    var losY = 284;

    var o = ['<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Pass zone matchup field, ' + off + ' offense vs ' + def + ' defense">'];
    o.push('<defs>' +
      '<pattern id="lowSampleHatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">' +
      '<line x1="0" y1="0" x2="0" y2="8" stroke="#E5B85C" stroke-width="1.6" stroke-opacity="0.34"/>' +
      '</pattern>' +
      '</defs>');

    /* Field turf & subtle mowing stripes */
    o.push('<rect x="' + x0 + '" y="30" width="' + gridW + '" height="342" fill="#090C10" stroke="#2A303E" stroke-width="1.2"/>');
    for (var sIdx = 0; sIdx < 7; sIdx++) {
      if (sIdx % 2 === 0) {
        o.push('<rect x="' + x0 + '" y="' + (30 + sIdx * 48) + '" width="' + gridW + '" height="48" fill="#0E1319" opacity="0.55"/>');
      }
    }

    /* Sideline hash marks */
    for (var hy = 40; hy < 368; hy += 12) {
      o.push('<line x1="' + (x0 + 2) + '" x2="' + (x0 + 7) + '" y1="' + hy + '" y2="' + hy + '" stroke="#2A303E" stroke-width="1"/>');
      o.push('<line x1="' + (x0 + gridW - 7) + '" x2="' + (x0 + gridW - 2) + '" y1="' + hy + '" y2="' + hy + '" stroke="#2A303E" stroke-width="1"/>');
      o.push('<line x1="' + (x0 + cw + 2) + '" x2="' + (x0 + cw + 5) + '" y1="' + hy + '" y2="' + hy + '" stroke="#1D212B" stroke-width="1"/>');
      o.push('<line x1="' + (x0 + 2 * cw + gapX - 1) + '" x2="' + (x0 + 2 * cw + gapX + 2) + '" y1="' + hy + '" y2="' + hy + '" stroke="#1D212B" stroke-width="1"/>');
    }

    /* Lane headers */
    SIDES.forEach(function (s, i) {
      var lx = x0 + i * (cw + gapX) + cw / 2;
      o.push('<text x="' + lx + '" y="19" font-family="JetBrains Mono, monospace" font-size="9.5" fill="#9DA5B4" text-anchor="middle" letter-spacing="0.08em">' +
        (s === 'middle' ? 'MIDDLE' : 'OFFENSE ' + s.toUpperCase()) + '</text>');
    });
    o.push('<text x="' + (x0 + gridW + 18) + '" y="19" font-family="JetBrains Mono, monospace" font-size="9.5" fill="#646D7E" letter-spacing="0.08em">DEPTH TOTAL</text>');

    /* 12 Pass Zones + Right-rail Depth Totals */
    DEPTHS.forEach(function (d, r) {
      var y = rowY[r], h = rowH[r];
      SIDES.forEach(function (s, i) {
        var key = d + '|' + s;
        var c = byk[key];
        var t = zoneTint(c.edge, c.n, scale);
        var x = x0 + i * (cw + gapX);
        var low = c.n < 15;
        var isSel = key === selKey;

        /* Mini split bar width showing Off pull vs Def pull */
        var barMid = x + cw / 2;
        var offLen = Math.min(cw * 0.36, Math.abs(c.off_rel) / scale * cw * 0.36);
        var defLen = Math.min(cw * 0.36, Math.abs(c.def_rel) / scale * cw * 0.36);

        o.push('<g class="zone-cell' + (isSel ? ' active' : '') + '" data-k="' + esc(key) + '" tabindex="0" role="button" aria-label="' + esc(DLAB[d] + ' ' + s + ', edge ' + sgn(c.edge)) + '">' +
          '<rect x="' + (x + 2) + '" y="' + y + '" width="' + (cw - 4) + '" height="' + h + '" fill="' + t.col + '" fill-opacity="' + t.op.toFixed(3) + '" stroke="' + (low ? GOLD : '#252B37') + '" stroke-width="1" ' + (low ? 'stroke-dasharray="3 3"' : '') + '/>' +
          (low ? '<rect x="' + (x + 2) + '" y="' + y + '" width="' + (cw - 4) + '" height="' + h + '" fill="url(#lowSampleHatch)"/>' : '') +
          (low ? '<text x="' + (x + cw - 7) + '" y="' + (y + 12) + '" font-family="JetBrains Mono, monospace" font-size="8" fill="' + GOLD + '" text-anchor="end">LOW</text>' : '') +
          '<text x="' + (x + cw / 2) + '" y="' + (y + h / 2 - 2) + '" font-family="JetBrains Mono, monospace" font-size="17" font-weight="700" fill="#F2F4F8" text-anchor="middle">' + sgn(c.edge) + '</text>' +
          /* Mini off vs def balance tick */
          '<line x1="' + (barMid - cw * 0.36) + '" x2="' + (barMid + cw * 0.36) + '" y1="' + (y + h / 2 + 8) + '" y2="' + (y + h / 2 + 8) + '" stroke="#1D212B" stroke-width="2"/>' +
          '<rect x="' + (c.off_rel >= 0 ? barMid : barMid - offLen).toFixed(1) + '" y="' + (y + h / 2 + 6.5) + '" width="' + Math.max(1, offLen).toFixed(1) + '" height="3" fill="' + OFF + '" opacity="0.75"/>' +
          '<rect x="' + (c.def_rel >= 0 ? barMid : barMid - defLen).toFixed(1) + '" y="' + (y + h / 2 + 6.5) + '" width="' + Math.max(1, defLen).toFixed(1) + '" height="3" fill="' + DEF + '" opacity="0.75"/>' +
          '<line x1="' + barMid + '" x2="' + barMid + '" y1="' + (y + h / 2 + 5) + '" y2="' + (y + h / 2 + 11) + '" stroke="#9DA5B4" stroke-width="1"/>' +
          '<text x="' + (x + cw / 2) + '" y="' + (y + h - 8) + '" font-family="JetBrains Mono, monospace" font-size="9" fill="#9DA5B4" text-anchor="middle">n ' + c.off_n + '·' + c.def_n + '</text>' +
          /* Crisp reticle highlight */
          '<path class="z-hover" d="M' + (x + 2) + ' ' + (y + 10) + ' V' + y + ' H' + (x + 12) + ' M' + (x + cw - 12) + ' ' + y + ' H' + (x + cw - 2) + ' V' + (y + 10) + ' M' + (x + 2) + ' ' + (y + h - 10) + ' V' + (y + h) + ' H' + (x + 12) + ' M' + (x + cw - 12) + ' ' + (y + h) + ' H' + (x + cw - 2) + ' V' + (y + h - 10) + '" fill="none" stroke="#F2F4F8" stroke-width="1.6"/>' +
          '</g>');
      });

      /* Right marginal depth bar */
      var m = dep[r], rx = x0 + gridW + 18, cy = y + h / 2;
      var barC = rx + 46, half = 38;
      var len = Math.min(half, Math.abs(m.edge) / mscale * half);
      var mcol = m.edge >= 0 ? OFF : DEF;
      o.push('<text x="' + rx + '" y="' + (cy - 15) + '" font-family="JetBrains Mono, monospace" font-size="10" fill="#9DA5B4">' + DSHORT[d] + '</text>' +
        '<rect x="' + (barC - half) + '" y="' + (cy - 7) + '" width="' + (2 * half) + '" height="6" fill="#13161E"/>' +
        '<rect x="' + (m.edge >= 0 ? barC : barC - len).toFixed(1) + '" y="' + (cy - 7) + '" width="' + Math.max(2, len).toFixed(1) + '" height="6" fill="' + mcol + '"/>' +
        '<line x1="' + barC + '" x2="' + barC + '" y1="' + (cy - 9) + '" y2="' + (cy + 1) + '" stroke="#646D7E"/>' +
        '<text x="' + rx + '" y="' + (cy + 16) + '" font-family="JetBrains Mono, monospace" font-size="11.5" font-weight="700" fill="' + mcol + '">' + sgn(m.edge) + '</text>' +
        '<text x="' + (rx + 92) + '" y="' + (cy + 16) + '" font-family="JetBrains Mono, monospace" font-size="9" fill="#646D7E" text-anchor="end">' + m.off_n + '·' + m.def_n + '</text>');
    });

    /* Authentic Line of Scrimmage strictly between Short 0-9 and Behind LOS */
    o.push('<line x1="' + (x0 - 12) + '" x2="' + (x0 + gridW + 10) + '" y1="' + losY + '" y2="' + losY + '" stroke="#E5B85C" stroke-width="1.6" stroke-dasharray="6 4"/>');
    o.push('<rect x="' + (x0 - 20) + '" y="' + (losY - 7) + '" width="26" height="14" fill="#07080A" stroke="#E5B85C" stroke-width="1"/>');
    o.push('<text x="' + (x0 - 7) + '" y="' + (losY + 3) + '" font-family="JetBrains Mono, monospace" font-size="8.5" font-weight="700" fill="#E5B85C" text-anchor="middle">LOS</text>');

    /* Schematic 5-man O-Line along the LOS + QB marker behind it */
    var centerX = x0 + gridW / 2;
    [-28, -14, 0, 14, 28].forEach(function (dx, idx) {
      if (idx === 2) {
        o.push('<rect x="' + (centerX + dx - 4) + '" y="' + (losY - 4) + '" width="8" height="8" fill="#0D0F14" stroke="#9DA5B4" stroke-width="1.3"/>');
      } else {
        o.push('<circle cx="' + (centerX + dx) + '" cy="' + losY + '" r="4" fill="#0D0F14" stroke="#9DA5B4" stroke-width="1.3"/>');
      }
    });
    o.push('<circle cx="' + centerX + '" cy="' + (losY + 26) + '" r="5" fill="#F2F4F8" opacity="0.18" stroke="#F2F4F8" stroke-width="1.1"/>');
    o.push('<text x="' + centerX + '" y="' + (losY + 39) + '" font-family="JetBrains Mono, monospace" font-size="8" fill="#9DA5B4" text-anchor="middle">QB</text>');

    /* Bottom lateral rails */
    var botY = 398;
    o.push('<text x="' + x0 + '" y="' + (botY - 6) + '" font-family="JetBrains Mono, monospace" font-size="9" fill="#646D7E" letter-spacing="0.08em">LATERAL TOTALS (ALL DEPTHS)</text>');
    SIDES.forEach(function (s, i) {
      var m = loc[i], cx = x0 + i * (cw + gapX) + cw / 2, half = 34;
      var len = Math.min(half, Math.abs(m.edge) / mscale * half), lcol = m.edge >= 0 ? OFF : DEF;
      o.push('<rect x="' + (cx - half) + '" y="' + (botY + 6) + '" width="' + (2 * half) + '" height="6" fill="#13161E"/>' +
        '<rect x="' + (m.edge >= 0 ? cx : cx - len).toFixed(1) + '" y="' + (botY + 6) + '" width="' + Math.max(2, len).toFixed(1) + '" height="6" fill="' + lcol + '"/>' +
        '<line x1="' + cx + '" x2="' + cx + '" y1="' + (botY + 4) + '" y2="' + (botY + 14) + '" stroke="#646D7E"/>' +
        '<text x="' + cx + '" y="' + (botY + 30) + '" font-family="JetBrains Mono, monospace" font-size="12" font-weight="700" fill="' + lcol + '" text-anchor="middle">' + sgn(m.edge) + '</text>' +
        '<text x="' + cx + '" y="' + (botY + 43) + '" font-family="JetBrains Mono, monospace" font-size="9" fill="#646D7E" text-anchor="middle">n ' + m.off_n + '·' + m.def_n + '</text>');
    });

    o.push('</svg>');
    return { svg: o.join(''), cells: byk, dep: dep, loc: loc, scale: scale };
  }

  function passLab(k) {
    var p = k.split('|');
    return (p[0] === 'behind LOS' ? 'Behind LOS' : p[0].replace('-', '–')) + ' · ' + (p[1] === 'middle' ? 'Middle' : 'Offense ' + p[1]);
  }

  function renderPass() {
    var o = S.view, d = other(o), off = S[o], def = S[d];
    var keys = [];
    DEPTHS.forEach(function (dp) { SIDES.forEach(function (sd) { keys.push(dp + '|' + sd); }); });
    var initialCells = MatchupCalc.edgeTable(D, off, def, keys, 'cell_off', 'cell_def');
    var validCells = initialCells.filter(function (c) { return c.n >= 15; });
    validCells.sort(function (a, b) { return Math.abs(b.edge) - Math.abs(a.edge); });
    if (!S.selPass || !initialCells.find(function (c) { return c.key === S.selPass; })) {
      S.selPass = validCells.length ? validCells[0].key : initialCells[0].key;
    }

    var f = passField(off, def, S.selPass);
    var okArr = Object.keys(f.cells).map(function (k) { return f.cells[k]; }).filter(function (c) { return c.n >= 15; });
    okArr.sort(function (a, b) { return b.edge - a.edge; });
    var best = okArr[0], worst = okArr[okArr.length - 1];
    var depSorted = f.dep.slice().sort(function (a, b) { return b.edge - a.edge; });
    var depBest = depSorted[0], depWorst = depSorted[depSorted.length - 1];

    function buildPassInspector(key) {
      var c = f.cells[key];
      var lgBase = D.league.cell[key];
      var who = c.edge >= 0 ? off + ' offense' : def + ' defense';
      var offW = Math.min(50, Math.abs(c.off_rel) / f.scale * 50);
      var defW = Math.min(50, Math.abs(c.def_rel) / f.scale * 50);
      var offStyle = (c.off_rel >= 0 ? 'left:50%;background:' + OFF : 'right:50%;background:' + DEF) + ';width:' + Math.max(1.5, offW).toFixed(1) + '%';
      var defStyle = (c.def_rel >= 0 ? 'left:50%;background:' + OFF : 'right:50%;background:' + DEF) + ';width:' + Math.max(1.5, defW).toFixed(1) + '%';

      return '<div class="insp-kicker">SELECTED PASS ZONE · TAP FIELD TO INSPECT</div>' +
        '<div class="insp-title"><span>' + esc(passLab(key)) + '</span><span class="insp-edge ' + (c.edge >= 0 ? 'c-off' : 'c-def') + '">' + sgn(c.edge, 3) + '</span></div>' +
        '<div class="insp-rows">' +
        '<div class="insp-row"><span class="insp-row-lbl">' + off + ' offense vs league (' + c.off_n + ' att)</span><span class="insp-row-val">' + sgn(c.off_rel, 3) + '</span>' +
        '<div class="insp-bar-track"><span class="insp-bar-mid"></span><span class="insp-bar-fill" style="' + offStyle + '"></span></div></div>' +
        '<div class="insp-row"><span class="insp-row-lbl">' + def + ' defense allowed vs league (' + c.def_n + ' att)</span><span class="insp-row-val">' + sgn(c.def_rel, 3) + '</span>' +
        '<div class="insp-bar-track"><span class="insp-bar-mid"></span><span class="insp-bar-fill" style="' + defStyle + '"></span></div></div>' +
        '</div>' +
        '<div class="insp-meta">League avg in zone: ' + sgn(lgBase, 3) + ' EPA/att · Edge favors <strong>' + who + '</strong></div>' +
        (c.n < 15 ? '<div class="insp-warn">Very small sample (min n = ' + c.n + ' &lt; 15). Treat this zone as noisy.</div>' : '');
    }

    $('#pass').innerHTML =
      '<div class="band-head"><div>' +
      '<div class="band-kicker">02 · ALL-22 PASSING MAP</div>' +
      '<h2 class="band-title">Pass-Zone Field · ' + off + ' vs ' + def + '</h2>' +
      '<p class="band-sub">EPA per attempt relative to league average in each zone (offense created + defense allowed). Line of scrimmage separates Short 0–9 from Behind LOS.</p>' +
      '</div></div>' +
      '<div class="asym-viz" id="passcard">' +
      '<div class="viz-stage">' + f.svg + '</div>' +
      '<div>' +
      '<div class="inspector" id="pdetail">' + buildPassInspector(S.selPass) + '</div>' +
      '<ul class="readout-list">' +
      (best ? '<li>Strongest edge for <b>' + off + '</b>: ' + esc(passLab(best.key)) + ' (<span class="mono">' + sgn(best.edge) + '</span>/att across ' + best.off_n + ' and ' + best.def_n + ' throws).</li>' : '') +
      (worst && worst.edge < 0 ? '<li>Strongest edge for <b>' + def + '</b>: ' + esc(passLab(worst.key)) + ' (<span class="mono">' + sgn(worst.edge) + '</span>/att across ' + worst.off_n + ' and ' + worst.def_n + ' throws).</li>' : '') +
      '<li>Largest depth gap: ' + (Math.abs(depBest.edge) >= Math.abs(depWorst.edge)
        ? '<b>' + off + '</b> ' + DLAB[depBest.key].toLowerCase() + ' (<span class="mono">' + sgn(depBest.edge) + '</span>)'
        : '<b>' + def + '</b> ' + DLAB[depWorst.key].toLowerCase() + ' (<span class="mono">' + sgn(depWorst.edge) + '</span>)') + '.</li>' +
      '</ul>' +
      '<p class="footnote">Public play-by-play has no coverage or assignment labels, so this maps <i>where</i> throws land rather than who covers whom. Zones are shrunk toward league average (k = ' + D.meta.k_pass + ') and do not feed the spread prediction directly.</p>' +
      '</div></div>';

    var card = $('#passcard');
    function selectZone(k) {
      S.selPass = k;
      card.querySelectorAll('.zone-cell').forEach(function (el) {
        el.classList.toggle('active', el.getAttribute('data-k') === k);
      });
      $('#pdetail').innerHTML = buildPassInspector(k);
    }
    card.addEventListener('click', function (e) {
      var g = e.target.closest('.zone-cell');
      if (g) selectZone(g.getAttribute('data-k'));
    });
    card.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') {
        var g = e.target.closest && e.target.closest('.zone-cell');
        if (g) { e.preventDefault(); selectZone(g.getAttribute('data-k')); }
      }
    });
  }

  /* ---------- Section 3: SIGNATURE GRAPHIC #2 — Run-Gap Trenches ---------- */
  var ZONES = ['left end', 'left tackle', 'left guard', 'middle', 'right guard', 'right tackle', 'right end'];
  var ZSHORT = { 'left end': 'LE', 'left tackle': 'LT', 'left guard': 'LG', 'middle': 'MID', 'right guard': 'RG', 'right tackle': 'RT', 'right end': 'RE' };
  var ZNAME = { 'left end': 'Left end', 'left tackle': 'Left tackle', 'left guard': 'Left guard', 'middle': 'Middle / A-gap', 'right guard': 'Right guard', 'right tackle': 'Right tackle', 'right end': 'Right end' };

  function runGraphic(off, def, selKey) {
    var rows = MatchupCalc.edgeTable(D, off, def, ZONES, 'run_off', 'run_def');
    var scale = Math.max(0.08, Math.max.apply(null, rows.map(function (r) { return Math.abs(r.edge); })));

    var W = 460, H = 352;
    var x0 = 32, laneW = 54, gap = 4;
    var gridW = 7 * laneW + 6 * gap; // 402
    var losY = 186;
    var maxUp = 124, maxDown = 74;

    var o = ['<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Run gap trenches matchup, ' + off + ' vs ' + def + '">'];
    o.push('<defs>' +
      '<pattern id="runLowHatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">' +
      '<line x1="0" y1="0" x2="0" y2="7" stroke="#E5B85C" stroke-width="1.5" stroke-opacity="0.38"/>' +
      '</pattern>' +
      '</defs>');

    /* Field canvas & yardage ruler lines */
    o.push('<rect x="' + x0 + '" y="26" width="' + gridW + '" height="270" fill="#090C10" stroke="#2A303E" stroke-width="1"/>');
    o.push('<text x="' + x0 + '" y="17" font-family="JetBrains Mono, monospace" font-size="9" fill="' + OFF + '" letter-spacing="0.08em">▲ UPFIELD SURGE (OFFENSE EDGE)</text>');
    o.push('<text x="' + (x0 + gridW) + '" y="17" font-family="JetBrains Mono, monospace" font-size="9" fill="' + DEF + '" text-anchor="end" letter-spacing="0.08em">▼ STUFFED IN BACKFIELD (DEF EDGE)</text>');

    [losY - 62, losY - 124, losY + 42].forEach(function (ry) {
      o.push('<line x1="' + x0 + '" x2="' + (x0 + gridW) + '" y1="' + ry + '" y2="' + ry + '" stroke="#171B24" stroke-width="1"/>');
    });

    /* Scale markers on left edge */
    o.push('<text x="' + (x0 - 5) + '" y="' + (losY - 120) + '" font-family="JetBrains Mono, monospace" font-size="8" fill="#646D7E" text-anchor="end">+' + scale.toFixed(2) + '</text>');
    o.push('<text x="' + (x0 - 5) + '" y="' + (losY + 3) + '" font-family="JetBrains Mono, monospace" font-size="8.5" font-weight="700" fill="#E5B85C" text-anchor="end">LOS</text>');
    o.push('<text x="' + (x0 - 5) + '" y="' + (losY + 72) + '" font-family="JetBrains Mono, monospace" font-size="8" fill="#646D7E" text-anchor="end">' + MINUS + scale.toFixed(2) + '</text>');

    /* Run Lanes */
    rows.forEach(function (r, i) {
      var lx = x0 + i * (laneW + gap), cx = lx + laneW / 2;
      var low = r.n < 15, isSel = r.key === selKey;
      var ratio = Math.min(1, Math.abs(r.edge) / scale);
      var col = r.edge >= 0 ? OFF : DEF;

      o.push('<g class="zone-cell' + (isSel ? ' active' : '') + '" data-k="' + esc(r.key) + '" tabindex="0" role="button" aria-label="' + esc(ZNAME[r.key] + ', edge ' + sgn(r.edge)) + '">');
      o.push('<rect x="' + lx + '" y="26" width="' + laneW + '" height="270" fill="' + (isSel ? 'rgba(255,255,255,0.035)' : 'transparent') + '" stroke="' + (isSel ? '#9DA5B4' : '#161A22') + '" stroke-width="' + (isSel ? '1.2' : '0.8') + '"/>');

      if (r.edge >= 0) {
        var hUp = Math.max(18, 18 + ratio * (maxUp - 24));
        var topY = losY - hUp;
        var poly = (cx - 11) + ',' + losY + ' ' + (cx - 7) + ',' + (topY + 12) + ' ' + (cx - 14) + ',' + (topY + 12) + ' ' + cx + ',' + topY + ' ' + (cx + 14) + ',' + (topY + 12) + ' ' + (cx + 7) + ',' + (topY + 12) + ' ' + (cx + 11) + ',' + losY;
        o.push('<polygon points="' + poly + '" fill="' + col + '" fill-opacity="' + (low ? '0.35' : '0.82') + '" stroke="' + (low ? GOLD : col) + '" stroke-width="1" ' + (low ? 'stroke-dasharray="3 2"' : '') + '/>');
        if (low) o.push('<polygon points="' + poly + '" fill="url(#runLowHatch)"/>');
        o.push('<text x="' + cx + '" y="' + (topY - 6) + '" font-family="JetBrains Mono, monospace" font-size="11.5" font-weight="700" fill="' + col + '" text-anchor="middle">' + sgn(r.edge) + '</text>');
      } else {
        var hDn = Math.max(16, 16 + ratio * (maxDown - 20));
        var botY = losY + hDn;
        var dPoly = (cx - 13) + ',' + losY + ' ' + (cx + 13) + ',' + losY + ' ' + (cx + 7) + ',' + (botY - 10) + ' ' + (cx + 12) + ',' + (botY - 10) + ' ' + cx + ',' + botY + ' ' + (cx - 12) + ',' + (botY - 10) + ' ' + (cx - 7) + ',' + (botY - 10);
        o.push('<polygon points="' + dPoly + '" fill="' + col + '" fill-opacity="' + (low ? '0.35' : '0.82') + '" stroke="' + (low ? GOLD : col) + '" stroke-width="1" ' + (low ? 'stroke-dasharray="3 2"' : '') + '/>');
        if (low) o.push('<polygon points="' + dPoly + '" fill="url(#runLowHatch)"/>');
        o.push('<line x1="' + (cx - 16) + '" x2="' + (cx + 16) + '" y1="' + losY + '" y2="' + losY + '" stroke="' + col + '" stroke-width="3"/>');
        o.push('<text x="' + cx + '" y="' + (botY + 13) + '" font-family="JetBrains Mono, monospace" font-size="11.5" font-weight="700" fill="' + col + '" text-anchor="middle">' + sgn(r.edge) + '</text>');
      }

      /* Footer Lane Tag + Carries */
      o.push('<text x="' + cx + '" y="314" font-family="JetBrains Mono, monospace" font-size="10.5" font-weight="700" fill="' + (isSel ? '#F2F4F8' : '#9DA5B4') + '" text-anchor="middle">' + ZSHORT[r.key] + (low ? '*' : '') + '</text>');
      o.push('<text x="' + cx + '" y="328" font-family="JetBrains Mono, monospace" font-size="9" fill="#646D7E" text-anchor="middle">' + r.off_n + '·' + r.def_n + '</text>');
      o.push('</g>');
    });

    /* Horizontal Line of Scrimmage + Schematic O-Line & RB */
    o.push('<line x1="' + (x0 - 2) + '" x2="' + (x0 + gridW + 2) + '" y1="' + losY + '" y2="' + losY + '" stroke="#E5B85C" stroke-width="1.3" stroke-dasharray="5 3" opacity="0.85"/>');

    /* Schematic OL sits at boundary seams/anchors without blocking center arrows */
    var blockers = [
      { x: x0 + 0.5 * (laneW + gap) - 2, lbl: 'TE', ghost: true },
      { x: x0 + 1.5 * (laneW + gap) - 2, lbl: 'LT' },
      { x: x0 + 2.5 * (laneW + gap) - 2, lbl: 'LG' },
      { x: x0 + 3.5 * (laneW + gap) - 2, lbl: 'C', c: true },
      { x: x0 + 4.5 * (laneW + gap) - 2, lbl: 'RG' },
      { x: x0 + 5.5 * (laneW + gap) - 2, lbl: 'RT' },
      { x: x0 + 6.5 * (laneW + gap) - 2, lbl: 'TE', ghost: true }
    ];
    blockers.forEach(function (b) {
      var bx = b.x;
      if (b.c) {
        o.push('<rect x="' + (bx - 5) + '" y="' + (losY - 5) + '" width="10" height="10" fill="#07080A" stroke="#F2F4F8" stroke-width="1.3"/>');
      } else {
        o.push('<circle cx="' + bx + '" cy="' + losY + '" r="5" fill="#07080A" stroke="' + (b.ghost ? '#646D7E' : '#CBD2DD') + '" stroke-width="1.2" ' + (b.ghost ? 'stroke-dasharray="2 2"' : '') + '/>');
      }
    });

    /* RB backfield anchor */
    var rbX = x0 + gridW / 2, rbY = 281;
    o.push('<circle cx="' + rbX + '" cy="' + rbY + '" r="6" fill="#0D0F14" stroke="#F2F4F8" stroke-width="1.3"/>');
    o.push('<text x="' + rbX + '" y="' + (rbY + 3) + '" font-family="JetBrains Mono, monospace" font-size="7" font-weight="700" fill="#F2F4F8" text-anchor="middle">RB</text>');

    o.push('</svg>');
    return { svg: o.join(''), rows: rows, scale: scale };
  }

  function renderRun() {
    var o = S.view, d = other(o), off = S[o], def = S[d], A = T(off), B = T(def);
    var baseRows = MatchupCalc.edgeTable(D, off, def, ZONES, 'run_off', 'run_def');
    var validRows = baseRows.filter(function (r) { return r.n >= 15; });
    validRows.sort(function (a, b) { return Math.abs(b.edge) - Math.abs(a.edge); });
    if (!S.selRun || !baseRows.find(function (r) { return r.key === S.selRun; })) {
      S.selRun = validRows.length ? validRows[0].key : baseRows[0].key;
    }

    var g = runGraphic(off, def, S.selRun);
    var okr = g.rows.filter(function (r) { return r.n >= 15; }).sort(function (a, b) { return b.edge - a.edge; });
    var bestO = okr[0], bestD = okr[okr.length - 1];
    var rt = A.ratings.run_epa_off + B.ratings.run_epa_def;
    var pa = A.run_profile, pb = B.run_profile, L = D.league, c = teamColors();
    var offCol = o === 'away' ? c[0] : c[1], defCol = o === 'away' ? c[1] : c[0];

    function buildRunInspector(key) {
      var r = g.rows.find(function (x) { return x.key === key; });
      var lgBase = D.league.run[key];
      var who = r.edge >= 0 ? off + ' offense' : def + ' defense';
      var offW = Math.min(50, Math.abs(r.off_rel) / g.scale * 50);
      var defW = Math.min(50, Math.abs(r.def_rel) / g.scale * 50);
      var offStyle = (r.off_rel >= 0 ? 'left:50%;background:' + OFF : 'right:50%;background:' + DEF) + ';width:' + Math.max(1.5, offW).toFixed(1) + '%';
      var defStyle = (r.def_rel >= 0 ? 'left:50%;background:' + OFF : 'right:50%;background:' + DEF) + ';width:' + Math.max(1.5, defW).toFixed(1) + '%';

      return '<div class="insp-kicker">SELECTED RUN LANE · TAP LANE TO INSPECT</div>' +
        '<div class="insp-title"><span>' + esc(ZNAME[key]) + '</span><span class="insp-edge ' + (r.edge >= 0 ? 'c-off' : 'c-def') + '">' + sgn(r.edge, 3) + '</span></div>' +
        '<div class="insp-rows">' +
        '<div class="insp-row"><span class="insp-row-lbl">' + off + ' offense vs league (' + r.off_n + ' car)</span><span class="insp-row-val">' + sgn(r.off_rel, 3) + '</span>' +
        '<div class="insp-bar-track"><span class="insp-bar-mid"></span><span class="insp-bar-fill" style="' + offStyle + '"></span></div></div>' +
        '<div class="insp-row"><span class="insp-row-lbl">' + def + ' defense allowed vs league (' + r.def_n + ' car)</span><span class="insp-row-val">' + sgn(r.def_rel, 3) + '</span>' +
        '<div class="insp-bar-track"><span class="insp-bar-mid"></span><span class="insp-bar-fill" style="' + defStyle + '"></span></div></div>' +
        '</div>' +
        '<div class="insp-meta">League avg in lane: ' + sgn(lgBase, 3) + ' EPA/car · Edge favors <strong>' + who + '</strong></div>' +
        (r.n < 15 ? '<div class="insp-warn">Very small sample (min n = ' + r.n + ' &lt; 15). Treat with caution.</div>' : '');
    }

    function bulletHtml(title, vOff, vDef, vLg, maxP) {
      return '<div><div class="bullet-item-head"><span>' + title + '</span>' +
        '<span class="mono"><span style="color:' + offCol + '">' + off + ' ' + pct(vOff) + '</span> · <span style="color:' + defCol + '">' + def + ' ' + pct(vDef) + '</span> · <span style="color:var(--mute)">Lg ' + pct(vLg) + '</span></span></div>' +
        '<div class="bullet-track">' +
        '<span class="bullet-bar" style="width:' + Math.min(100, vOff / maxP * 100).toFixed(1) + '%;background:' + offCol + '"></span>' +
        '<span class="bullet-bar b2" style="width:' + Math.min(100, vDef / maxP * 100).toFixed(1) + '%;background:' + defCol + '"></span>' +
        '<span class="bullet-lg" style="left:' + Math.min(98, vLg / maxP * 100).toFixed(1) + '%" title="League average"></span>' +
        '</div></div>';
    }

    $('#run').innerHTML =
      '<div class="band-head"><div>' +
      '<div class="band-kicker">03 · TRENCHES &amp; GAP SURGE</div>' +
      '<h2 class="band-title">Run-Gap Lanes · ' + off + ' vs ' + def + '</h2>' +
      '<p class="band-sub">Where the ballcarrier crosses the line of scrimmage. Mint arrows surge upfield when the offense holds the edge; coral wedges penetrate the backfield when the defense wins the gap.</p>' +
      '</div></div>' +
      '<div class="asym-viz" id="runcard">' +
      '<div class="viz-stage">' + g.svg + '</div>' +
      '<div>' +
      '<div class="inspector" id="rdetail">' + buildRunInspector(S.selRun) + '</div>' +
      '<ul class="readout-list">' +
      '<li>Overall opponent-adjusted run edge: <b class="mono ' + (rt >= 0 ? 'c-off' : 'c-def') + '">' + sgn(rt, 3) + '</b> EPA/carry, favoring <b>' + (rt >= 0 ? off + ' offense' : def + ' defense') + '</b>.</li>' +
      (bestO ? '<li>Best lane for <b>' + off + '</b>: ' + esc(bestO.key) + ' (<span class="mono">' + sgn(bestO.edge) + '</span>, ' + bestO.off_n + ' and ' + bestO.def_n + ' carries).</li>' : '') +
      (bestD && bestD.edge < 0 ? '<li>Strongest lane for <b>' + def + '</b>: ' + esc(bestD.key) + ' (<span class="mono">' + sgn(bestD.edge) + '</span>).</li>' : '') +
      '</ul>' +
      '<div class="run-bullets">' +
      bulletHtml('Explosive runs (10+ yds)', pa.off_explosive, pb.def_explosive_allowed, L.run_explosive, 0.22) +
      bulletHtml('Stuffed at/behind LOS (≤0 yds)', pa.off_stuff, pb.def_stuff, L.run_stuff, 0.34) +
      '</div>' +
      '<p class="footnote">White line tick = league average. O-line symbols mark gap alignment only, not individual blocker grades. Lanes are shrunk toward league average (k = ' + D.meta.k_run + ').</p>' +
      '</div></div>';

    var card = $('#runcard');
    function selectLane(k) {
      S.selRun = k;
      card.querySelectorAll('.zone-cell').forEach(function (el) {
        el.classList.toggle('active', el.getAttribute('data-k') === k);
      });
      $('#rdetail').innerHTML = buildRunInspector(k);
    }
    card.addEventListener('click', function (e) {
      var cEl = e.target.closest('.zone-cell');
      if (cEl) selectLane(cEl.getAttribute('data-k'));
    });
    card.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') {
        var cEl = e.target.closest && e.target.closest('.zone-cell');
        if (cEl) { e.preventDefault(); selectLane(cEl.getAttribute('data-k')); }
      }
    });
  }

  /* ---------- Section 4: Protection vs Pass Rush & QB Clean/Hit Split ---------- */
  function renderProt() {
    var o = S.view, d = other(o), off = S[o], def = S[d], A = T(off), B = T(def), L = D.league.hurry_rate;
    var exp = Math.max(0, L + A.ratings.hurry_off + B.ratings.hurry_def);
    var edge = A.ratings.hurry_off + B.ratings.hurry_def;
    var selQB = S[o + 'QB'];
    var q = A.qbs.find(function (x) { return x.name === selQB; }) || A.qbs[0];

    var gaugeMax = 0.28;
    var expPct = Math.min(100, exp / gaugeMax * 100);
    var lgPct = Math.min(100, L / gaugeMax * 100);
    var edgeColor = edge > 0.004 ? DEF : edge < -0.004 ? OFF : '#9DA5B4';
    var edgeNote = edge > 0.004 ? def + ' pass rush holds the front edge' : edge < -0.004 ? off + ' line holds the front edge' : 'Protection vs rush grades near even';

    var clean = q.epa_clean, hit = q.epa_hit;
    var gap = (clean != null && hit != null) ? hit - clean : null;
    var barScale = Math.max(0.8, Math.abs(clean || 0), Math.abs(hit || 0));
    function qbBar(lbl, val, col) {
      if (val == null) return '<div class="qbb-row"><span>' + lbl + '</span><span class="mono" style="color:var(--mute);grid-column:2/4">Too few hits to show</span></div>';
      var w = Math.min(50, Math.abs(val) / barScale * 50);
      var style = (val >= 0 ? 'left:50%;' : 'right:50%;') + 'width:' + Math.max(2, w).toFixed(1) + '%;background:' + col;
      return '<div class="qbb-row"><span>' + lbl + '</span>' +
        '<div class="qbb-track"><span class="qbb-mid"></span><span class="qbb-fill" style="' + style + '"></span></div>' +
        '<span class="mono" style="text-align:right;font-weight:700;color:' + col + '">' + sgn(val, 2) + '</span></div>';
    }

    $('#prot').innerHTML =
      '<div class="band-head"><div>' +
      '<div class="band-kicker">04 · POCKET &amp; PRESSURE</div>' +
      '<h2 class="band-title">Protection vs Pass Rush · ' + off + ' vs ' + def + '</h2>' +
      '<p class="band-sub">Uses sacks + QB hits as a pressure proxy (not charted pressures). ' + esc(edgeNote) + '.</p>' +
      '</div></div>' +
      '<div class="prot-grid">' +
      '<div class="prot-panel">' +
      '<h3><span>EXPECTED SACK-OR-HIT RATE</span><span style="color:' + edgeColor + '">' + (edge > 0.004 ? def + ' EDGE' : edge < -0.004 ? off + ' EDGE' : 'EVEN') + '</span></h3>' +
      '<div class="gauge-wrap">' +
      '<div class="gauge-num"><span class="gauge-big" style="color:' + edgeColor + '">' + pct(exp) + '</span><span class="mono" style="font-size:12px;color:var(--mute)">vs ' + pct(L) + ' NFL avg</span></div>' +
      '<div class="gauge-track"><span class="gauge-fill" style="width:' + expPct.toFixed(1) + '%;background:' + edgeColor + '"></span><span class="gauge-tick" style="left:' + lgPct.toFixed(1) + '%" title="League avg ' + pct(L) + '"></span></div>' +
      '</div>' +
      '<table class="prot-tbl"><tbody>' +
      '<tr><td>' + off + ' protection (allowed vs avg)</td><td class="mono ' + (A.ratings.hurry_off <= 0 ? 'c-good' : 'c-bad') + '">' + sgn(A.ratings.hurry_off * 100, 1) + ' pts</td><td class="mono" style="color:var(--mute)">' + ord(A.ranks.hurry_off) + ' / 32</td></tr>' +
      '<tr><td>' + def + ' pass rush (created vs avg)</td><td class="mono ' + (B.ratings.hurry_def >= 0 ? 'c-bad' : 'c-good') + '">' + sgn(B.ratings.hurry_def * 100, 1) + ' pts</td><td class="mono" style="color:var(--mute)">' + ord(B.ranks.hurry_def) + ' / 32</td></tr>' +
      '</tbody></table></div>' +
      '<div class="prot-panel">' +
      '<h3><span>' + esc(q.name) + ' (' + off + ') POCKET SPLIT</span><span>' + q.dropbacks + ' DROPBACKS</span></h3>' +
      '<div class="qb-split-kpis">' +
      '<div class="qb-kpi"><div class="k">SACK/HIT %</div><div class="v">' + pct(q.sack_or_hit_rate) + '</div></div>' +
      '<div class="qb-kpi"><div class="k">CPOE</div><div class="v">' + (q.cpoe == null ? '—' : sgn(q.cpoe, 1)) + '</div></div>' +
      '<div class="qb-kpi"><div class="k">HIT DROP-OFF</div><div class="v" style="color:' + (gap != null ? DEF : 'var(--mute)') + '">' + (gap != null ? sgn(gap, 2) : '—') + '</div></div>' +
      '</div>' +
      '<div class="qb-bars">' +
      qbBar('Clean pocket', clean, OFF) +
      qbBar('Sacked / hit', hit, DEF) +
      '</div>' +
      '<p class="footnote" style="margin-top:10px">' + (A.qbs.length > 1 && selQB === '__rated__' ? 'Showing primary starter (' + q.dropbacks + ' dropbacks). Switch QB in the Scenario Desk above to inspect backups.' : 'Bigger clean-vs-hit drop-offs amplify the pass-rush edge.') + '</p>' +
      '</div></div>';
  }

  /* ---------- Section 5: Scheme & Key Personnel ---------- */
  function renderScheme() {
    var a = T(S.away).scheme, h = T(S.home).scheme, L = D.league.scheme, c = teamColors();
    var rows = [
      ['Neutral pass rate', a.neutral_pass_rate, h.neutral_pass_rate, L.neutral_pass_rate, 'p', 0.14],
      ['PROE (vs expected)', a.proe, h.proe, 0, 'pp', 14],
      ['Shotgun rate', a.shotgun, h.shotgun, L.shotgun, 'p', 0.25],
      ['No-huddle rate', a.no_huddle, h.no_huddle, L.no_huddle, 'p', 0.14],
      ['Plays per game', a.plays_pg, h.plays_pg, L.plays_pg, 'n', 8],
      ['20+ yd pass (off)', a.explosive_pass_off, h.explosive_pass_off, L.explosive_pass, 'p', 0.06],
      ['20+ yd pass allowed', a.explosive_pass_allowed, h.explosive_pass_allowed, L.explosive_pass, 'p', 0.06],
      ['Avg air yards thrown', a.air_yards_off, h.air_yards_off, L.air_yards, 'n', 2.4],
      ['Avg air yards allowed', a.air_yards_allowed, h.air_yards_allowed, L.air_yards, 'n', 2.4]
    ];
    function f(v, t) {
      if (v == null) return '—';
      return t === 'p' ? pct(v) : t === 'pp' ? sgn(v, 1) + 'p' : v.toFixed(1);
    }
    function dotTrack(va, vh, lg, span) {
      var pa = Math.max(6, Math.min(94, 50 + ((va - lg) / span) * 42));
      var ph = Math.max(6, Math.min(94, 50 + ((vh - lg) / span) * 42));
      return '<div class="dot-track"><span class="dot-line"></span><span class="dot-lg"></span>' +
        '<span class="dot-pt" style="left:' + pa.toFixed(1) + '%;background:' + c[0] + '"></span>' +
        '<span class="dot-pt" style="left:' + ph.toFixed(1) + '%;background:' + c[1] + '"></span></div>';
    }

    $('#scheme').innerHTML =
      '<div class="band-head"><div>' +
      '<div class="band-kicker">05A · TEMPO &amp; TENDENCIES</div>' +
      '<h2 class="band-title">Scheme Profile</h2>' +
      '<p class="band-sub">Neutral = 1st/2nd down, close score, outside two-minute drill.</p>' +
      '</div></div>' +
      '<table class="scheme-tbl"><thead><tr><th>METRIC</th><th style="color:' + c[0] + '">' + S.away + '</th><th style="text-align:center">VS AVG</th><th style="color:' + c[1] + '">' + S.home + '</th><th>LG</th></tr></thead><tbody>' +
      rows.map(function (r) {
        var lgStr = r[4] === 'pp' ? '0.0p' : f(r[3], r[4]);
        return '<tr><td>' + r[0] + '</td><td>' + f(r[1], r[4]) + '</td><td>' + dotTrack(r[1], r[2], r[3], r[5]) + '</td><td>' + f(r[2], r[4]) + '</td><td style="color:var(--mute)">' + lgStr + '</td></tr>';
      }).join('') +
      '</tbody></table>';
  }

  function renderPlayers() {
    var o = S.view, off = S[o], A = T(off);
    var c = teamColors(), col = o === 'away' ? c[0] : c[1];
    var maxShare = Math.max(0.25, Math.max.apply(null, A.receivers.map(function (r) { return r.target_share; }).concat([0.25])));
    var maxExp = Math.max(0.15, Math.max.apply(null, A.rushers.map(function (r) { return r.explosive; }).concat([0.15])));

    $('#players').innerHTML =
      '<div class="band-head"><div>' +
      '<div class="band-kicker">05B · ACTIVE OFFENSE</div>' +
      '<h2 class="band-title">Key Personnel · <span style="color:' + col + '">' + off + '</span></h2>' +
      '<p class="band-sub">Season receiving and rushing leaders for the active offense.</p>' +
      '</div></div>' +
      '<div class="tbl-scroll"><table class="pl-tbl"><thead><tr><th>RECEIVER</th><th>TGT</th><th>SHARE</th><th>YDS</th><th>CATCH</th><th>aDOT</th><th>EPA/TGT*</th></tr></thead><tbody>' +
      A.receivers.map(function (r) {
        var sw = Math.min(100, r.target_share / maxShare * 100);
        return '<tr><td>' + esc(r.name) + '</td><td>' + r.targets + '</td>' +
          '<td>' + pct(r.target_share, 0) + '<span class="pl-bar"><i style="width:' + sw.toFixed(0) + '%;background:' + col + '"></i></span></td>' +
          '<td>' + (r.yds != null ? r.yds : '—') + '</td>' +
          '<td>' + pct(r.catch_rate, 0) + '</td><td>' + r.adot.toFixed(1) + '</td>' +
          '<td class="' + (r.epa_tgt_shrunk >= 0 ? 'c-good' : 'c-bad') + '">' + sgn(r.epa_tgt_shrunk) + '</td></tr>';
      }).join('') +
      '</tbody></table></div>' +
      '<div class="tbl-scroll"><table class="pl-tbl"><thead><tr><th>RUNNER</th><th>CAR</th><th>YPC</th><th>EPA/CAR</th><th>SUCC</th><th>10+ YDS</th></tr></thead><tbody>' +
      A.rushers.map(function (r) {
        var ew = Math.min(100, r.explosive / maxExp * 100);
        return '<tr><td>' + esc(r.name) + '</td><td>' + r.carries + '</td><td>' + r.ypc.toFixed(1) + '</td>' +
          '<td class="' + (r.epa_per_rush >= 0 ? 'c-good' : 'c-bad') + '">' + sgn(r.epa_per_rush) + '</td>' +
          '<td>' + pct(r.success, 0) + '</td>' +
          '<td>' + pct(r.explosive, 0) + '<span class="pl-bar"><i style="width:' + ew.toFixed(0) + '%;background:' + col + '"></i></span></td></tr>';
      }).join('') +
      '</tbody></table></div>' +
      '<p class="footnote">*EPA per target is shrunk toward league average for low-target players. aDOT = average depth of target. Public data omits positions and coverage assignments.</p>';
  }

  /* ---------- Section 6: Methodology Colophon ---------- */
  function renderMethod() {
    var M = D.meta, B = M.backtest;
    var items = [
      ['The sign rule (how to read every edge)', 'Offense numbers are the EPA a unit creates: positive is good for the offense. Defense numbers are the EPA a defense allows: negative is good for the defense. Every edge number adds the two, so in a table reading “X offense vs Y defense,” positive favors the offense and negative favors the defense.'],
      ['What the matchup model does', 'Every ' + M.season + ' play has one offense and one defense. The model solves for each team’s pass and run rating on both sides so (offense + defense + home bump) explains play-by-play EPA. Yardage racked up against weak defenses gets less credit, and ridge regularization pulls thin samples toward average. Expected points = (offense + opposing defense) × attempts per game + ' + M.hfa + ' HFA points. The 80% range comes from refitting on ' + M.boot_draws + ' game-level bootstrap resamples.'],
      ['What the form model does', 'Uses each team’s recent exponentially weighted form across six unit stats (pass EPA, run EPA, and sack-or-hit rate on offense and defense; 6-game half-life) plus rest days. A ridge regression on home-minus-away differences predicts margin, trained on 2018–23 and tested on 2024–25.'],
      ['Backtest honesty & trust', B.n + ' out-of-sample test games: market MAE ' + B.mae_market + ' pts, form model ' + B.mae_form + ' pts, 70/30 market/form blend ' + B.mae_blend_70_30 + ' pts. When the form model disagreed with the line by 3+ points (' + B.gap3_n + ' games), its side beat the line ' + pct(B.gap3_hit) + ' of the time. Correlation with market is ' + B.corr_with_market + '. Neither model beat the betting line, and the 50/25/25 blend weights are unbacktested.'],
      ['Sample sizes & shrinkage', 'Pass zones are shrunk toward league average (k = ' + M.k_pass + ' attempts) and run lanes with k = ' + M.k_run + ' carries, so small samples look muted and are marked with diagonal hatching when n < 15. Quarterbacks are shrunk with k = ' + M.k_qb + ' dropbacks; QBs under 100 dropbacks are pulled toward replacement level (league average minus ' + M.qb_replacement_gap + ' EPA/dropback).'],
      ['Data scope & refresh', 'nflverse play-by-play, ' + M.season + ' regular season through Week ' + M.through_week + ', competitive plays only (5%–95% win probability). Designed runs exclude QB scrambles. Last refreshed ' + M.generated + '.']
    ];
    $('#method').innerHTML =
      '<div class="band-head"><div>' +
      '<div class="band-kicker">06 · COLOPHON &amp; CALIBRATION</div>' +
      '<h2 class="band-title">How To Read This</h2>' +
      '</div></div>' +
      '<div class="colophon-list">' +
      items.map(function (it, idx) {
        return '<details><summary><span class="colophon-num">0' + (idx + 1) + '</span><span>' + it[0] + '</span></summary><p>' + it[1] + '</p></details>';
      }).join('') +
      '</div>';
  }

  /* ---------- Wiring ---------- */
  function renderAll(flash) {
    renderResult(!!flash);
    renderRatings();
    renderPass();
    renderRun();
    renderProt();
    renderScheme();
    renderPlayers();
  }

  function onTeams(flash) {
    S.awayQB = '__rated__';
    S.homeQB = '__rated__';
    S.selPass = null;
    S.selRun = null;
    prefillFromSchedule();
    syncControls();
    renderAll(flash);
  }

  function init() {
    fillTeams();
    renderMethod();
    var h = (location.hash || '').replace('#', '').split('@');
    if (h.length === 2 && D.teams[h[0]] && D.teams[h[1]] && h[0] !== h[1]) {
      S.away = h[0];
      S.home = h[1];
    } else if (D.schedule.length) {
      S.away = D.schedule[0].away;
      S.home = D.schedule[0].home;
    }

    prefillFromSchedule();
    syncControls();
    $('#skel').hidden = true;
    $('#app').hidden = false;
    renderAll(false);

    $('#away').addEventListener('change', function (e) {
      if (e.target.value === S.home) S.home = S.away;
      S.away = e.target.value;
      onTeams(true);
    });
    $('#home').addEventListener('change', function (e) {
      if (e.target.value === S.away) S.away = S.home;
      S.home = e.target.value;
      onTeams(true);
    });
    $('#swap').addEventListener('click', function () {
      var t = S.away;
      S.away = S.home;
      S.home = t;
      onTeams(true);
    });
    $('#awayQB').addEventListener('change', function (e) {
      S.awayQB = e.target.value;
      renderResult(true);
      renderProt();
    });
    $('#homeQB').addEventListener('change', function (e) {
      S.homeQB = e.target.value;
      renderResult(true);
      renderProt();
    });
    $('#fav').addEventListener('change', function (e) {
      S.fav = e.target.value;
      renderResult(true);
    });
    $('#pts').addEventListener('input', function (e) {
      S.pts = e.target.value.replace(/[^0-9.]/g, '');
      if (S.pts !== '' && S.fav === 'none') {
        S.fav = 'home';
        $('#fav').value = 'home';
      }
      renderResult(true);
    });
    $('#clearLine').addEventListener('click', function () {
      S.fav = 'none';
      S.pts = '';
      $('#fav').value = 'none';
      $('#pts').value = '';
      renderResult(true);
    });
    $('#resetLine').addEventListener('click', function () {
      prefillFromSchedule();
      $('#fav').value = S.fav;
      $('#pts').value = S.pts;
      renderResult(true);
    });
    $('#ticker').addEventListener('click', function (e) {
      var b = e.target.closest('.tick-chip');
      if (!b) return;
      var p = b.getAttribute('data-g').split('@');
      S.away = p[0];
      S.home = p[1];
      onTeams(true);
    });
    $('#seg').addEventListener('click', function (e) {
      var b = e.target.closest('button');
      if (!b) return;
      S.view = b.getAttribute('data-v');
      S.selPass = null;
      S.selRun = null;
      syncControls();
      renderRatings();
      renderPass();
      renderRun();
      renderProt();
      renderPlayers();
    });
    document.addEventListener('click', function (e) {
      if (e.target && e.target.id === 'copyLink') {
        var btn = e.target;
        var url = location.href;
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(url).then(function () {
            btn.textContent = 'Copied';
            btn.classList.add('copied');
            setTimeout(function () { btn.textContent = 'Copy link'; btn.classList.remove('copied'); }, 1500);
          }).catch(function () {});
        }
      }
    });
    window.addEventListener('hashchange', function () {
      var h2 = (location.hash || '').replace('#', '').split('@');
      if (h2.length === 2 && D.teams[h2[0]] && D.teams[h2[1]] && h2[0] !== h2[1] && (h2[0] !== S.away || h2[1] !== S.home)) {
        S.away = h2[0];
        S.home = h2[1];
        onTeams(true);
      }
    });
  }

  fetch('/api/matchups')
    .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
    .then(function (j) { D = j; init(); })
    .catch(function (e) {
      $('#skel').hidden = true;
      var el = $('#err');
      el.hidden = false;
      el.textContent = 'Could not load matchup data (' + e.message + '). Try refreshing in a moment.';
    });
})();
