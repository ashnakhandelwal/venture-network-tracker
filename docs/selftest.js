// In-page self-test. Loaded only when the URL contains ?selftest.
// Walks every view in both themes and runs the checks in window.__checks.
// Result: window.__selftest (Promise) and <pre id="selftest-out"> for headless runs.
(() => {
  const errors = [];
  addEventListener('error', (e) => errors.push(String(e.message || e)));
  addEventListener('unhandledrejection', (e) => errors.push('rejection: ' + String(e.reason)));
  const checks = (window.__checks = window.__checks || []);
  const views = ['feed', 'pulse', 'network', 'companies', 'investors', 'watchlist', 'pitch', 'compare', 'ask', 'research', 'pipeline', 'digest'];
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
