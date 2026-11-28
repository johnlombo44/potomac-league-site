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
    var tabs = document.querySelectorAll('.tab[data-season]');
    var season2026 = null;
    var initial = new URLSearchParams(location.search).get('season') === '2027' ? '2027' : '2026';

    function scoreRow(g, tag) {
      var hw = g.homeScore > g.awayScore;
      var side = function (name, sc, win) { return '<span class="side' + (win ? ' win' : '') + '"><img src="' + logo(name) + '" alt=""><span class="n">' + esc(name) + '</span><span class="sc">' + sc + '</span></span>'; };
      return '<div class="score-row">' + side(g.away, g.awayScore, !hw) + '<span class="at">at</span>' + side(g.home, g.homeScore, hw) + (tag ? '<span class="tag">' + tag + '</span>' : '') + '</div>';
    }

    function show(season) {
      tabs.forEach(function (t) { t.setAttribute('aria-selected', t.dataset.season === season ? 'true' : 'false'); });
      var url = new URL(location.href); url.searchParams.set('season', season); history.replaceState(null, '', url);
      var is26 = season === '2026';
      document.getElementById('season-empty').hidden = is26;
      document.getElementById('playoffs-block').hidden = !is26;
      var rows = '';
      if (is26 && season2026) {
        var s = season2026.standings, top = s[0];
        s.forEach(function (r) {
          var gb = ((top.w - r.w) + (r.l - top.l)) / 2;
          var diffCls = r.diff > 0 ? 'pos' : r.diff < 0 ? 'neg' : '';
          rows += '<tr><th scope="row" class="team"><span><span class="seed">' + r.seed + '</span><img src="' + logo(r.team) + '" alt="">' + esc(r.team) + '</span></th><td>' + r.w + '</td><td>' + r.l + '</td><td>' + r.pct + '</td><td>' + (gb === 0 ? '–' : gb) + '</td><td>' + r.rf + '</td><td>' + r.ra + '</td><td class="' + diffCls + '">' + (r.diff > 0 ? '+' : '') + r.diff + '</td></tr>';
        });
        document.getElementById('stand-note').textContent = 'Final · updated July 26, 2026';
        document.getElementById('stand-foot').textContent = season2026.note;
        document.getElementById('playoffs').innerHTML = season2026.playoffs.map(function (g) {
          return scoreRow(g, g.round === 'Championship' ? 'Final' : g.round === 'Semifinal' ? 'Semi' : 'Rd 1');
        }).join('');
        var res = season2026.results.map(function (r, i) { return [r, i]; }).sort(function (a, b) { return a[0].date < b[0].date ? 1 : a[0].date > b[0].date ? -1 : b[1] - a[1]; });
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
        document.getElementById('results-note').textContent = '2026 regular season · ' + season2026.results.length + ' games · newest first';
      } else {
        TEAMS.forEach(function (t) {
          rows += '<tr><th scope="row" class="team"><span><span class="seed">–</span><img src="' + logo(t) + '" alt="">' + esc(t) + '</span></th><td>0</td><td>0</td><td>.000</td><td>–</td><td>0</td><td>0</td><td>0</td></tr>';
        });
        document.getElementById('stand-note').textContent = 'Season starts June 5, 2027';
        document.getElementById('stand-foot').textContent = '';
        document.getElementById('results').innerHTML = '';
        document.getElementById('results-note').textContent = 'Final scores will appear here, newest first.';
      }
      standEl.innerHTML = rows;
    }

    tabs.forEach(function (t) { t.addEventListener('click', function () { show(t.dataset.season); }); });
    getJSON('/assets/data/season-2026.json').then(function (d) { season2026 = d; show(initial); }).catch(function () { show('2027'); });
  }
})();
