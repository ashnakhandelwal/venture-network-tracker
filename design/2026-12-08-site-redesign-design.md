# Site redesign: day paper, measured shine

Date: 2026-12-08. Status: approved by the user in conversation.

## Intent

The live site (docs/index.html, real data from docs/data.json) works, but the user has said three times the visuals are not good enough. They compared it to ValCtrl's work and wanted it "shinier", then rejected a full cinematic layer as "too much". They chose:

- **Look:** "Day paper" (white, ink rules, cobalt accent) as the default.
- **Craft:** ValCtrl's craft habits, not its brand.
- **Shine:** a measured amount, with three touches only.

## Goals

- Every one of the 12 views uses one consistent system, so the site reads as designed rather than assembled.
- Data stays first: tables, figures and charts are what people come for.
- One memorable signature: the real investor network, live, beside the headline.

## Non-goals and anti-goals

- No pipeline or data changes. data.json, the exporter and the sample fallback behave as today.
- No full-screen cinematic layer, giant condensed type, or effects that run without meaning. The user rejected these.
- No ValCtrl brand: no violet, no Schibsted Grotesk or Martian Mono, no knot or wordmark.
- No colour carrying meaning alone.

## Approaches considered

1. **Cinematic layer** (full-bleed glowing constellation, giant display type, LED board, waveform). Rejected by the user as too much.
2. **Plain day/night system.** Clean, but the user wanted more shine than this.
3. **Measured shine on the day/night system.** Chosen. The dashboard is the system below, plus the three touches.

## The design

### Themes

- **Day paper** is the default.
  - Page #f6f6f3, surfaces #fff, ink #121418.
  - Secondary inks #474c55 and #767c86.
  - Hairlines #e2e3e6, strong lines #b7bac1.
  - Accent cobalt #0038ff.
  - Positive #067a46, negative #c22a2a.
- **Night desk** is one toggle away (builder's call; the user may drop it).
  - Background #0b0d10, surfaces #11151a.
  - Accent amber #ffb020.
  - Positive #3ddc84, negative #ff6b6b.
- **Theme selection.** The first visit follows `prefers-color-scheme` only if the visitor has not chosen; otherwise Day. The choice is remembered in localStorage.

### Type

- Geist for everything people read, numbers included.
- Geist Mono only for machine strings: dates, times, IDs and the live timestamp.
- Display headline 36/40, weight 700, tracking -0.03em.
- Stat figures 28/32, weight 600.
- Section titles 18/24, weight 600.
- Kicker 13/20, weight 600.

### Craft rules (taken from ValCtrl's practice)

- Marker square (8px, accent) before every kicker.
- Section rule: a 24px ink stem, a 2px cut, then a hairline.
- 2px cuts between segments of split bars and at the ends of the tab indicator.
- Tables open with a 2px ink rule under the header row.
- Every change shows a triangle, a sign and a word (for example "▲ +$90.6B Up vs Oct").
- Status uses a shape plus a word.
- Hatch only for things that are not real or are withheld: held-back scores and sample data.
- Charts use one hairline readout written as text ("Latest · Nov 2026 · $91.8B in 6 rounds"). Without a pointer it shows the latest point.
- Flat everywhere except the three shine touches. Everything sits on a 4px grid.

### The three shine touches

1. **A live network card** beside the headline on the feed and network views.
   - Shows the 140 most-connected investors and the ties between them, computed in the page from data.json.
   - Slow drift and the top three labelled, with labels kept inside the card.
   - Day: ink squares. Night: soft glow with additive blending.
2. **One highlighted data point per chart** gets a soft gradient. In Night it also gets a soft glow.
3. **The live marker** blinks in steps.

All motion stops under `prefers-reduced-motion`.

### Scope

- All 12 views and the company and investor pages: feed, pulse, network, companies, investors, watchlist, pitch, compare, ask, research, pipeline and digest.
- The app bar.
- The command palette.

Live behaviour stays as it is:

- scores held back with the Gate 3 reason
- links to sources
- the sample fallback, labelled with hatch

### Left to the builder

- Exact spacing within the 4px grid.
- Mobile breakpoints. No page may scroll sideways at 375px.
- How each existing chart maps onto the readout pattern.
- Whether Night uses amber for both the accent and the highlighted bar.

## Verification

- Every view renders in both themes with no console errors and no NaN or undefined.
- No sideways scroll at 375px and 1280px.
- The dataviz palette validator passes for any categorical palette that changes.
- The live site serves the new design with data.json.
