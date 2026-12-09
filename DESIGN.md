---
name: Obsidian Reserve
colors:
  surface: '#121318'
  surface-dim: '#121318'
  surface-bright: '#38393f'
  surface-container-lowest: '#0d0e13'
  surface-container-low: '#1a1b21'
  surface-container: '#1e1f25'
  surface-container-high: '#292a2f'
  surface-container-highest: '#34343a'
  on-surface: '#e3e1e9'
  on-surface-variant: '#d0c5b1'
  inverse-surface: '#e3e1e9'
  inverse-on-surface: '#2f3036'
  outline: '#99907d'
  outline-variant: '#4d4636'
  surface-tint: '#e7c35a'
  primary: '#ffde82'
  on-primary: '#3d2f00'
  primary-container: '#e5c158'
  on-primary-container: '#644f00'
  inverse-primary: '#745b00'
  secondary: '#c0c1ff'
  on-secondary: '#1000a9'
  secondary-container: '#3131c0'
  on-secondary-container: '#b0b2ff'
  tertiary: '#6cf9bb'
  on-tertiary: '#003824'
  tertiary-container: '#4bdca1'
  on-tertiary-container: '#005d3f'
  error: '#ffb4ab'
  on-error: '#690005'
  error-container: '#93000a'
  on-error-container: '#ffdad6'
  primary-fixed: '#ffe08b'
  primary-fixed-dim: '#e7c35a'
  on-primary-fixed: '#241a00'
  on-primary-fixed-variant: '#584400'
  secondary-fixed: '#e1e0ff'
  secondary-fixed-dim: '#c0c1ff'
  on-secondary-fixed: '#07006c'
  on-secondary-fixed-variant: '#2f2ebe'
  tertiary-fixed: '#6ffbbe'
  tertiary-fixed-dim: '#4edea3'
  on-tertiary-fixed: '#002113'
  on-tertiary-fixed-variant: '#005236'
  background: '#121318'
  on-background: '#e3e1e9'
  surface-variant: '#34343a'
typography:
  display-hero:
    fontFamily: Plus Jakarta Sans
    fontSize: 48px
    fontWeight: '600'
    lineHeight: 56px
    letterSpacing: -0.025em
  headline-lg:
    fontFamily: Plus Jakarta Sans
    fontSize: 32px
    fontWeight: '600'
    lineHeight: 40px
    letterSpacing: -0.02em
  headline-md:
    fontFamily: Plus Jakarta Sans
    fontSize: 24px
    fontWeight: '500'
    lineHeight: 32px
    letterSpacing: -0.015em
  headline-sm:
    fontFamily: Plus Jakarta Sans
    fontSize: 20px
    fontWeight: '500'
    lineHeight: 28px
    letterSpacing: -0.01em
  metric-xl:
    fontFamily: Plus Jakarta Sans
    fontSize: 36px
    fontWeight: '600'
    lineHeight: 44px
    letterSpacing: -0.03em
  metric-lg:
    fontFamily: Plus Jakarta Sans
    fontSize: 28px
    fontWeight: '600'
    lineHeight: 34px
    letterSpacing: -0.02em
  body-lg:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '400'
    lineHeight: 26px
    letterSpacing: -0.005em
  body-md:
    fontFamily: Inter
    fontSize: 14px
    fontWeight: '400'
    lineHeight: 22px
    letterSpacing: '0'
  body-sm:
    fontFamily: Inter
    fontSize: 13px
    fontWeight: '400'
    lineHeight: 20px
    letterSpacing: '0'
  label-lg:
    fontFamily: Inter
    fontSize: 13px
    fontWeight: '500'
    lineHeight: 18px
    letterSpacing: 0.02em
  label-md:
    fontFamily: Inter
    fontSize: 11px
    fontWeight: '600'
    lineHeight: 16px
    letterSpacing: 0.05em
  label-mono:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: '500'
    lineHeight: 16px
    letterSpacing: 0.08em
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  gutter: 1.5rem
  margin: 2.5rem
  space-xs: 0.25rem
  space-sm: 0.5rem
  space-md: 1rem
  space-lg: 1.5rem
  space-xl: 2.5rem
---

## Brand & Style

This design system embodies the calculated precision, absolute discretion, and timeless prestige of elite Swiss private banking engineered for high-net-worth portfolio intelligence. The aesthetic merges ultra-minimalist spatial discipline with subtle dark-mode luxury, prioritizing instant legibility and cognitive calm over decorative excess.

### Visual Aesthetic & Philosophy
- **Modern Luxury Minimalism:** Ample negative space, unyielding alignment, razor-sharp optical weights, and deliberate micro-interactions that communicate reliability, security, and permanence.
- **Precision Data Hierarchy:** Visual noise is stripped away to frame capital allocations, yield metrics, and structural liquidity with uncompromised clarity. Data density is achieved through typographic discipline rather than crowded borders.
- **Understated Opulence:** High-contrast crisp typography over deep, layered obsidian planes, accented by restrained touches of champagne gold and electric indigo for authoritative focal points.

## Colors

The palette is engineered for prolonged viewing sessions in analytical desktop environments, employing deep matte fields to reduce ocular fatigue while maintaining vivid contrast ratios exceeding WCAG AAA standards for numerical data.

### Foundation & Surfaces
- **Base Canvas:** Deep Obsidian Matte (`#090A0F`) anchors the entire viewport with zero light bounce.
- **Card & Panel Layer:** Elevated Charcoal Glass (`#12141D`), providing atmospheric separation above the canvas.
- **Structural Outlines:** Metallic Slate Border (`#222634`), a crisp 1px boundary preventing bleed between adjacent analytical modules.
- **Hover/Interactive Surface:** Deepened Indigo Charcoal (`#1A1D2B`).

### Accent Architecture
- **Primary Brand Accent (Champagne Gold - `#E5C158`):** Reserved for elite tier indicators, primary CTA actions, yield totals, and high-level portfolio milestones.
- **Secondary Interactive Accent (Electric Indigo - `#6366F1`):** Directs analytical focus, active chart scrubber nodes, tab indicators, and system interactions.

### Semantic Performance Indicators
- **Positive Yield / Safe:** Soft Emerald Mint (`#10B981`)
- **Risk / Outflow / Critical Alert:** Warm Coral (`#F43F5E`)
- **Moderate / Neutral Yield:** Amber Gold (`#F59E0B`)

### Typography Colors
- **Data & Metric Primary:** Crisp Diamond White (`#F8FAFC`)
- **Labels, Metadata, & Captions:** Muted Metallic Silver (`#94A3B8`)
- **Tertiary & Inactive Context:** Deep Silver Sand (`#475569`)

## Typography

Typography functions as the primary visual architecture within this design system. Plus Jakarta Sans lends a contemporary, sculptural elegance to portfolio headers and high-impact balance totals, while Inter provides systematic neutrality and optimal tabular figure alignment across complex balance sheets.

### Tabular Numbers & Financial Figures
All monetary figures, percentage deltas, timestamp strings, and ledger data must activate tabular numerals (`font-feature-settings: 'tnum' on, 'zero' on, 'cv01' on`) to ensure absolute vertical alignment down analytical balance matrices.

### Hierarchical Restraint
- Uppercase styling is reserved strictly for `label-md` and `label-mono` classifications (e.g., asset classes, currency codes, and status tags) paired with positive tracking (`0.05em` to `0.08em`).
- Body text remains grounded in neutral tones (`#94A3B8`), creating deliberate optical depth between contextual framing and the high-contrast data numbers (`#F8FAFC`).

## Layout & Spacing

The system is constructed upon an unbending desktop 12-column analytical grid tuned for 1440px+ institutional displays, scalable to multi-monitor operations down to focused workstation views.

### Desktop Layout Rules
- **Structural Grid:** 12-column grid structure utilizing `gutter` (1.5rem / 24px) spacing and a fixed minimum `margin` (2.5rem / 40px) at desktop canvases.
- **Docked Telemetry Sidebar:** Fixed 280px left rail housing navigation, custodial selector, and instantaneous security health indicators.
- **Main Canvas:** Dynamic fluid distribution accommodating modular grid cards spanning 3, 4, 6, 8, or 12 columns.
- **Vertical Rhythm:** Analytical blocks inside modules observe an 8px grid cadence (`space-sm` = 8px, `space-md` = 16px, `space-lg` = 24px). Internal card padding strictly enforces `space-lg` (24px) to preserve breathing room around dense financial datasets.

## Elevation & Depth

Visual hierarchy operates via tonal stratification and optical glass layering rather than artificial, fuzzy drop shadows. The design system rejects muddy illumination in favor of crisp architectural layering.

### Depth Architecture
1. **Base Plane (Z-0):** Matte Obsidian (`#090A0F`), non-reflective, absorbs periphery distraction.
2. **Surface Tier 1 (Z-1 - Main Modules & Cards):** Elevated Charcoal Glass (`#12141D`) at 90% opacity combined with a `backdrop-filter: blur(20px)` and framed with a razor-thin 1px metallic border (`#222634`).
3. **Surface Tier 2 (Z-2 - Nested Containers / Table Headers / Micro-Widgets):** Deep Obsidian (`#0D0F17`) inset with a 1px border (`#1B1F2C`).
4. **Surface Tier 3 (Z-3 - Floating Menus, Context Popovers, & Modals):** Charcoal Onyx (`#161924`) at 95% opacity, `backdrop-filter: blur(32px)`, bordered with `#333A4D`, accompanied by an ultra-diffused, ambient perimeter shadow: `0 24px 48px -12px rgba(0, 0, 0, 0.75), 0 0 1px 1px rgba(229, 193, 88, 0.08)`.

## Shapes

The geometric framework is calculated and uniform. Analytical modules, risk assessment containers, and high-level charts employ an exact 14px outer corner radius, creating an ergonomic silhouette without drifting into excessive playfulness.

### Corner Radius System
- **Main Analytical Panels & Cards:** Fixed `14px` (0.875rem) corner curvature.
- **Nested Elements & Input Fields:** `8px` (0.5rem) corner curvature (`roundedness: 2` scale) to ensure concentric alignment with host cards.
- **Badges, Status Chips, & Pill Switches:** Fully rounded pill structure (`9999px`) to immediately delineate state indicators from interactive data cards.

## Components

### Buttons
- **Primary Execution (Champagne Gold):** `#E5C158` fill with `#090A0F` text (Inter SemiBold). Zero border. Micro-hover adds subtle gold luminous bloom (`box-shadow: 0 0 20px rgba(229, 193, 88, 0.25)`).
- **Secondary Analytical (Electric Indigo):** `#6366F1` fill with `#F8FAFC` text. Micro-hover lifts background to `#4F46E5`.
- **Ghost/Tertiary:** Transparent fill, `#94A3B8` text, framed with a 1px `#222634` metallic border. On hover, text snaps to `#F8FAFC` and border transitions to `#6366F1`.
- **Dimensions:** Default height 40px, desktop compact 32px; padded horizontally with `space-md` (16px).

### Cards & Analytical Panels
- Composed of `#12141D` backdrops, 14px border radius, 1px `#222634` structural boundary, and 24px internal padding.
- Panel headers feature a two-part layout: the descriptive label (`label-md`, `#94A3B8`, uppercase) stacked directly over the primary figure (`headline-md` or `metric-lg`, `#F8FAFC`), flanked by an optional status chip or period switch.

### Data Tables & Ledger Lists
- **Header:** `#0D0F17` baseline, 36px height, uppercase `label-mono` text (`#94A3B8`). Zero vertical borders; subtle 1px border-bottom in `#222634`.
- **Rows:** Alternating transparent and `#12141D` states. Row height standard at 52px. Hover state highlights the full row with `#1A1D2B` and transitions the leftmost indicator notch to `#E5C158`.
- **Financial Cells:** Right-aligned numerals with Inter Tabular figures. Positive changes prepended with a subtle `+` in Soft Emerald Mint (`#10B981`); negative values in Warm Coral (`#F43F5E`).

### Chips & Semantic Badges
- Compact 22px height, pill-shaped (`border-radius: 9999px`).
- **Structure:** 10% opacity semantic background tint, matching 1px solid border at 30% opacity, paired with high-contrast foreground text:
  - *Positive:* BG `rgba(16, 185, 129, 0.1)`, Border `rgba(16, 185, 129, 0.3)`, Text `#10B981`.
  - *Alert:* BG `rgba(244, 63, 94, 0.1)`, Border `rgba(244, 63, 94, 0.3)`, Text `#F43F5E`.
  - *Neutral/Tier:* BG `rgba(229, 193, 88, 0.1)`, Border `rgba(229, 193, 88, 0.3)`, Text `#E5C158`.

### Input Fields & Selectors
- Matte surface `#090A0F`, 1px boundary in `#222634`, 8px border radius, 40px height.
- Text rendered in `#F8FAFC` with `#475569` placeholders. 
- Focus state instantly activates a 1px solid `#6366F1` border with a subtle indigo aura (`box-shadow: 0 0 0 1px #6366F1, 0 0 12px rgba(99, 102, 241, 0.2)`).

### Metric Gauges & Sparklines
- Chart baselines stripped of gridlines; tick marks rendered in minimal `#222634`.
- Sparkline stroke width locked at 2px with an ultra-smooth cubic bezier curvature. Gradient area beneath stroke fades from 20% accent color to 0% transparent at the base.