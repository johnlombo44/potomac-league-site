/* Potomac League — site scripts (no dependencies) */
(function () {
  'use strict';

  // ---- Mobile menu ----
  var toggle = document.querySelector('.menu-toggle');
  var nav = document.getElementById('main-nav');
  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    });
  }

  // ---- Dialogs ----
  document.querySelectorAll('[data-open-dialog]').forEach(function (btn) {
    var dlg = document.getElementById(btn.getAttribute('data-open-dialog'));
    if (!dlg || typeof dlg.showModal !== 'function') return;
    btn.addEventListener('click', function () { dlg.showModal(); });
    dlg.querySelectorAll('[data-close-dialog]').forEach(function (c) { c.addEventListener('click', function () { dlg.close(); btn.focus(); }); });
    dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });
  });

  // ---- Footer year ----
  document.querySelectorAll('[data-year]').forEach(function (el) {
    el.textContent = String(Math.max(2027, new Date().getFullYear()));
  });

  // ---- Helpers ----
  var LOGOS = {};
  function slug(name) { return name.toLowerCase().replace(/[^a-z0-9]+/g, '-'); }
  function logo(name) { return LOGOS[name] || '/assets/img/teams/' + slug(name) + '.png'; }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]; }); }

  var DAYS3 = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
  var MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  function parseDate(iso) { var p = iso.split('-').map(Number); return new Date(p[0], p[1] - 1, p[2]); }
  function getJSON(url) { return fetch(url, { cache: 'no-cache' }).then(function (r) { if (!r.ok) throw new Error(url); return r.json(); }); }

  // ---- Countdown ----
  var cd = document.querySelector('[data-countdown]');
  if (cd) {
    var target = new Date(cd.getAttribute('data-countdown')).getTime();
    var cells = {};
    cd.querySelectorAll('[data-u]').forEach(function (el) { cells[el.getAttribute('data-u')] = el; });
    var pad = function (n) { return String(n).padStart(2, '0'); };
    var tick = function () {
      var ms = Math.max(0, target - Date.now());
      var d = Math.floor(ms / 864e5); ms -= d * 864e5;
      var h = Math.floor(ms / 36e5); ms -= h * 36e5;
      var m = Math.floor(ms / 6e4); ms -= m * 6e4;
      cells.d.textContent = d; cells.h.textContent = pad(h); cells.m.textContent = pad(m); cells.s.textContent = pad(Math.floor(ms / 1e3));
    };
    tick(); setInterval(tick, 1000);
  }

  // ---- Schedule page ----
  var schedEl = document.getElementById('schedule');
  if (schedEl) {
    Promise.all([getJSON('/assets/data/teams.json'), getJSON('/assets/data/schedule-2027.json')]).then(function (res) {
      var teams = res[0], games = res[1].games;
      teams.forEach(function (t) { LOGOS[t.name] = t.logo; });
      var filterEl = document.getElementById('team-filter');
      var summary = document.getElementById('schedule-summary');
      var params = new URLSearchParams(location.search);
      var current = params.get('team');
      if (current && !teams.some(function (t) { return t.slug === current; })) current = null;

      function pill(label, value, img) {
        var b = document.createElement('button');
        b.type = 'button'; b.className = 'pill'; b.dataset.team = value || '';
        b.innerHTML = (img ? '<img src="' + img + '" alt="">' : '') + esc(label);
        b.addEventListener('click', function () { current = value; render(); });
        filterEl.appendChild(b);
      }
      pill('All teams', null);
      teams.forEach(function (t) { pill(t.name, t.slug, t.logo); });

      function render() {
        filterEl.querySelectorAll('.pill').forEach(function (b) { b.setAttribute('aria-pressed', (b.dataset.team || null) === current ? 'true' : 'false'); });
        var url = new URL(location.href);
        if (current) url.searchParams.set('team', current); else url.searchParams.delete('team');
        history.replaceState(null, '', url);
        var teamName = current ? teams.filter(function (t) { return t.slug === current; })[0].name : null;
        var list = games.filter(function (g) { return !teamName || g.away === teamName || g.home === teamName; });
        summary.textContent = teamName ? teamName + ': ' + list.length + ' games' : 'All ' + list.length + ' games, by date. Times are Eastern.';
        var html = '', day = null;
        list.forEach(function (g) {
          if (g.date !== day) {
            if (day) html += '</div></div>';
            day = g.date;
            var dt = parseDate(g.date);
            html += '<div class="day"><div class="day-date"><div class="eyebrow red">' + esc(g.week === 'Opening' ? 'Opening Weekend' : g.week) + '</div><div class="d">' + DAYS3[dt.getDay()] + ', ' + MONTHS[dt.getMonth()] + ' ' + dt.getDate() + '</div></div><div class="day-games">';
          }
          var cls = function (n) { return n === teamName ? ' mine' : ''; };
          html += '<div class="game"><div class="time">' + esc(g.time) + '</div><div class="matchup">' +
            '<span class="tm' + cls(g.away) + '"><img src="' + logo(g.away) + '" alt="">' + esc(g.away) + '</span><span class="at">at</span>' +
            '<span class="tm' + cls(g.home) + '"><img src="' + logo(g.home) + '" alt="">' + esc(g.home) + '</span></div>' +
            '<div class="meta">Game ' + g.game + ' · ' + esc(g.field) + '</div></div>';
        });
        if (day) html += '</div></div>';
        schedEl.innerHTML = html;
      }
      render();
    }).catch(function () {
      document.getElementById('schedule-summary').textContent = 'Sorry, the schedule could not be loaded. Please refresh the page.';
    });
  }

  // ---- Scores & standings page ----
  var standEl = document.getElementById('standings');
  if (standEl) {
    var TEAMS = ['Brewers', 'Bunt Cakes', 'Chili Dogs', 'Gators', 'Hot Wings', 'Rough Riders', 'Sliders', 'Yard Dogs'];
    var SEASONS = ['2027', '2026', '2025', '2024', '2023'];
    var MONTHS_LONG = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
    var tabs = document.querySelectorAll('.tab[data-season]');
    var cache = {};
    var q = new URLSearchParams(location.search).get('season');
    var initial = SEASONS.indexOf(q) >= 0 ? q : '2026';

    function mark(name) {
      if (TEAMS.indexOf(name) >= 0) return '<img src="' + logo(name) + '" alt="">';
      var ini = name.split(' ').map(function (w) { return w[0]; }).join('').slice(0, 2).toUpperCase();
      return '<span class="nologo" aria-hidden="true">' + esc(ini) + '</span>';
    }
    function scoreRow(g, tag) {
      var hw = g.homeScore > g.awayScore;
      var side = function (name, sc, win) { return '<span class="side' + (win ? ' win' : '') + '">' + mark(name) + '<span class="n">' + esc(name) + '</span><span class="sc">' + sc + '</span></span>'; };
      return '<div class="score-row">' + side(g.away, g.awayScore, !hw) + '<span class="at">at</span>' + side(g.home, g.homeScore, hw) + (tag ? '<span class="tag">' + tag + '</span>' : '') + '</div>';
    }
    function longDate(iso) { var d = parseDate(iso); return MONTHS_LONG[d.getMonth()] + ' ' + d.getDate() + ', ' + d.getFullYear(); }

    function render(season, data) {
      var rows = '';
      document.getElementById('season-empty').hidden = !!data;
      document.getElementById('playoffs-block').hidden = !(data && data.playoffs && data.playoffs.length);
      var statsBtn = document.getElementById('season-stats');
      if (data) {
        var s = data.standings, top = s[0];
        s.forEach(function (r) {
          var gb = ((top.w - r.w) + (r.l - top.l)) / 2;
          var diffCls = r.diff > 0 ? 'pos' : r.diff < 0 ? 'neg' : '';
          rows += '<tr><th scope="row" class="team"><span><span class="seed">' + r.seed + '</span>' + mark(r.team) + esc(r.team) + '</span></th><td>' + r.w + '</td><td>' + r.l + '</td><td>' + (r.t || 0) + '</td><td>' + r.pct + '</td><td>' + (gb === 0 ? '–' : gb) + '</td><td>' + r.rf + '</td><td>' + r.ra + '</td><td class="' + diffCls + '">' + (r.diff > 0 ? '+' : '') + r.diff + '</td></tr>';
        });
        document.getElementById('stand-note').textContent = 'Final · updated ' + longDate(data.updated);
        document.getElementById('stand-foot').textContent = data.note || '';
        var champ = (data.playoffs || []).filter(function (g) { return g.round === 'Championship'; })[0];
        document.getElementById('playoffs-title').textContent = season + ' Playoffs';
        if (champ) {
          var hw = champ.homeScore > champ.awayScore;
          var W = hw ? champ.home : champ.away, L = hw ? champ.away : champ.home;
          var ws = hw ? champ.homeScore : champ.awayScore, ls = hw ? champ.awayScore : champ.homeScore;
          var badge = TEAMS.indexOf(W) >= 0 ? '<img src="' + logo(W) + '" alt="' + esc(W) + ' logo">' : '';
          document.getElementById('champ-banner').innerHTML = '<span class="badge">' + badge + '</span><div><div class="eyebrow">Champions · ' + longDate(champ.date) + '</div><div class="display">' + esc(W) + ' ' + ws + ', ' + esc(L) + ' ' + ls + '</div></div>';
        }
        document.getElementById('playoffs').innerHTML = (data.playoffs || []).map(function (g) {
          return scoreRow(g, g.round === 'Championship' ? 'Final' : g.round === 'Semifinal' ? 'Semi' : 'Rd 1');
        }).join('');
        if (data.results && data.results.length) {
          var res = data.results.map(function (r, i) { return [r, i]; }).sort(function (a, b) { return a[0].date < b[0].date ? 1 : a[0].date > b[0].date ? -1 : b[1] - a[1]; });
          var html = '', day = null;
          res.forEach(function (x) {
            var g = x[0];
            if (g.date !== day) {
              if (day) html += '</div></div>';
              day = g.date; var dt = parseDate(g.date);
              html += '<div><div class="eyebrow red" style="margin-bottom:6px">' + DAYS3[dt.getDay()] + ', ' + MONTHS[dt.getMonth()] + ' ' + dt.getDate() + '</div><div class="box">';
            }
            html += scoreRow(g, '');
          });
          if (day) html += '</div></div>';
          document.getElementById('results').innerHTML = html;
          document.getElementById('results-note').textContent = season + ' regular season · ' + data.results.length + ' games · newest first';
        } else {
          document.getElementById('results').innerHTML = '';
          document.getElementById('results-note').textContent = 'Game-by-game results for ' + season + ' aren’t on the site yet. Final standings and playoff results are shown here.';
        }
        if (data.stats) { statsBtn.href = data.stats; statsBtn.textContent = season + ' player stats & league leaders'; statsBtn.hidden = false; } else { statsBtn.hidden = true; }
      } else {
        TEAMS.forEach(function (t) {
          rows += '<tr><th scope="row" class="team"><span><span class="seed">–</span>' + mark(t) + esc(t) + '</span></th><td>0</td><td>0</td><td>0</td><td>.000</td><td>–</td><td>0</td><td>0</td><td>0</td></tr>';
        });
        document.getElementById('stand-note').textContent = 'Season starts June 5, 2027';
        document.getElementById('stand-foot').textContent = '';
        document.getElementById('results').innerHTML = '';
        document.getElementById('results-note').textContent = 'Final scores will appear here, newest first.';
        statsBtn.hidden = true;
      }
      standEl.innerHTML = rows;
    }

    function show(season) {
      tabs.forEach(function (t) { t.setAttribute('aria-selected', t.dataset.season === season ? 'true' : 'false'); });
      var url = new URL(location.href); url.searchParams.set('season', season); history.replaceState(null, '', url);
      if (season === '2027') { render(season, null); return; }
      if (cache[season]) { render(season, cache[season]); return; }
      getJSON('/assets/data/season-' + season + '.json').then(function (d) { cache[season] = d; render(season, d); }).catch(function () { render(season, null); });
    }

    tabs.forEach(function (t) { t.addEventListener('click', function () { show(t.dataset.season); }); });
    show(initial);
  }

  // ---- Photo gallery lightbox ----
  var lb = document.getElementById('lightbox');
  if (lb) {
    var items = Array.prototype.slice.call(document.querySelectorAll('.pg-item'));
    var idx = 0, img = document.getElementById('lb-img'), cap = document.getElementById('lb-cap');
    function openAt(i) { idx = (i + items.length) % items.length; var it = items[idx]; img.src = it.dataset.full; img.alt = it.dataset.caption; cap.textContent = it.dataset.caption; if (!lb.open) lb.showModal(); }
    items.forEach(function (it, i) { it.addEventListener('click', function () { openAt(i); }); });
    lb.querySelector('.lb-prev').addEventListener('click', function () { openAt(idx - 1); });
    lb.querySelector('.lb-next').addEventListener('click', function () { openAt(idx + 1); });
    lb.querySelector('.lb-close').addEventListener('click', function () { lb.close(); });
    lb.addEventListener('click', function (e) { if (e.target === lb) lb.close(); });
    document.addEventListener('keydown', function (e) { if (!lb.open) return; if (e.key === 'ArrowLeft') openAt(idx - 1); if (e.key === 'ArrowRight') openAt(idx + 1); });
  }
})();
