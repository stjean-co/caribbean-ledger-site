# The Caribbean Ledger — Design System

**Status:** defined, not yet adopted. No page has been changed.

**Files**
- `assets/tokens.css` — every value, as CSS custom properties
- `assets/components.css` — buttons, cards, nav, article, type roles
- this document — the rules for using them

The project is plain CSS inside `app/index.html`, built by `build.py`.
There is no Tailwind and no CSS build step, so the system ships as two
stylesheets of custom properties and classes.

Everything here was extracted from the live code — the home page
template (`app/index.html`, lines 281–12983) is the reference, and the
other 16 templates were checked against it. Where the home page and a
section page disagree, **the home page wins**.

---

## 1. Colour

### Ink and paper

| Token | Value | Use |
|---|---|---|
| `--tcl-ink` | `#1b1a17` | All primary text. The brand black. |
| `--tcl-ink-2` | `#3d4a5c` | Deks, standfirsts, secondary text. |
| `--tcl-muted` | `#6B6250` | Bylines, captions, timestamps, nav at rest. |
| `--tcl-paper` | `#F9F4E8` | Page background. |
| `--tcl-panel` | `#F5EFD8` | Raised surfaces, utility bar, ad panels. |
| `--tcl-deep` | `#EDE5C5` | Nested or pressed surfaces, image placeholders. |
| `--tcl-feature` | `#F4E3D3` | **Big Read band only.** Nowhere else. |
| `--tcl-rule` | `#d8cfba` | Default 1px divider. |
| `--tcl-rule-strong` | `#c8bda2` | Emphasised divider. |

### Gold — three values, three jobs

Gold is the Ledger's accent and the easiest thing on the site to misuse.
It is **three separate tokens that are not interchangeable**, because the
brand gold does not have enough contrast to be read as text.

| Token | Value | On paper | Permitted use |
|---|---|---|---|
| `--tcl-gold` | `#B89849` | **2.51:1** | Non-text only: rules, borders, bullets, icons, the seal ring |
| `--tcl-gold-text` | `#81611F` | **5.22:1** | The only gold allowed for text on any paper tint |
| `--tcl-gold-fill` | `#D8BA72` | 1.71:1 | Fill only: the primary button. Never as text on paper. |

`#81611F` is new. The existing `--gold-deep` (`#8E6B22`) measures
**4.47:1**, which misses the 4.5:1 AA threshold by 0.03. `#81611F`
clears AA on paper (5.22), panel (4.97), deep (4.54) and the Big Read
band (4.58).

> **Known defect — gold currently resolves to black.**
> Across the 17 templates, `--gold` is defined **12 times as `#1b1a17`**
> (ink), 3 times as the real `#B89849`, and once as `#9a7418`. On the home
> page it is ink. So every rule that says `color: var(--gold)` — kickers,
> section tags, the seal ring, nav hover — is silently rendering black.
> The masthead seal's ring lettering is black-on-black and invisible.
> This is the single highest-value fix in the system and it is not yet
> applied.

### Navy

`--tcl-navy` `#0B2545`, `--tcl-navy-2` `#1F3A5F`, `--tcl-navy-deep` `#12203A`.
Institutional secondary: the circular seal, terminal and markets chrome,
house ad units. Not an editorial colour — never a headline or body colour.

### Data colours

`--tcl-up` `#1f6b45` and `--tcl-down` `#9c2b2b` on light surfaces;
`--tcl-up-bright` `#1F9D63` and `--tcl-down-bright` `#C0182B` on dark.
Numeric meaning only. Never for emphasis, status or category.

### Contrast, measured

| Pair | Ratio | AA normal |
|---|---|---|
| ink on paper | 15.86 | pass |
| navy on paper | 14.02 | pass |
| ink-2 on paper | 8.20 | pass |
| muted on paper | 5.49 | pass |
| gold-text on paper | 5.22 | pass |
| gold-deep `#8E6B22` on paper | 4.47 | **fail** |
| gold `#B89849` on paper | 2.51 | **fail** |
| gold-fill `#D8BA72` on paper | 1.71 | **fail** |
| ink on gold-fill (primary button) | 9.27 | pass |
| paper on ink (secondary button) | 15.86 | pass |

---

## 2. Typography

### Families — four, and only four

| Token | Family | Use |
|---|---|---|
| `--tcl-font-display` | Fraunces | Headlines, wordmark, pull quotes |
| `--tcl-font-body` | Source Serif 4 | Article text, deks, standfirsts |
| `--tcl-font-mono` | JetBrains Mono | Kickers, bylines, nav, buttons, data |
| `--tcl-font-ui` | Inter | Forms, dashboards, terminal chrome |

Georgia is a **fallback only**. It appears 551 times in `app/index.html`,
and in a handful of places it is the primary family — notably the article
page body (`p{font-family:Georgia,'Times New Roman',serif}`) and both
logo SVGs. Those are the fifth typeface and should be migrated.

### Scale — eleven steps

The home page currently uses **28 distinct font sizes**. These eleven
replace them.

| Token | Size | Family | Weight | Line height | Tracking | Role |
|---|---|---|---|---|---|---|
| `--tcl-size-wordmark` | 44px | Display | 900 | 1 | −0.035em | Masthead wordmark |
| `--tcl-size-display` | 40px | Display | 600 | 1.05 | −0.015em | Lead headline, article H1 |
| `--tcl-size-feature` | 30px | Display | 600 | 1.15 | 0 | Big Read |
| `--tcl-size-section` | 27px | Display | 700 | 1.15 | −0.025em | Section header |
| `--tcl-size-quote` | 24px | Display italic | 600 | 1.4 | 0 | Pull quote |
| `--tcl-size-h3` | 21px | Display | 700 | 1.15 | −0.02em | Article subhead |
| `--tcl-size-stand` | 19px | Body | 400 | 1.45 | 0 | Standfirst |
| `--tcl-size-body` | 17px | Body | 400 | 1.7 | 0 | Article text |
| `--tcl-size-body` | 17px | Display | 500 | 1.15 | 0 | Card headline |
| `--tcl-size-small` | 14px | Mono / UI | 500 | 1.45 | 0 | Secondary UI |
| `--tcl-size-meta` | 11px | Mono | 400 | 1.45 | 0.09em | Byline, caption, nav |
| `--tcl-size-kicker` | 10px | Mono | 700 | 1 | 0.2em | Eyebrow, section tag |

Weights: 400, 500, 600, 700, 900. **900 is reserved for the wordmark and
the seal.** Nothing else on the site is black weight.

### Length limits

House rules, already applied on the front page:

- Card headline: **3 lines maximum** (`.tcl-clamp-3`)
- Card dek: **2 lines maximum** (`.tcl-clamp-2`)
- Dek measure: **44 characters** (`max-width: 44ch`)
- Article measure: **760px**
- No byline on a card preview — bylines appear on the article only

---

## 3. Spacing — 4px base

A 4px base, not 8px. Only **20%** of the current spacing values are
multiples of 8, while 6px, 10px, 14px, 18px and 22px are all heavily
used. An 8px grid would mean re-spacing most of the site; a 4px grid
absorbs it.

| Token | Value | Typical use |
|---|---|---|
| `--tcl-space-1` | 2px | Hairline offsets |
| `--tcl-space-2` | 4px | Icon gaps |
| `--tcl-space-3` | 6px | Kicker to headline |
| `--tcl-space-4` | 8px | Tight stacks |
| `--tcl-space-5` | 12px | Headline to dek, button padding (y) |
| `--tcl-space-6` | 16px | Default element gap |
| `--tcl-space-7` | 20px | Button padding (x) |
| `--tcl-space-8` | 24px | Card padding, grid gap |
| `--tcl-space-9` | 32px | Between blocks |
| `--tcl-space-10` | 40px | Between sections |
| `--tcl-space-11` | 48px | Major section breaks |
| `--tcl-space-12` | 64px | Page top and tail |

The 48 loose values in use snap as: 7/9 → 8, 11/13 → 12, 14 → 16, 18 → 20,
22/26 → 24, 28/30 → 32, 34/36 → 32 or 40, 44/46 → 48.

---

## 4. Radius

26 distinct radii are in use. Six replace them.

| Token | Value | Use |
|---|---|---|
| `--tcl-radius-none` | 0 | **All editorial surfaces** — cards, covers, bands |
| `--tcl-radius-xs` | 2px | Subscribe button |
| `--tcl-radius-sm` | 4px | Buttons, tags, inputs |
| `--tcl-radius-md` | 8px | Panels, ad units |
| `--tcl-radius-lg` | 12px | Modals, drawers |
| `--tcl-radius-pill` | 999px | Chips |
| `--tcl-radius-full` | 50% | Seal, avatars |

The rule that matters: **editorial content is square-cornered.** Rounded
corners belong to interface chrome and advertising, not to journalism.

---

## 5. Elevation

131 distinct `box-shadow` values are in use. Four replace them.

| Token | Value |
|---|---|
| `--tcl-shadow-sm` | `0 1px 2px rgba(27,26,23,.05)` |
| `--tcl-shadow-md` | `0 1px 2px rgba(27,26,23,.05), 0 6px 18px rgba(27,26,23,.08)` |
| `--tcl-shadow-lg` | `0 2px 6px rgba(27,26,23,.08), 0 14px 32px rgba(27,26,23,.13)` |
| `--tcl-shadow-xl` | `0 10px 36px rgba(27,26,23,.28)` |

Editorial cards carry **no shadow**. Depth comes from rules and
whitespace. Shadows are for things that float: drawers, modals, chips,
ad panels.

---

## 6. Layout

| Token | Value |
|---|---|
| `--tcl-container` | 1240px |
| `--tcl-gutter` | 24px |
| `--tcl-measure` | 760px (article column) |
| `--tcl-rail` | 340px (right rail) |
| `--tcl-grid-gap` | 24px |

Home grid: `1fr 340px` with a 42px gap at full width, collapsing to one
column at 1000px.

### Breakpoints — four

`600px` · `760px` · `1000px` · `1240px`

The home page currently uses **27 distinct breakpoints** between 380px
and 1200px. Everything new uses these four.

### Sticky chrome

| Layer | z-index | Top |
|---|---|---|
| Markets ticker | 210 | 0 |
| Section nav | 205 | `var(--tickH, 44px)` |
| Masthead | 200 | `var(--tickH, 44px)` |

`--tickH` is measured at runtime by the ticker.

> Any ancestor of a sticky element must use `overflow-x: clip`, never
> `overflow-x: hidden`. `hidden` creates a scroll container and silently
> kills `position: sticky`. There are 27 sticky elements on the site.

---

## 7. Buttons

Three variants. `.cta` is currently defined **eight times** with
conflicting fonts, fills and radii (0, 4px, 7px, 9px and 999px; fills of
`#D8BA72`, `#fff`, `#d4af37` and transparent). These replace all of them.

| Variant | Fill | Text | Contrast | Use |
|---|---|---|---|---|
| `.tcl-btn-primary` | `--tcl-gold-fill` | ink | 9.27:1 | One per view. The main action. |
| `.tcl-btn-secondary` | ink | paper | 15.86:1 | Subscribe, Sign in |
| `.tcl-btn-ghost` | transparent + rule border | ink | 15.86:1 | Tertiary, and on bands or images |

Shared: JetBrains Mono, 11px, 700, `0.1em` tracking, uppercase, 4px
radius, `12px 20px` padding. Sizes `.tcl-btn-sm` and `.tcl-btn-lg`.

All three carry a visible `:focus-visible` ring in `--tcl-gold-text`.

---

## 8. Cards

```html
<article class="tcl-card">
  <div class="tcl-card-cover"><img src="…" alt="…"></div>
  <div class="tcl-card-body">
    <span class="tcl-kicker">Economy</span>
    <h3 class="tcl-headline-card tcl-clamp-3">…</h3>
    <p class="tcl-dek tcl-clamp-2">…</p>
  </div>
</article>
```

Rules:

- **Square corners, no shadow.** Editorial surfaces are flat.
- **One cover ratio sitewide: 16/9.** Every card cover, every lead.
- `min-width: 0` is mandatory — without it a card cannot shrink inside a
  grid and the page pans sideways on a phone.
- No byline on a card.
- Covers with type painted into the bitmap take `.tcl-cover-baked`, which
  letterboxes with `object-fit: contain` instead of cropping the words off.
  22 images on the site are baked this way.
- No text overlaid on a photograph except the credit plate, which is one
  line, top-left, over a 26% gradient scrim.

---

## 9. Navigation

- **Utility bar** — panel fill, mono 11px uppercase, muted.
- **Masthead** — wordmark left, seal, 3px ink rule to the right.
- **Section nav** — mono 12px uppercase, muted at rest; on hover and
  active, text goes `--tcl-gold-text` with a 2px `--tcl-gold` underline.
- **Drawer** — ink background, paper text, gold group labels, 330px wide.

The mobile menu should hold **around 15 links**. Nav labels are nouns,
never sentences.

---

## 10. Article layout

| Element | Spec |
|---|---|
| Column | 760px, centred |
| H1 | Fraunces 600, 40px, 1.12, −0.03em |
| Standfirst | Source Serif 4, 19px, 1.45, ink-2 |
| Byline | Mono 11px, `0.14em`, uppercase, muted, rules above and below |
| Body | Source Serif 4, 17px, **1.7** |
| Subhead | Fraunces 700, 21px, rule beneath |
| Pull quote | Fraunces italic 24px, 1.4, 3px gold left border |
| Caption | Source Serif 4 italic 11px, muted |

> **Change from current:** body text is set **left-aligned, not
> justified.** `.art p` is currently `text-align: justify` with no
> hyphenation, which opens rivers of whitespace at phone widths. The
> article body also currently specifies Georgia; it should be Source
> Serif 4.

---

## 11. What is inconsistent today

Measured across `app/index.html`:

| | Now | System |
|---|---|---|
| Font sizes | 28 | 11 |
| Border radii | 26 | 6 |
| Box shadows | 131 | 4 |
| Spacing values | 48 | 12 |
| Breakpoints | 27 | 4 |
| Hex colours | 311 | 20 tokens |
| `.cta` definitions | 8 | 3 |
| `--gold` definitions | 16, of which 12 are black | 3 |
| Type families | 5 (Georgia is de facto) | 4 |

---

## 12. Adoption order

Nothing here is wired up yet. When you want it applied, this is the
sequence that keeps the site shippable at every step:

1. **Link the two stylesheets** into the shared `<head>` injection, before
   the existing page styles so current rules still win. Nothing changes
   visually. Low risk.
2. **Fix `--gold`.** Point the 12 ink definitions at `#B89849` and add
   `--gold-text: #81611F`. This is the one change with immediate visible
   effect — kickers, section tags, nav hover and the seal ring all come
   back. Needs a visual pass across the 17 templates.
3. **Unify the buttons.** Replace the 8 `.cta` definitions with the three
   variants.
4. **Unify the cards**, including the single 16/9 cover ratio.
5. **Migrate Georgia** — the article body and the two logo SVGs — to
   Source Serif 4 and outlined Fraunces.
6. **Collapse the breakpoints** from 27 to 4. Largest job, do it last.

Steps 2 and 5 change what people see. Steps 1, 3 and 4 are mostly
mechanical.
