#!/usr/bin/env python3
"""
extract_tokens.py
-----------------
Fetches a website's CSS and extracts all design tokens:
colors, typography, spacing, border-radius, buttons, gradients.

Usage:
    python extract_tokens.py https://www.example.com/

Output:
    tokens.json  — structured token map ready for generate_ds.py
"""

import urllib.request
import re
import json
import sys
from collections import Counter

# ─────────────────────────────────────────────
# 1. FETCH
# ─────────────────────────────────────────────

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=15).read().decode("utf-8", errors="ignore")


def find_css_urls(base_url, html):
    """Extract all CSS hrefs from HTML, return absolute URLs."""
    domain = "/".join(base_url.split("/")[:3])
    hrefs = re.findall(r'href=["\']([^"\']*\.css[^"\']*)["\']', html)
    urls = []
    for h in hrefs:
        if h.startswith("http"):
            urls.append(h)
        elif h.startswith("/"):
            urls.append(domain + h)
        else:
            urls.append(base_url.rstrip("/") + "/" + h)
    return urls


def pick_best_css(urls):
    """
    Heuristic: prefer theme/main/style files.
    Deprioritize: normalize, reset, font, print, admin, block.
    """
    score_map = {
        "theme": 10, "main": 9, "style": 8, "app": 7,
        "global": 6, "base": 5, "site": 5,
    }
    low_map = {
        "reset": -10, "normalize": -10, "font": -5,
        "print": -10, "admin": -8, "block": -5,
        "gutenberg": -5, "woocommerce": -3,
    }
    def score(url):
        s = 0
        u = url.lower()
        for k, v in score_map.items():
            if k in u: s += v
        for k, v in low_map.items():
            if k in u: s += v
        return s

    return sorted(urls, key=score, reverse=True)


# ─────────────────────────────────────────────
# 2. EXTRACT COLORS
# ─────────────────────────────────────────────

def normalize_hex(h):
    """Normalize 3-digit hex to 6-digit."""
    h = h.lstrip("#").upper()
    if len(h) == 3:
        h = h[0]*2 + h[1]*2 + h[2]*2
    return "#" + h


def extract_colors(css):
    """Return Counter of all hex colors found in CSS."""
    hexes = re.findall(r'#([0-9A-Fa-f]{6}|[0-9A-Fa-f]{3})\b', css)
    return Counter([normalize_hex("#" + h) for h in hexes])


def extract_css_vars(css):
    """Extract :root CSS custom properties."""
    root_match = re.search(r':root\s*\{([^}]+)\}', css, re.DOTALL)
    if not root_match:
        return {}
    block = root_match.group(1)
    pairs = re.findall(r'(--[\w-]+)\s*:\s*([^;]+);', block)
    return {k.strip(): v.strip() for k, v in pairs}


def extract_rgba(css):
    """Extract rgba/rgb colors, convert to approximate hex."""
    def rgb_to_hex(r, g, b):
        return "#{:02X}{:02X}{:02X}".format(int(r), int(g), int(b))
    
    rgbas = re.findall(r'rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)', css)
    return Counter([rgb_to_hex(*c) for c in rgbas])


# ─────────────────────────────────────────────
# 3. EXTRACT TYPOGRAPHY
# ─────────────────────────────────────────────

def extract_fonts(css):
    """Return list of font families, most common first."""
    families = re.findall(r'font-family\s*:\s*([^;}{]+);', css)
    # Clean up and normalize
    cleaned = []
    for f in families:
        # Take first font in stack
        first = f.split(",")[0].strip().strip("'\"")
        if first.lower() not in ("inherit", "initial", "unset", "revert"):
            cleaned.append(first)
    return [f for f, _ in Counter(cleaned).most_common(5)]


def extract_font_weights(css):
    weights = re.findall(r'font-weight\s*:\s*(\d+)', css)
    return sorted(set(int(w) for w in weights))


def extract_font_sizes(css):
    sizes = re.findall(r'font-size\s*:\s*([\d.]+)(px|rem|em)', css)
    px_sizes = []
    for val, unit in sizes:
        v = float(val)
        if unit == "rem": v = round(v * 16, 1)
        elif unit == "em": v = round(v * 16, 1)
        px_sizes.append(v)
    return sorted(set(px_sizes))


def extract_letter_spacing(css):
    ls = re.findall(r'letter-spacing\s*:\s*([-\d.]+)(px|em)', css)
    return [f"{v}{u}" for v, u in ls[:5]]


# ─────────────────────────────────────────────
# 4. EXTRACT SHAPE & LAYOUT
# ─────────────────────────────────────────────

def extract_border_radii(css):
    radii = re.findall(r'border-radius\s*:\s*([\d.]+px)', css)
    return sorted(set(radii), key=lambda r: float(r.replace("px", "")))


def extract_box_shadows(css):
    shadows = re.findall(r'box-shadow\s*:\s*([^;}{]+);', css)
    return list(set(s.strip() for s in shadows[:8]))


# ─────────────────────────────────────────────
# 5. EXTRACT BUTTONS
# ─────────────────────────────────────────────

def extract_button_rules(css):
    """
    Find the primary button class and extract its full rule.
    Checks: .bt, .btn, .button, .cta, .solicitar, and variants.
    """
    # Patterns to search for
    candidates = [
        r'\.bt\b(?!n)(?!-)[^{]*\{[^}]+\}',  # .bt but not .btn
        r'\.btn(?:-primary|-dark|-default)?[^{]*\{[^}]+\}',
        r'\.button(?:-primary)?[^{]*\{[^}]+\}',
        r'button\b[^{]*\{[^}]+\}',
    ]
    results = {}
    for pattern in candidates:
        matches = re.finditer(pattern, css, re.IGNORECASE)
        for m in matches:
            rule = m.group()
            selector = rule.split("{")[0].strip()
            body = rule.split("{", 1)[1].rstrip("}")
            results[selector] = {}
            for prop in ["border-radius", "background", "background-color",
                         "border", "color", "padding", "font-size",
                         "font-weight", "letter-spacing", "box-shadow",
                         "line-height", "text-transform"]:
                match = re.search(rf'{prop}\s*:\s*([^;]+);', body)
                if match:
                    results[selector][prop] = match.group(1).strip()
    return results


# ─────────────────────────────────────────────
# 6. EXTRACT GRADIENTS
# ─────────────────────────────────────────────

def extract_gradients(css):
    grads = re.findall(r'linear-gradient\([^)]+\)', css)
    return list(set(grads[:8]))


# ─────────────────────────────────────────────
# 7. INFER SEMANTIC ROLES
# ─────────────────────────────────────────────

def infer_roles(color_counts, css_vars, css):
    """
    Map raw color frequencies to semantic roles.
    Returns a dict: { role: hex }
    """
    # CSS vars take priority — they're intentional design decisions
    var_colors = {}
    for k, v in css_vars.items():
        if v.startswith("#"):
            var_colors[k] = normalize_hex(v)

    # Sort by frequency
    ranked = [c for c, _ in color_counts.most_common(30)]

    def find_color(keywords, ranked):
        """Find a color matching keywords in CSS variable names."""
        for kw in keywords:
            for var_name, hex_val in var_colors.items():
                if kw in var_name.lower():
                    return hex_val
        return None

    roles = {}

    # Try var names first
    roles["brand_primary"] = (
        find_color(["primary", "brand", "accent", "main"], var_colors)
        or (ranked[0] if ranked else "#000000")
    )
    roles["brand_dark"] = (
        find_color(["dark", "deep", "900", "800"], var_colors)
        or (ranked[1] if len(ranked) > 1 else "#333333")
    )
    roles["text_primary"] = (
        find_color(["text", "body", "foreground"], var_colors)
        or "#333333"
    )
    roles["page_bg"] = (
        find_color(["bg", "background", "page"], var_colors)
        or "#f5f5f5"
    )
    roles["border"] = (
        find_color(["border", "stroke", "divider"], var_colors)
        or "#d1d3d4"
    )

    return roles


# ─────────────────────────────────────────────
# 8. MAIN
# ─────────────────────────────────────────────

def extract(site_url):
    print(f"Fetching {site_url} ...")
    html = fetch(site_url)

    css_urls = find_css_urls(site_url, html)
    css_urls = pick_best_css(css_urls)

    print(f"Found {len(css_urls)} CSS files. Fetching top candidates...")

    all_css = ""
    for url in css_urls[:4]:
        try:
            css = fetch(url)
            all_css += "\n" + css
            print(f"  ✓ {url[:80]} ({len(css):,} chars)")
        except Exception as e:
            print(f"  ✗ {url[:80]} — {e}")

    if not all_css:
        print("ERROR: Could not fetch any CSS.")
        return None

    print(f"\nTotal CSS: {len(all_css):,} chars")

    # Extract everything
    color_counts = extract_colors(all_css)
    rgba_counts  = extract_rgba(all_css)
    color_counts.update(rgba_counts)

    css_vars    = extract_css_vars(all_css)
    fonts       = extract_fonts(all_css)
    weights     = extract_font_weights(all_css)
    sizes       = extract_font_sizes(all_css)
    radii       = extract_border_radii(all_css)
    shadows     = extract_box_shadows(all_css)
    buttons     = extract_button_rules(all_css)
    gradients   = extract_gradients(all_css)
    roles       = infer_roles(color_counts, css_vars, all_css)

    tokens = {
        "source_url":    site_url,
        "colors": {
            "top_30":    [(c, n) for c, n in color_counts.most_common(30)],
            "css_vars":  css_vars,
            "roles":     roles,
        },
        "typography": {
            "fonts":          fonts,
            "weights":        weights,
            "sizes_px":       sizes,
            "letter_spacing": extract_letter_spacing(all_css),
        },
        "shape": {
            "border_radii":   radii,
            "box_shadows":    shadows,
        },
        "buttons":    buttons,
        "gradients":  gradients,
    }

    # Print summary
    print("\n=== TOKEN SUMMARY ===")
    print(f"Top colors:")
    for c, n in color_counts.most_common(12):
        print(f"  {c}  ×{n}")
    print(f"\nCSS vars found: {len(css_vars)}")
    print(f"Primary font: {fonts[0] if fonts else 'unknown'}")
    print(f"Border radii: {radii}")
    print(f"Button classes found: {list(buttons.keys())[:5]}")
    print(f"Gradients: {len(gradients)}")
    print(f"\nInferred roles:")
    for k, v in roles.items():
        print(f"  {k}: {v}")

    return tokens


if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else "https://www.cibra.com/"
    tokens = extract(url)
    if tokens:
        with open("/home/claude/tokens.json", "w") as f:
            json.dump(tokens, f, indent=2)
        print("\nSaved to /home/claude/tokens.json")