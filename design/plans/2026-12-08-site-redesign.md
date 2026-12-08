# Site redesign (day paper, measured shine) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Restyle the live tracker site to the approved "day paper, measured shine" design: one consistent system across all views, Day by default with a Night toggle, ValCtrl-style craft, and three touches of shine.

**Architecture:**
- The site stays one file, `docs/index.html`: CSS tokens in `:root`, views in the `V` object, charts drawn by `fig(id, draw)`.
- New code is added as named helpers next to the existing ones.
- A self-test script, `docs/selftest.js`, loads only with `?selftest` in the URL. It walks every view in both themes and reports failures to `window.__selftest`, so every task has a runnable check without a test framework.

**Tech Stack:** HTML, CSS (`light-dark()`, container queries), vanilla JS, canvas 2D. Fonts: Geist and Geist Mono (Google Fonts). Local server: `python3 -m http.server 8765 -d docs` (the `site` entry in `.claude/launch.json`).

**Spec:** `design/2026-12-08-site-redesign-design.md`

## Global Constraints

- Day is the default theme.
  - Page `#f6f6f3`, surfaces `#ffffff`, ink `#121418`.
  - Secondary inks `#474c55` and `#767c86`.
  - Hairline `#e2e3e6`, strong line `#b7bac1`.
  - Accent `#0038ff`.
  - Positive `#067a46`, negative `#c22a2a`.
- Night uses:
  - Background `#0b0d10`, surfaces `#11151a`.
  - Accent `#ffb020`.
  - Positive `#3ddc84`, negative `#ff6b6b`.
- Theme choice:
  - Stored in `localStorage['vnt-theme']` as `"day"` or `"night"`.
  - With nothing stored, follow `prefers-color-scheme`.
  - If that is unavailable, use Day.
- Geist for everything people read, numbers included, with tabular figures in columns. Geist Mono only for dates, times, IDs and the live timestamp.
- Type sizes:
  - Display headline 36/40, weight 700, tracking -0.03em.
  - Stat figures 28/32, weight 600.
  - Section titles 18/24, weight 600.
  - Kicker 13/20, weight 600.
- Craft rules:
  - An 8px accent marker square before every kicker.
  - Section rule: a 24px ink stem, a 2px cut, then a hairline.
  - 2px cuts between split-bar segments.
  - A 2px ink rule under table headers.
- Every change shows a triangle, a sign and a word. Colour never carries meaning alone.
- Hatch only for held-back scores and sample data.
- Flat everywhere except the three shine touches. Use a 4px grid.
- No ValCtrl brand anywhere: no violet, no Schibsted Grotesk or Martian Mono, no knot or wordmark.
- All motion stops under `prefers-reduced-motion: reduce`.
- No page scrolls sideways at 375px or 1280px.
- Data behaviour is unchanged: `data.json` loading, the sample fallback, held-back scores and source links.

## Review Focus

1. **Sample fallback** (no `data.json`, e.g. opened from disk): every view still renders, and the stamp, eyebrow and research box still say SAMPLE with hatch. Test in Task 1 (`selftest` runs with `?nodata`).
2. **Blocked or garbage stored theme** (`localStorage` throws, or holds `"purple"`): the page falls back to the system or Day and does not crash. Test in Task 2.
3. **Long names at 375px** (e.g. "Ontario Power Generation Pension Plan" in a table, in the network card and in the palette): no sideways scroll, labels clipped or truncated inside their box. Test in Task 7 (overflow check at 375px).
4. **Reduced motion:** the network card draws one frame and stops, and the live marker does not blink. Test in Task 6.
5. **Undisclosed amounts and quiet weeks** (amount `-0`, zero rounds this week): figures read "undisclosed" or "$0", never NaN or undefined, and the readout still says "Latest". Covered by the selftest NaN scan in Task 1, run in Task 7.

---

### Task 1: Self-test harness

**Files:**
- Create: `docs/selftest.js`
- Modify: `docs/index.html` (load the script after `render()` when `location.search` contains `selftest`; skip `fetch('data.json')` when it contains `nodata`)

**Interfaces:**
- Produces: `window.__selftest`, a Promise resolving to `{pass: boolean, failures: string[], checked: number}`.
- Produces: `window.__checks`, an array that later tasks push named checks into. Each check is `{name: string, run: (ctx) => true | string}`. `ctx` is `{view: string, theme: 'day'|'night'}`; returning a string means failure.

- [ ] **Step 1: Write `docs/selftest.js` with the walker and three built-in checks**
  - For each theme in `['day','night']`, set `document.documentElement.dataset.theme`.
  - For each hash in the 12 views plus the first `#company-…` and `#investor-…` links found on `#companies` and `#investors`: set the hash, wait 400ms (1500ms for `network`), then run every check.
  - Built-in checks:
    - `no-errors`: no `error` events since load.
    - `no-nan`: `#app` innerText has no `NaN`, `undefined` or `Infinity` outside the word "Infinity Ventures" or a company named "Infinity".
    - `no-sideways-scroll`: `document.scrollingElement.scrollWidth <= innerWidth + 1`.
  - Resolve with all failures as `"<check> @ <view>/<theme>: <message>"`.
  - Also `console.table` the result.

- [ ] **Step 2: Run it and check that it currently passes or fails meaningfully**
  - Start the `site` preview. Open `http://localhost:8765/?selftest#feed` and evaluate `await window.__selftest`.
  - Expected: `{pass: true}`, or failures that name real current problems. Record any in the commit message.
  - Then open `?selftest&nodata#feed`. Expected: SAMPLE mode, and the same three checks pass.

- [ ] **Step 3: Commit**

```bash
git add docs/selftest.js docs/index.html
git commit -m "Add in-page self-test for every view and theme"
```

### Task 2: Theme tokens and the Day/Night toggle

**Files:**
- Modify: `docs/index.html` (`:root` tokens at lines 17-26, `.top` bar markup at line 198, boot script)
- Modify: `docs/selftest.js` (add checks)

**Interfaces:**
- Consumes: `window.__checks` (Task 1).
- Produces: `setTheme(t: 'day'|'night', persist?: boolean): void` in the page script. It sets `documentElement.dataset.theme`, writes `localStorage['vnt-theme']` when `persist`, and calls `render()`.
- Produces: `#themeBtn`, a button in `.top` showing "Night" in Day and "Day" in Night, with `aria-pressed`.
- `:root[data-theme=day]` maps to `color-scheme: light` and `[data-theme=night]` to `color-scheme: dark`. The existing `light-dark()` tokens keep working.

- [ ] **Step 1: Add the failing checks**

```js
__checks.push({name:'day-tokens',run:({theme})=>theme!=='day'||getComputedStyle(document.body).backgroundColor==='rgb(246, 246, 243)'||'day page bg'});
__checks.push({name:'night-accent',run:({theme})=>theme!=='night'||getComputedStyle(document.documentElement).getPropertyValue('--acc').trim().toLowerCase()==='#ffb020'||'night accent'});
__checks.push({name:'theme-toggle',run:()=>!!document.getElementById('themeBtn')||'no toggle'});
```

- [ ] **Step 2: Run `?selftest`. Expected: FAIL on all three.**

- [ ] **Step 3: Implement the tokens, `setTheme` and `#themeBtn`**
  - Token mapping:
    - `--bg` = page.
    - `--sunk` = page, Day `#f6f6f3`, Night `#0b0d10`.
    - `--raise` = surface, Day `#ffffff`, Night `#11151a`.
    - `--ink`, `--ink2`, `--ink3`, `--line` and `--line2` take the Global Constraints values.
    - `--acc`: Day `#0038ff`, Night `#ffb020`.
    - `--onacc`: Night `#0b0d10`.
    - `--accs` (selection tint): Day `#ebefff`, Night `#2a2110`.
    - `--pos` and `--neg` take the Global Constraints values.
  - Keep `--c1`…`--c8` as they are. Re-run the palette validator only if a value changes.
  - Boot, before the first render: read `localStorage['vnt-theme']` inside `try`. Accept only `day` or `night`. Otherwise use `matchMedia('(prefers-color-scheme: dark)').matches ? 'night' : 'day'`.

- [ ] **Step 4: Add the edge-case check and run.** Set `localStorage['vnt-theme']='purple'`, reload `?selftest`. Expected: PASS, with `dataset.theme` set to `day` or `night`.

- [ ] **Step 5: Commit** with message `Day paper and Night desk tokens, theme toggle`.

### Task 3: Type rules (sans figures, mono only for machine strings)

**Files:**
- Modify: `docs/index.html` (CSS rule `.m,.n,td.n,.fig text,code` at line 36; date and time renderers)
- Modify: `docs/selftest.js`

**Interfaces:**
- Produces: CSS class `.t` for machine strings (Geist Mono, tabular). `.m` and `.n` become Geist with `font-variant-numeric: tabular-nums`.
- Produces: `fmtDay` call sites inside tables, the eyebrow timestamp, the tape date and chart axis dates wear `.t`.

- [ ] **Step 1: Add the failing checks**
  - `figures-sans`: every `.figs b` has a computed `font-family` that starts with `Geist` and does not contain `Mono`.
  - `dates-mono`: every element whose own text matches `/^(\d{4}-\d{2}-\d{2}|[A-Z][a-z]{2} \d{1,2}, \d{4})$/` has `Mono` in its computed `font-family`.

- [ ] **Step 2: Run `?selftest`. Expected: FAIL on `figures-sans`.**

- [ ] **Step 3: Implement.**
  - Split the shared rule into the two classes above.
  - Add `.t` at every date, time and ID render site. Find them with `grep -n "fmtDay(\|ago(" docs/index.html`.
  - Set the display headline (`.hd h1`), stat figures (`.figs b`), section titles (`.card>.ch h2`) and kicker sizes to the Global Constraints values.

- [ ] **Step 4: Run `?selftest`. Expected: PASS.**

- [ ] **Step 5: Commit** with message `Figures in Geist, mono only for dates and IDs`.

### Task 4: Craft components (kicker, section rule, cuts, deltas, live marker)

**Files:**
- Modify: `docs/index.html` (`.eyebrow` CSS at line 153 and its renderer in `render()`; `figs`, `dlt` and `.split` helpers; the live label)
- Modify: `docs/selftest.js`

**Interfaces:**
- Produces: `kicker(text: string): string` returns `<p class="kick">text</p>`. The CSS draws the 8px accent square with `::before`.
- Produces: `rule(): string` returns `<div class="rule"><i></i><s></s></div>`. The stem is 24×4px ink, then a 2px gap, then a 1px `--line` hairline.
- Changed: `dlt(a, b, lab)` returns `[text, dir]`, where `text` is `'▲ +12% Up vs last week'` or `'▼ −8% Down vs last week'`. Use the U+2212 minus sign, and always include the word.
- Changed: `.split` uses a 2px gap between segments, and `.live` has an 8px square marker with `animation: blink 1.2s steps(1) infinite`, disabled under reduced motion.

- [ ] **Step 1: Add the failing checks**
  - `kicker-marker`: `#app .kick` exists and its `::before` is 8px wide with `background-color` equal to `--acc`.
  - `delta-words`: every `.figs .d` text matches `/^[▲▼] [+−].* (Up|Down) /`.
  - `split-cuts`: every `.split` has computed `gap` `2px`.

- [ ] **Step 2: Run. Expected: FAIL.**

- [ ] **Step 3: Implement.**
  - Replace the eyebrow's `border-top` with `rule()` followed by `kicker()`. The kicker carries `NN / Group · label`, and the live or sample state sits at the right with the `.live` marker.
  - In SAMPLE mode the marker is a hatch square and the word is "Sample data".
  - Restyle the command palette and the app bar on the same system: square corners, an ink rule under the palette's input, the selected row in `--accs` with an accent marker square, and group labels as kickers.

- [ ] **Step 4: Run. Expected: PASS in both themes, and also under `?nodata`.**

- [ ] **Step 5: Commit** with message `Kicker markers, section rule, cuts, worded deltas, live marker`.

### Task 5: Chart readout and highlighted point

**Files:**
- Modify: `docs/index.html` (draw functions for `fWeek`, `cHist`, `qChart`; CSS for `.hl`)
- Modify: `docs/selftest.js`

**Interfaces:**
- Produces: `readout(el: Element, text: string, latest: boolean): void`. It writes into an absolutely positioned `.readout` span at the chart's top-left. When `latest`, the text is prefixed `Latest · `.
- Produces: CSS class `.hl` for the one highlighted mark per chart.
  - Day: fill `linear-gradient(180deg,#3d6bff,var(--acc))`, done in SVG as a `<linearGradient id="hlg">`.
  - Night: the same gradient from `#ffd27a` to `--acc`, plus `filter: drop-shadow(0 0 8px rgb(255 176 32 / .35))`, removed under reduced motion.

- [ ] **Step 1: Add the failing checks**
  - `readout-latest`: on `feed`, `#fWeek .readout` text starts with `Latest · `. On `company-*`, `#cHist .readout` exists.
  - `one-highlight`: each of `#fWeek`, `#cHist` and `#qChart` contains exactly one `.hl`.

- [ ] **Step 2: Run. Expected: FAIL.**

- [ ] **Step 3: Implement.**
  - The hover crosshair keeps its behaviour and updates the readout text without the `Latest` prefix. On pointer leave, the readout returns to the latest point.
  - In each chart, mark the latest period with `.hl`. Remove the old per-chart accent fills so only one mark is highlighted.

- [ ] **Step 4: Run. Expected: PASS.**

- [ ] **Step 5: Commit** with message `Hairline readout and one highlighted point per chart`.

### Task 6: Live network card (feed and network views)

**Files:**
- Modify: `docs/index.html` (new `netCard` helper; `V.feed.html` and `V.network.html` headers; `after()` hooks)
- Modify: `docs/selftest.js`

**Interfaces:**
- Consumes: `rounds` and `FI` (existing model), and the `G.edges` weights.
- Produces: `netCard(id: string): string`, which returns `<div class="netcard" id="${id}"><canvas aria-label="Co-investment network"></canvas><span class="small">N most-connected investors · M shared rounds</span></div>`.
- Produces: `startNetCard(id: string): () => void`, called from `after()`. It returns a stop function, and `render()` calls every stop function before drawing a new view.
- Produces: `window.__netcard`, shaped `{frames: number, labels: string[]}`, for tests.
- Behaviour:
  - Top 140 investors by summed tie weight. Run the force layout once, up front (260 iterations).
  - Drift ±2px with `sin` and `cos`. Label the top 3, with each label clamped to `[4, W-w-4]` and collision-avoiding.
  - Day: ink squares and hairline edges. Night: additive blending and a radial glow.
  - Under reduced motion, draw one frame and stop.
- Layout: `.hd` becomes a 2-column grid at 900px and wider (headline left, card right, min-height 220px). It stacks below that.

- [ ] **Step 1: Add the failing checks**
  - `netcard-present`: on `feed` and `network`, `.netcard canvas` exists and `__netcard.labels.length === 3`.
  - `netcard-reduced`: with `matchMedia('(prefers-reduced-motion: reduce)').matches`, `__netcard.frames === 1` after 500ms. This is skipped when not reduced. Run it once with the browser's reduced-motion emulation.

- [ ] **Step 2: Run. Expected: FAIL.**

- [ ] **Step 3: Implement as specified in Interfaces.**

- [ ] **Step 4: Run in both themes, then under reduced motion. Expected: PASS. Screenshot the feed at 1280×800 in both themes and check the labels sit inside the card.**

- [ ] **Step 5: Commit** with message `Live network card on feed and network views`.

### Task 7: Full sweep, publish, verify live

**Files:**
- Modify: `docs/index.html` (fixes the sweep finds)
- Modify: `README.md` (design notes paragraph: day paper, measured shine)

- [ ] **Step 1: Run `?selftest` at 1280×800 and 375×812 in both themes, and again with `?nodata`. Expected: `{pass: true}` all four times.**

- [ ] **Step 2: Screenshot each of the 12 views at 1280 in Day. Check by eye for label collisions, clipped text and misaligned rules. Fix what you find and re-run Step 1.**

- [ ] **Step 3: Commit and push to `main`** (commit email `307036739+ashnakhandelwal@users.noreply.github.com`).

```bash
git add docs/index.html docs/selftest.js README.md
git commit -m "Site redesign: day paper with measured shine"
git push
```

- [ ] **Step 4: Verify live.**
  - About 60 seconds after the push, open `https://ashnakhandelwal.github.io/venture-network-tracker/?selftest#feed`.
  - Expected: Day theme, live data (stamp says LIVE), and `await __selftest` gives `{pass: true}`.
