# Button Patterns Reference

Common CSS button patterns across different frameworks and conventions.
Use this to recognize button systems when extracting from real sites.

## WordPress / Custom Theme Buttons

### `.bt` (Cibra-style — pill)
```css
.bt {
  border: 2px solid #3f5b37;
  border-radius: 28px;          /* pill shape */
  padding: 0 30px;
  color: #3f5b37;
  font-size: 16px;
  font-weight: 600;
  line-height: 52px;
  letter-spacing: -0.32px;
  text-decoration: none;
  display: inline-block;
}
.bt.dark {
  background: #3f5b37;
  border: none;
  color: white;
  box-shadow: 0 4px 16px 0 rgba(63,91,55,.6);
}
.bt.light-green {
  background: #A1D30F;
  color: #0e7b6f;
}
```

### Bootstrap `.btn`
```css
.btn {
  border-radius: 4px;           /* slightly rounded */
  padding: 6px 12px;
  font-size: 14px;
  font-weight: 400;
  line-height: 1.42857;
}
.btn-primary {
  background-color: #337ab7;
  border-color: #2e6da4;
  color: #fff;
}
```

### Tailwind-based `.btn`
```css
/* Usually utility classes, no single rule */
/* Look for: rounded-*, bg-*, text-*, px-*, py-* */
```

### Elementor buttons
```css
.elementor-button {
  border-radius: 3px;
  font-size: 15px;
  padding: 12px 24px;
  letter-spacing: 0;
}
```

---

## Recognizing Button Variants

| Pattern | What to look for |
|---------|-----------------|
| **Pill** | `border-radius: 20px+` or `border-radius: 9999px` |
| **Sharp** | `border-radius: 0` or no border-radius |
| **Rounded** | `border-radius: 4-12px` |
| **Outline** | `background: transparent`, `border: 2px solid` |
| **Filled** | `background: [color]`, no border or `border: none` |
| **Ghost** | Transparent bg, white border, white text |

---

## Shadow Patterns

Common button shadow patterns and what they signal:

```css
/* Glow shadow — brand color */
box-shadow: 0 4px 16px 0 rgba(63,91,55,.6), 0 -8px 32px 0 rgba(63,91,55,.24);

/* Soft elevation — neutral */
box-shadow: 0 2px 4px rgba(0,0,0,.15);

/* Hard elevation — Material Design style */
box-shadow: 0 3px 1px -2px rgba(0,0,0,.2), 0 2px 2px 0 rgba(0,0,0,.14);
```

The glow shadow (matching the brand color) = premium/hero CTA style.
Always preserve the exact syntax when recreating in the design system.

---

## Hover State Patterns

```css
/* Gradient reveal on hover */
.bt.dark:hover {
  background-image: linear-gradient(to bottom, #628354 0%, #3f5b37 100%);
}

/* Color shift */
.bt:hover {
  border-color: #92b731;
  color: #92b731;
}

/* Fill on hover (outline → filled) */
.bt:hover {
  background: #3f5b37;
  color: white;
}
```

---

## Mapping Extracted Buttons to DS Components

When generating the design system, create 4 button variants:

1. **Primary filled** → The `.bt.dark` / `.btn-primary` equivalent
2. **Outline** → The `.bt` base / border-only variant  
3. **Brand accent** → The `.bt.light-green` / branded filled variant
4. **Ghost/White** → For use on dark backgrounds

Always show interactive hover states with `onmouseover`/`onmouseout` JS
(not pure CSS `:hover`) since the DS is a static HTML file without a stylesheet.