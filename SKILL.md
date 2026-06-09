---
name: design-system-extractor
description: >
  Extract a complete design system from any website URL and generate a
  polished, interactive HTML design system reference document. Use this skill
  whenever the user says things like "create a design system for [site]",
  "extract the styles from [URL]", "make a design system based on [brand]",
  "build a style guide for [company]", or shares a website link and asks for
  brand/design documentation. Also trigger when the user uploads a logo or
  brand asset and asks to generate a design system around it. Always use this
  skill for any design system, style guide, or brand reference creation task —
  even if the user phrases it casually like "get the colors from that site".
---

# Design System Extractor

Extracts the real CSS, colors, typography, buttons, and brand assets from a
live website and produces a complete, interactive HTML design system document.

## Process Overview

```
1. Fetch & Parse   →  Pull CSS files, extract all tokens
2. Collect Assets  →  Download logo SVG/PNG, detect icon library
3. Analyze Brand   →  Identify hierarchy, patterns, intent
4. Generate DS     →  Build interactive HTML design system
5. Deliver         →  present_files to user
```

---

## Step 1 — Fetch & Extract

### 1a. Scrape the homepage HTML

```python
import urllib.request, re

url = "https://www.example.com/"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
html = urllib.request.urlopen(req).read().decode("utf-8", errors="ignore")
```

Find all linked CSS files:
```python
css_links = re.findall(r'href=["\']([^"\']*\.css[^"\']*)["\']', html)
```

Also check for inline `<style>` blocks and `data-*` color attributes.

### 1b. Fetch the primary CSS file

Prioritize theme CSS files (e.g. `theme.css`, `main.css`, `style.css`,
`[site-name].css`). Fetch the largest/most-specific one first:

```python
css_url = "https://www.example.com/wp-content/themes/theme/assets/css/main.css"
req = urllib.request.Request(css_url, headers={"User-Agent": "Mozilla/5.0"})
css = urllib.request.urlopen(req).read().decode("utf-8", errors="ignore")
```

### 1c. Extract tokens from CSS

Run `scripts/extract_tokens.py` — see that file for the full extraction logic.

Key extractions:
- **All hex colors** → count occurrences, rank by frequency
- **All rgba/rgb colors** → normalize to hex where possible  
- **CSS custom properties** (`:root { --var: value }`) → highest priority
- **font-family** declarations → identify primary typeface
- **font-size/weight/line-height** → build type scale
- **border-radius** values → identify shape language (sharp / rounded / pill)
- **box-shadow** patterns → elevation system
- **Button classes** (`.btn`, `.bt`, `.cta`, `.button`) → extract full ruleset
- **Gradient declarations** → exact syntax
- **Background colors** → page, card, section backgrounds

### 1d. Detect icon library

Check HTML for script tags or class patterns:
- `iconify-icon` → Solar Icons / Iconify
- `fa-` classes → Font Awesome
- `material-icons` → Material Icons
- `bi-` → Bootstrap Icons

---

## Step 2 — Collect Brand Assets

### Logo

1. Look for `<img>` tags with `logo` in src, alt, or class
2. Check `/logo.svg`, `/assets/logo.svg`, `/images/logo.svg`
3. Prefer **SVG** — embed inline (no base64 PNG issues)
4. If only PNG available, embed as base64 BUT use CSS filter trick for dark
   backgrounds instead of a separate dark version:
   `filter: brightness(0) invert(1)`

**Critical:** Never use a PNG with a solid background as the logo asset in the
design system. If the PNG has a black/white background baked in, use the SVG
instead or reconstruct the wordmark from the site's font + color.

### Favicon / Icon mark

Check `<link rel="icon">` and common paths for an icon-only version of the
brand mark (useful for the "icon isolated" showcase card).

---

## Step 3 — Analyze & Map Tokens

After extraction, build a structured token map:

```python
tokens = {
    "brand": {
        "primary": "#xxxxxx",      # Most frequent accent / CTA color
        "secondary": "#xxxxxx",    # Hover states / secondary accent
        "dark": "#xxxxxx",         # Dark variant (filled button bg)
        "light": "#xxxxxx",        # Light tint (bg sections)
        "pale": "#xxxxxx",         # Very light bg / ghost
    },
    "text": {
        "primary": "#xxxxxx",      # Main body text
        "secondary": "#xxxxxx",    # Subtext
        "muted": "#xxxxxx",        # Hints, placeholders
        "faint": "#xxxxxx",        # Disabled, ghost
    },
    "surface": {
        "page": "#xxxxxx",         # Page background
        "card": "#xxxxxx",         # Card background
        "elevated": "#xxxxxx",     # Slightly lifted surface
        "dark": "#xxxxxx",         # Dark section bg
    },
    "border": "#xxxxxx",
    "font": {
        "primary": "Inter",        # Main font family
        "mono": "DM Mono",         # Code / label font (if any)
        "serif": None,             # Editorial font (if any)
    },
    "radius": {
        "sm": "4px",
        "md": "8px",
        "lg": "16px",
        "pill": "28px",            # Button pill radius if applicable
        "full": "50%",
    },
    "button": {
        "class": ".bt",            # Actual CSS class used
        "style": "pill|rect|rounded",
        "primary_bg": "#xxxxxx",
        "primary_text": "#xxxxxx",
        "border_radius": "28px",
        "shadow": "...",
    },
    "gradients": [
        "linear-gradient(124deg, #B0D235 -52%, #407928 151%)",
    ]
}
```

### Naming the color roles

Don't just use hex values — infer semantic roles:
- The color used most on CTAs / primary buttons → `brand.primary`
- The darkest green/blue/etc. used for text → `text.primary` or `brand.dark`  
- The page background (lightest neutral) → `surface.page`
- Use frequency counts to distinguish "accent used in CTAs" from
  "decoration used once"

---

## Step 4 — Generate the HTML Design System

Use `scripts/generate_ds.py` as the template engine base. The output HTML must:

### Structure (sections in order)

| # | Section | Content |
|---|---------|---------|
| 0 | **Hero** | System overview card, animated terminal log, CTA buttons |
| 00 | **Logo & Identity** | 3 showcase cards (light / dark / icon), sizing guide, usage rules |
| 01 | **Typography** | Full type scale table with live previews |
| 02 | **Colors & Surfaces** | Primary palette spotlight, full scale swatches, text hierarchy, gradients |
| 03 | **Components** | Buttons (all variants), Inputs, Cards (3 types), Tags/Status, Alerts |
| 04 | **Grid & Layout** | 12-col grid demo, spacing scale, border-radius reference |
| 05 | **Motion** | Animation catalog, timing reference |
| 06 | **Icons** | Icon grid with hover states, size guide |
| — | **Footer** | Dark bg, logo white variant, navigation links |

### Design principles for the output file

**Visual identity must match the brand:**
- Page background = `surface.page` from extracted tokens (never assume white or dark)
- Accent dots, borders, section labels = `brand.primary`
- Button components = exact extracted CSS (border-radius, padding, shadow)
- Font = extracted font family loaded from Google Fonts

**Header layout (critical — must not break):**
```html
<header style="background:#fff; border-bottom:1px solid var(--border);
               position:sticky; top:0; z-index:50; height:66px;
               display:flex; align-items:center;">
  <div style="max-width:1920px; margin:0 auto; padding:0 32px; width:100%;
              display:flex; align-items:center; gap:32px;">

    <!-- Logo: flex-shrink:0 — never wraps -->
    <a href="#hero" style="display:flex; align-items:center; gap:16px;
                            text-decoration:none; flex-shrink:0;">
      <!-- SVG logo inline here -->
      <span style="...separator..."></span>
      <span style="...Design System label..."></span>
    </a>

    <!-- Nav: flex:1 + justify-content:center — fills middle -->
    <nav style="display:flex; align-items:center; gap:2px;
                flex:1; justify-content:center;">
      <!-- nav links -->
    </nav>

    <!-- Badge: flex-shrink:0 — pinned right -->
    <div style="display:flex; align-items:center; gap:8px; flex-shrink:0;">
      <!-- live dot + "Pattern Library v1.0" -->
    </div>

  </div>
</header>
```

**Never use** `justify-content:space-between` with 3 items — it causes overlap
at mid-widths. Always use `flex:1` on the center element.

**Logo rendering:**
- Always use **inline SVG** — never `<img src="...png">` with baked backgrounds
- If only PNG available and it has a dark/light background baked in,
  reconstruct as SVG using the site font + brand color, or use CSS filter
- For the "dark background" variant in the logo section: either change `fill`
  to `white` in the SVG paths, or use `filter:brightness(0) invert(1)` on `<img>`

**Button components must be pixel-accurate:**
- Extract the real class (`.bt`, `.btn`, etc.)
- Copy the exact `border-radius`, `padding`, `line-height`, `font-weight`,
  `letter-spacing`, `box-shadow`
- Show all variants: default outline, filled primary, filled accent, white/ghost

**Animations:**
- Scroll-triggered fade-in-up: `opacity:0 → 1`, `translateY(24px → 0)`,
  `duration:0.7s`, `easing:cubic-bezier(.2,.8,.2,1)`
- Float: `translateY(0 → -8px → 0)`, `5s ease-in-out infinite`
- Terminal log: `translateY(-50%)` infinite scroll
- IntersectionObserver fires `.animate` class → triggers CSS animation

**Terminal log in hero card:**  
Must scroll infinitely. Content = system boot messages referencing
extracted tokens (real hex values, font names, CSS class names).

---

## Step 5 — Quality Checklist

Before delivering, verify:

- [ ] Header layout: logo left, nav center, badge right — no overlap at any width
- [ ] Logo SVG renders without background artifacts
- [ ] Logo has correct dark-background variant (white paths or CSS filter)
- [ ] Brand color matches exactly (extracted from CSS/SVG, not approximated)
- [ ] Buttons have correct border-radius (pill vs rect vs rounded)
- [ ] Button hover states are interactive (`onmouseover` JS or CSS `:hover`)
- [ ] Type scale uses real extracted font (Google Fonts import in `<head>`)
- [ ] Color swatches show actual hex values
- [ ] All animations work (terminal scrolls, dots pulse, cards float)
- [ ] Footer has white logo variant on dark background
- [ ] File is self-contained (all assets inline — no external img dependencies)
- [ ] No broken `clip-path` IDs (each SVG needs unique `id` values)

---

## Common Pitfalls

| Problem | Cause | Fix |
|---------|-------|-----|
| Logo with black background | PNG with baked bg | Use SVG inline instead |
| Nav menu overlapping logo | `space-between` with no widths | Use `flex:1` on nav |
| Wrong brand color | Guessing instead of extracting | Always read CSS first |
| Buttons look different from site | Not reading the real class | Extract `.bt` / `.btn` rules |
| Duplicate `clip-path` IDs | Multiple SVGs with same ID | Use unique IDs per SVG instance |
| Colors too dark/light | Extracting bg colors as brand | Use frequency + context |
| Terminal not scrolling | Wrong animation target | Wrap content in inner div, animate that |

---

## Reference Files

- `scripts/extract_tokens.py` — CSS parsing and token extraction logic
- `scripts/generate_ds.py` — HTML template generator
- `references/color-roles.md` — Guide to mapping extracted colors to semantic roles
- `references/button-patterns.md` — Common CSS button patterns across frameworks