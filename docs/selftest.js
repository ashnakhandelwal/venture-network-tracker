// In-page self-test. Loaded only when the URL contains ?selftest.
// Walks every view in both themes and runs the checks in window.__checks.
// Result: window.__selftest (Promise) and <pre id="selftest-out"> for headless runs.
(() => {
  const errors = [];
  addEventListener('error', (e) => errors.push(String(e.message || e)));
  addEventListener('unhandledrejection', (e) => errors.push('rejection: ' + String(e.reason)));
  const checks = (window.__checks = window.__checks || []);
  let DATA = null; if (!/[?&]nodata/.test(location.search)) fetch('data.json', { cache: 'no-cache' }).then((r) => r.json()).then((d) => (DATA = d)).catch(() => {});
  const TODAY_T = () => (/[?&]today=(\d{4}-\d{2}-\d{2})/.exec(location.search) || [])[1] || (DATA && DATA.as_of);
  const addDays = (d, n) => { const t = new Date(d + 'T00:00:00Z'); t.setUTCDate(t.getUTCDate() + n); return t.toISOString().slice(0, 10); };
  const views = ['feed', 'pulse', 'network', 'companies', 'investors', 'watchlist', 'pitch', 'compare', 'ask', 'research', 'pipeline'];
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const app = () => document.getElementById('app');
  const BAD = /\b(NaN|undefined)\b|[$+\-−]Infinity|Infinity\s?[%xBMK]/; // a company may be named Infinity

  checks.push({ name: 'no-errors', run: () => !errors.length || errors.splice(0).join(' | ') });
  checks.push({
    name: 'no-nan',
    run: () => {
      const m = app().innerText.match(BAD);
      return !m || 'found "' + m[0] + '" near: ' + app().innerText.slice(Math.max(0, m.index - 40), m.index + 20).replace(/\s+/g, ' ');
    },
  });
  checks.push({
    name: 'no-sideways-scroll',
    run: () => {
      const se = document.scrollingElement;
      if (se.scrollWidth <= innerWidth + 1) return true;
      const wide = [...document.querySelectorAll('#app *')].find((el) => el.getBoundingClientRect().right > innerWidth + 1);
      return 'page ' + se.scrollWidth + 'px > ' + innerWidth + 'px' + (wide ? ' (e.g. ' + wide.tagName.toLowerCase() + '.' + wide.className + ')' : '');
    },
  });

  // Resolve a CSS colour token to rgb() through a probe element (light-dark() values do not resolve via getPropertyValue).
  let probe; const tok = (name) => { if (!probe) { probe = document.createElement('i'); probe.hidden = true; document.body.append(probe); } probe.style.color = `var(${name})`; return getComputedStyle(probe).color; };
  checks.push({ name: 'day-tokens', run: ({ theme }) => theme !== 'day' || (getComputedStyle(document.body).backgroundColor === 'rgb(246, 246, 243)' && tok('--acc') === 'rgb(0, 56, 255)') || 'day page ' + getComputedStyle(document.body).backgroundColor + ' acc ' + tok('--acc') });
  checks.push({ name: 'night-tokens', run: ({ theme }) => theme !== 'night' || (getComputedStyle(document.body).backgroundColor === 'rgb(11, 13, 16)' && tok('--acc') === 'rgb(255, 176, 32)') || 'night page ' + getComputedStyle(document.body).backgroundColor + ' acc ' + tok('--acc') });
  checks.push({ name: 'theme-toggle', run: ({ theme }) => { const b = document.getElementById('themeBtn'); const want = 'Switch to ' + (theme === 'night' ? 'day' : 'night') + ' theme'; return (!!b && !b.hasAttribute('aria-pressed') && b.getAttribute('aria-label') === want) || 'toggle label "' + (b && b.getAttribute('aria-label')) + '" pressed=' + (b && b.getAttribute('aria-pressed')); } });
  checks.push({ name: 'theme-attr', run: ({ theme }) => document.documentElement.dataset.theme === theme || 'data-theme=' + document.documentElement.dataset.theme });

  const DATE = /^([A-Z][a-z]{2} \d{1,2}, \d{4}|\d{4}-\d{2}-\d{2})$/;
  const ownText = (el) => [...el.childNodes].filter((n) => n.nodeType === 3).map((n) => n.textContent).join('').trim();
  checks.push({ name: 'figures-sans', run: () => { const b = [...app().querySelectorAll('.figs b')].find((x) => { const f = getComputedStyle(x).fontFamily; return !/^"?Geist/.test(f) || /Mono/.test(f); }); return !b || 'figure "' + b.textContent + '" in ' + getComputedStyle(b).fontFamily; } });
  checks.push({ name: 'dates-mono', run: () => { const el = [...app().querySelectorAll('*')].find((x) => DATE.test(ownText(x)) && !/Mono/.test(getComputedStyle(x).fontFamily)); return !el || 'date "' + ownText(el) + '" in ' + el.tagName.toLowerCase() + '.' + el.className + ' is not mono'; } });

  checks.push({ name: 'kicker-marker', run: () => { const k = app().querySelector('.kick'); if (!k) return 'no .kick'; const b = getComputedStyle(k, '::before'); return (b.width === '8px' && b.backgroundColor === tok('--ink')) || 'marker ' + b.width + ' ' + b.backgroundColor; } });
  checks.push({ name: 'section-rule', run: () => { const r = app().querySelector('.eyebrow .rule'); if (!r) return 'no .rule in eyebrow'; const st = r.querySelector('i'); return (st && getComputedStyle(st).width === '24px' && getComputedStyle(r).columnGap === '2px') || 'rule stem/cut wrong'; } });
  checks.push({ name: 'delta-words', run: () => { const bad = [...app().querySelectorAll('.figs .d, .up, .dn')].map((e) => e.textContent.trim()).find((t) => t && !/^([▲▼] [+−]\S+ (Up|Down)\b|■ 0% Flat\b)/.test(t)); return bad === undefined || 'delta "' + bad + '"'; } });
  checks.push({ name: 'split-cuts', run: () => { const s = [...app().querySelectorAll('.split')].find((x) => getComputedStyle(x).columnGap !== '2px'); return !s || 'split gap ' + getComputedStyle(s).columnGap; } });
  checks.push({ name: 'live-marker', run: () => { const i = app().querySelector('.eyebrow .live i, .eyebrow .sample i'); if (!i) return 'no live/sample marker'; const cs = getComputedStyle(i); const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches; return (cs.width === '8px' && (reduced ? cs.animationName === 'none' : (cs.animationName === 'blink' || !!i.closest('.sample')))) || 'marker ' + cs.width + ' anim ' + cs.animationName; } });

  const CH = { feed: ['fWeek'], pulse: ['qChart'] };
  checks.push({ name: 'readout-latest', run: ({ view }) => { const ids = (CH[view] || []).concat(view.startsWith('company-') ? ['cHist'] : []); for (const id of ids) { const el = document.getElementById(id); if (!el) return 'no #' + id; const r = el.previousElementSibling; if (!r || !r.classList.contains('readout') || !r.textContent.startsWith('Latest · ')) return '#' + id + ' readout missing or not "Latest · …"'; } return true; } });
  checks.push({ name: 'one-highlight', run: ({ view }) => { const ids = (CH[view] || []).concat(view.startsWith('company-') ? ['cHist'] : []); for (const id of ids) { const n = document.querySelectorAll('#' + id + ' .hl').length; if (n !== 1) return '#' + id + ' has ' + n + ' .hl'; } return true; } });

  checks.push({ name: 'netcard', run: ({ view }) => { if (view !== 'feed') return true; const c = app().querySelector('.netcard canvas'); if (!c) return 'no .netcard canvas'; const n = window.__netcard; if (!n || n.labels.length !== 3) return 'labels ' + (n && n.labels.length); if (matchMedia('(prefers-reduced-motion: reduce)').matches && n.frames !== 1) return 'reduced motion drew ' + n.frames + ' frames'; const r = c.getBoundingClientRect(); return (r.width > 120 && r.height >= 200) || 'canvas ' + r.width + 'x' + r.height; } });

  const lum = (c) => { const v = c.match(/[\d.]+/g).slice(0, 3).map((x) => { x = x / 255; return x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; }); return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
  const contrast = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };
  checks.push({ name: 'tape-contrast', run: () => { const a = document.querySelector('.tape a'); if (!a) return true; const r = contrast(getComputedStyle(a).color, getComputedStyle(document.querySelector('.tape')).backgroundColor); return r >= 4.5 || 'tape text ' + r.toFixed(2) + ':1'; } });
  checks.push({ name: 'flat-neutral', run: () => { const e = [...app().querySelectorAll('.up, .dn')].find((x) => /■ 0/.test(x.textContent)); return !e || '"' + e.textContent.trim() + '" coloured ' + e.className; } });
  checks.push({ name: 'empty-only-when-empty', run: ({ view }) => { if (view !== 'feed') return true; const fe = document.getElementById('fe'), rows = document.querySelectorAll('#fb tr').length; return (fe.hidden === rows > 0) || 'empty message hidden=' + fe.hidden + ' with ' + rows + ' rows'; } });

  // Score display (live data only): scores as %, Experimental label, side panel, explainer, fixes.
  const LIVE = () => document.documentElement.dataset.mode === 'live';
  checks.push({ name: 'score-cells', run: ({ view }) => { if (!LIVE() || !['feed', 'companies'].includes(view)) return true; const cells = [...app().querySelectorAll('td[data-l^="Score"]')]; if (cells.some((td) => td.dataset.l !== 'Score (experimental)')) return 'phone label does not say experimental'; if (!cells.length) return 'no score cells'; const bad = cells.find((td) => /held back/.test(td.textContent) || !(td.querySelector('.sc') || /not scored|earlier round/.test(td.textContent))); return !bad || 'score cell "' + bad.textContent.trim() + '"'; } });
  checks.push({ name: 'experimental-tag', run: ({ view }) => { if (!LIVE() || !['feed', 'companies'].includes(view)) return true; return !!app().querySelector('thead .tag.exp') || 'no Experimental tag in the table head'; } });
  checks.push({ name: 'side-panel', run: ({ view }) => { if (!LIVE() || !['feed', 'companies'].includes(view)) return true; const tr = app().querySelector('tbody tr[data-cs]'); if (!tr) return 'rows have no data-cs'; tr.querySelector('td:nth-child(3)').click(); const d = document.getElementById('cpanel'); const ok = d && d.open && d.querySelectorAll('.fbar').length === 5 && /Covered by \d+ source/.test(d.textContent) && !!d.querySelector('.sc'); const msg = ok || 'panel open=' + (d && d.open) + ' bars=' + (d && d.querySelectorAll('.fbar').length); if (d && d.open) d.close(); return msg; } });
  checks.push({ name: 'how-score', run: ({ view }) => { if (!LIVE() || !['feed', 'companies'].includes(view)) return true; const h = app().querySelector('#how'); if (!h) return 'no #how section'; const t = h.textContent; return (h.querySelectorAll('li').length === 5 && /6 in 10/.test(t) && /buzz/i.test(t) && /12.18 months/.test(t)) || 'explainer incomplete'; } });
  checks.push({ name: 'headline-lead', run: ({ view }) => { if (!LIVE() || view !== 'feed') return true; const t = app().querySelector('h1').textContent; return /\bled\b.+’s|No new rounds|was the largest/.test(t) || 'headline "' + t + '"'; } });
  checks.push({ name: 'mega-toggle', run: ({ view }) => { if (view !== 'feed') return true; const b = document.getElementById('megaBtn'); if (!b) return 'no mega-rounds toggle'; const before = b.getAttribute('aria-pressed'); b.click(); const after = document.getElementById('megaBtn').getAttribute('aria-pressed'); document.getElementById('megaBtn').click(); return (before !== after) || 'toggle did not change state'; } });
  checks.push({ name: 'tooltips', run: ({ view }) => { if (view !== 'feed') return true; const more = [...app().querySelectorAll('#fb .more')]; if (more.some((m) => !m.title)) return '+N without a tooltip'; return !!app().querySelector('.figs abbr[title]') || 'first-time pairings has no tooltip'; } });

  // Network map spark: new ties in accent with a legend; recent raisers ringed; still under reduced motion.
  checks.push({ name: 'net-spark', run: ({ view }) => { if (view !== 'network') return true; const svg = document.querySelector('#net svg'); const fresh = svg.querySelectorAll('path.fresh').length, ring = svg.querySelectorAll('rect.spark').length; const quiet = /[?&]today=/.test(location.search); if (quiet ? (fresh || ring) : (!fresh || !ring)) return 'fresh ties ' + fresh + ', this-week rings ' + ring + (quiet ? ' in a quiet week' : ''); if (!/round this week/.test(document.getElementById('nLeg').parentNode.textContent)) return 'no legend for new ties'; const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches; const anim = document.getAnimations().filter((a) => a.effect && a.effect.target && a.effect.target.closest && a.effect.target.closest('#net')).length; return (!reduce || anim === 0) || anim + ' animations under reduced motion'; } });

  // Quick wins: blue means "this week" only, table and source tidy-up, rounded chrome, logos, this-week strip.
  const NOW_OK = '.now,.hl,.fresh,.spark,.readout,.wk,#net path.fresh,.figs b.now,.live';
  checks.push({ name: 'blue-means-now', run: () => { const acc = tok('--acc'); const props = ['color', 'backgroundColor', 'fill', 'stroke', 'borderTopColor', 'borderLeftColor']; for (const el of document.querySelectorAll('#app *, .side *, header *, aside *')) { if (el.closest(NOW_OK)) continue; if (!el.getClientRects().length) continue; const cs = getComputedStyle(el); for (const p of props) { if (cs[p] !== acc) continue; if (p.startsWith('border') && parseFloat(cs[p === 'borderTopColor' ? 'borderTopWidth' : 'borderLeftWidth']) === 0) continue; if ((p === 'fill' || p === 'stroke') && !(el instanceof SVGElement)) continue; if (p === 'color' && !el.textContent.trim()) continue; return 'accent ' + p + ' on <' + el.tagName.toLowerCase() + (el.className && el.className.baseVal === undefined ? ' class="' + el.className + '"' : '') + '> "' + (el.textContent || '').trim().slice(0, 30) + '"'; } } return true; } });
  checks.push({ name: 'sector-not-blue', run: () => { const acc = tok('--acc'); for (let i = 1; i <= 8; i++) if (tok('--c' + i) === acc) return '--c' + i + ' equals the accent'; return true; } });
  checks.push({ name: 'no-cohesion-col', run: ({ view }) => view !== 'feed' || ![...app().querySelectorAll('thead th')].some((th) => /Cohesion/.test(th.textContent)) || 'feed table still has Cohesion' });
  checks.push({ name: 'source-chips', run: ({ view }) => { if (view !== 'feed') return true; const cells = [...app().querySelectorAll('#fb td[data-l="Sources"]')]; const bad = cells.find((td) => { const c = td.querySelectorAll('.src'); return !c.length || [...c].some((x) => !/^[A-Z.]{2,4}$/.test(x.textContent.trim()) || !x.title); }); return !bad || 'source cell without labelled chips: "' + bad.textContent.trim() + '"'; } });
  checks.push({ name: 'no-stale-text', run: () => { const t = document.body.innerText; if (/four sources/i.test(t) && /[?&]nodata/.test(location.search) === false) return 'says "four sources"'; if (/\b(alleywatch|techeu)\b/.test(t)) return 'raw source key shown'; return true; } });
  checks.push({ name: 'rounded-chrome', run: ({ view }) => { const card = app().querySelector('.card'), btn = document.getElementById('themeBtn'), mk = app().querySelector('.mk'); const r = (el) => el ? parseFloat(getComputedStyle(el).borderTopLeftRadius) : NaN; if (card && !(r(card) >= 4 && r(card) <= 6)) return 'card radius ' + r(card); if (!(r(btn) >= 4 && r(btn) <= 6)) return 'button radius ' + r(btn); if (mk && r(mk) !== 0) return 'sector marker radius ' + r(mk); return true; } });
  checks.push({ name: 'logos', run: ({ view }) => { if (view !== 'feed') return true; for (const tr of app().querySelectorAll('#fb tr[data-cs]')) { const lg = tr.querySelector('.logo'); if (!lg) return 'row without a logo tile'; const img = lg.querySelector('img'), web = tr.dataset.web; if (web) { if (!img || img.getAttribute('src') !== 'https://' + web + '/favicon.ico') return 'website row without its favicon'; } else if (img) return 'favicon on a row with no website'; if (!/^[A-Z0-9]$/.test(lg.dataset.l || '')) return 'logo tile has no letter'; } return true; } });
  checks.push({ name: 'week-cards', run: ({ view }) => { if (view !== 'feed') return true; const wk = app().querySelector('.wk'); const quiet = /[?&]today=/.test(location.search); if (quiet) return !wk || 'this-week strip shown in a quiet week'; if (!wk) return 'no this-week strip'; const n = wk.querySelectorAll('.rc').length; if (n < 1 || n > 4) return n + ' cards'; return [...wk.querySelectorAll('.rc')].every((c) => c.querySelector('.logo') && /\$/.test(c.textContent)) || 'card missing logo or amount'; } });

  checks.push({ name: 'no-digest', run: () => !document.querySelector('a[href="#digest"]') || 'weekly digest still linked' });

  // Review fixes: link previews, debt out of the chart and the score, small-base deltas, footer.
  checks.push({ name: 'link-preview', run: () => { const og = document.querySelector('meta[property="og:description"]'), d = document.querySelector('meta[name="description"]'), t = document.querySelector('meta[property="og:title"]'); if (!og || !d || !t) return 'missing description / og tags'; const bad = [...document.querySelectorAll('meta')].find((m) => /fictional|sample data/i.test(m.content || '')); return !bad || 'meta still says: ' + bad.content.slice(0, 60); } });
  checks.push({ name: 'stamp-hidden-live', run: () => { if (!DATA) return true; const st = document.getElementById('stamp'); return !st || st.hidden || !st.getClientRects().length || 'SAMPLE box visible on live data'; } });
  checks.push({ name: 'chart-no-debt', run: ({ view }) => { if (view !== 'feed' || !DATA) return true; const ro = document.querySelector('#fWeek') && document.querySelector('#fWeek').parentNode.querySelector('.readout'); if (!ro) return 'no chart readout'; const m = /in (\d+) rounds?/.exec(ro.textContent); if (!m) return 'readout "' + ro.textContent + '"'; const mon = TODAY_T().slice(0, 7); const want = DATA.rounds.filter((r) => r.date.slice(0, 7) === mon && r.date <= TODAY_T() && r.stage !== 'Debt').length; return +m[1] === want || 'chart says ' + m[1] + ' rounds this month, data has ' + want + ' equity rounds'; } });
  checks.push({ name: 'debt-unscored', run: ({ view }) => { if (view !== 'feed' || !DATA) return true; for (const tr of app().querySelectorAll('#fb tr')) { const st = tr.querySelector('td[data-l="Stage"]'); if (st && st.textContent.trim() === 'Debt' && tr.querySelector('td[data-l^="Score"] .sc')) return 'a debt round shows a score'; } return true; } });
  checks.push({ name: 'small-base-delta', run: ({ view }) => { if (view !== 'feed' || !DATA) return true; const t = TODAY_T(); const prev = DATA.rounds.filter((r) => r.date > addDays(t, -15) && r.date <= addDays(t, -8) && r.stage !== 'Debt').length; const deltas = [...app().querySelectorAll('.figs > div')].slice(0, 2).filter((x) => x.querySelector('i.d')).length; return prev >= 5 || deltas === 0 || 'week-over-week change shown on a base of ' + prev + ' rounds'; } });
  checks.push({ name: 'footer-no-cohesion', run: ({ view }) => view !== 'feed' || !/Cohesion:/.test(app().textContent) || 'feed footer still explains Cohesion' });
  checks.push({ name: 'backtest-copy', run: () => { const h = app().querySelector('#how'); if (!h || !DATA) return true; const bt = (DATA.gates.score_model || {}).backtest || {}; if (!bt.ok) return true; const t = h.textContent; if (!t.includes((+bt.auc).toFixed(2)) || !t.includes((+bt.auc_baseline).toFixed(2))) return 'explainer AUCs do not match score_model.backtest'; if (bt.auc < 0.5 && !/below a coin flip/i.test(t)) return 'should say below a coin flip'; if (bt.auc >= 0.5 && /below a coin flip/i.test(t)) return 'says below a coin flip at AUC ' + bt.auc; if (bt.brier != null) { if (!t.includes((+bt.brier).toFixed(2))) return 'Brier score missing'; if (bt.auc > bt.auc_baseline && bt.brier > bt.brier_baseline && !/percentages aren.t yet as accurate/.test(t)) return 'missing the ranks-better-but-percentages line'; } const old = (DATA.gates.score || {}).auc; if (old != null && old.toFixed(2) !== (+bt.auc).toFixed(2) && t.includes(old.toFixed(2))) return 'shows the old gates.score backtest'; return true; } });

  const go = async (hash, ms) => {
    if (location.hash === hash) dispatchEvent(new HashChangeEvent('hashchange'));
    else location.hash = hash;
    await wait(ms);
  };

  window.__selftest = (async () => {
    await wait(800);
    const failures = [];
    let checked = 0;
    for (const theme of ['day', 'night']) {
      if (window.setTheme) window.setTheme(theme, false);
      else document.documentElement.dataset.theme = theme;
      const hashes = views.map((v) => '#' + v);
      for (const extra of ['companies', 'investors']) {
        await go('#' + extra, 300);
        const a = app().querySelector(`a[href^="#${extra === 'companies' ? 'company' : 'investor'}-"]`);
        if (a) hashes.push(a.getAttribute('href'));
        else failures.push(`no-detail-link @ ${extra}/${theme}`);
      }
      for (const h of hashes) {
        await go(h, h === '#network' ? 1500 : 400);
        const view = h.slice(1);
        for (const c of checks) {
          checked++;
          let r;
          try { r = c.run({ view, theme }); } catch (e) { r = 'threw ' + e.message; }
          if (r !== true) failures.push(`${c.name} @ ${view}/${theme}: ${r}`);
        }
      }
    }
    await go('#network', 1500);
    const pb = document.getElementById('nPlay');
    if (pb) { pb.click(); await wait(500); window.setTheme ? window.setTheme(document.documentElement.dataset.theme, false) : 0; await wait(300); const v0 = document.getElementById('nAs').value; await wait(800); const v1 = document.getElementById('nAs').value; if (v0 !== v1) failures.push('play-timer @ network: slider still moving after re-render (' + v0 + ' -> ' + v1 + ')'); }
    const res = { pass: failures.length === 0, failures, checked };
    console.table(failures.length ? failures : [{ pass: true, checked }]);
    const pre = document.createElement('pre');
    pre.id = 'selftest-out';
    pre.hidden = true;
    pre.textContent = (res.pass ? 'PASS' : 'FAIL') + ' checked=' + checked + '\n' + failures.join('\n');
    document.body.append(pre);
    return res;
  })();
})();
