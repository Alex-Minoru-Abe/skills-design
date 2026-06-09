# Color Roles Reference

How to map raw extracted colors to semantic design system roles.

## The Problem

CSS extraction gives you raw hex values and frequency counts. The challenge
is figuring out *which color does what* — which is the brand accent, which
is the page background, which is the body text.

## Decision Framework

### Step 1: Check CSS custom properties first

`:root` variables are the most reliable signal. Designers set these
intentionally. Match variable names to roles:

| Variable name pattern | Role |
|-----------------------|------|
| `--primary`, `--brand`, `--accent` | brand.primary |
| `--dark`, `--900`, `--800` | dark variant |
| `--bg`, `--background`, `--page` | surface.page |
| `--text`, `--body`, `--foreground` | text.primary |
| `--border`, `--stroke`, `--divider` | border |
| `--muted`, `--subtle`, `--faint` | text.muted |

### Step 2: Frequency + Context

If no CSS vars, use frequency + visual logic:

**Very high frequency (50+ occurrences):**
Usually body text (`#333`, `#58595b`), borders (`#d1d1d1`), or backgrounds
(`#f5f5f5`, `#fff`). These are the neutrals.

**Medium frequency (10-50 occurrences):**
Usually the brand primary. If it's a saturated color (not gray/near-white/
near-black), it's almost certainly the brand accent.

**Low frequency (1-9 occurrences):**
Usually decorative, hover states, or section-specific colors.

### Step 3: Luminance heuristic

```python
def luminance(hex_color):
    r, g, b = int(hex[1:3], 16), int(hex[3:5], 16), int(hex[5:7], 16)
    return 0.299 * r + 0.587 * g + 0.114 * b

# Very bright (>240) = likely background
# Very dark (<30)    = likely text
# Mid-saturated      = likely brand color
```

### Step 4: Button class context

The color used in `background` or `background-color` of the primary button
class (`.btn`, `.bt.dark`, `.btn-primary`) = `brand.dark` (filled CTA).

The color used in `border` of the outline button = `brand.primary` or `brand.dark`.

---

## Common Brand Color Patterns

### Single-color brands (most common)
One strong accent + neutrals. E.g., Cibra: `#A1D30F` lime + `#3f5b37` dark.

→ Map:
- Saturated accent = `brand.primary`
- Dark variant = `brand.dark`  
- Tints at 10-20% opacity = `brand.pale`, `brand.ghost`

### Dual-color brands
Two distinct accent colors (primary + secondary). E.g., blue + orange.

→ Map first accent as `brand.primary`, second as `brand.secondary` or `brand.accent`.

### Monochrome brands
Single color family, mostly neutrals with one strong hue.

→ Identify the hue even if muted. Don't mistake a warm gray for "no brand color."

---

## Red Flags

- If your "brand primary" is `#ffffff`, `#000000`, `#333333`, or `#f5f5f5`
  — you've picked a neutral, not the brand color. Go back and look harder.

- If there are 3+ very different saturated colors with similar frequency —
  check if the site has product/category color coding. Pick the one used
  in button backgrounds and navigation.

- Colors that appear only in `background-image: linear-gradient(...)` might
  be gradient stops, not standalone brand colors. Extract the full gradient
  syntax separately.