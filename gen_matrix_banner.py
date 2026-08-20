"""
Matrix Rain GitHub Banner Generator (with Unicode fancy-font text)
--------------------------------------------------------------------
Generates an animated "Matrix rain" SVG banner (falling code columns)
with a centered info panel. The panel text uses Unicode Mathematical
Alphanumeric styling (bold / italic / monospace / double-struck / script)
instead of plain ASCII, so it reads as "different fonts" even though
it's all rendered with one font-family.

Output: matrix_banner.svg  (860x240, GitHub-README-safe)

Note: GitHub's SVG sanitizer strips <animate>/SMIL tags when a raw SVG
is rendered inline via markdown image embedding, so the falling-rain
animation may appear static there. It animates correctly when opened
directly (browser, VS Code preview, etc.) or embedded via a service
that doesn't sanitize SVG.
"""

import random
import xml.dom.minidom
from xml.sax.saxutils import escape as xml_escape


# ---------------------------------------------------------------------------
# Unicode fancy-font mapping utilities
# ---------------------------------------------------------------------------

def build_map(base_upper, base_lower, base_digit=None, exceptions=None):
    """Build a char -> styled-char mapping for a contiguous Unicode block."""
    m = {}
    exceptions = exceptions or {}

    for i, code in enumerate(range(ord('A'), ord('Z') + 1)):
        ch = chr(code)
        m[ch] = exceptions.get(ch, chr(base_upper + i))

    for i, code in enumerate(range(ord('a'), ord('z') + 1)):
        ch = chr(code)
        m[ch] = exceptions.get(ch, chr(base_lower + i))

    if base_digit is not None:
        for i, code in enumerate(range(ord('0'), ord('9') + 1)):
            ch = chr(code)
            m[ch] = exceptions.get(ch, chr(base_digit + i))

    return m


def apply_style(text, style_map):
    """Convert text using the given style map. Unmapped chars pass through unchanged."""
    return "".join(style_map.get(c, c) for c in text)


BOLD = build_map(0x1D400, 0x1D41A, 0x1D7CE)

ITALIC = build_map(0x1D434, 0x1D44E, None, exceptions={
    'h': '\u210E',
})

MONOSPACE = build_map(0x1D670, 0x1D68A, 0x1D7F6)

SANS_BOLD = build_map(0x1D5D4, 0x1D5EE, 0x1D7EC)

DOUBLE_STRUCK = build_map(0x1D538, 0x1D552, 0x1D7D8, exceptions={
    'C': '\u2102', 'H': '\u210D', 'N': '\u2115', 'P': '\u2119',
    'Q': '\u211A', 'R': '\u211D', 'Z': '\u2124',
})

SCRIPT = build_map(0x1D49C, 0x1D4B6, None, exceptions={
    'B': '\u212C', 'E': '\u2130', 'F': '\u2131', 'H': '\u210B',
    'I': '\u2110', 'L': '\u2112', 'M': '\u2133', 'R': '\u211B',
    'e': '\u212F', 'g': '\u210A', 'o': '\u2134',
})


# ---------------------------------------------------------------------------
# Matrix rain SVG generator
# ---------------------------------------------------------------------------

W, H = 860, 240
# IMPORTANT: no < or > here. Those are XML metacharacters -- dropping one
# straight into <tspan>...</tspan> text content produces invalid XML
# (e.g. "<tspan>&lt;</tspan>" vs the broken "<tspan><</tspan>"), and GitHub's
# strict SVG parser rejects the *entire file* with "Invalid image source"
# when that happens. Every char below is XML-safe as bare text.
CHARSET = list("01#[]{}*|~-()$@%!^;+.=?")
FONT_MONO = "SFMono-Regular, Consolas, 'Liberation Mono', Menlo, monospace"
FONT_UI = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"


def gen_rain_columns(seed=7, animated=True):
    """
    animated=True  -> uses <animate> (SMIL). Looks great locally/in a browser,
                       but GitHub's file-preview sanitizer REJECTS <animate>
                       entirely and shows "Error rendering embedded code".
    animated=False -> static columns frozen at random y positions. No
                       <animate> tags at all, so it renders fine on GitHub
                       (Preview tab, and embedded via <img>/markdown).
    """
    random.seed(seed)
    parts = []
    x = 1
    col_i = 0
    while x <= W - 9:
        is_blue = (col_i % 6 == 5)
        dim = "#1d3a5f" if is_blue else "#0e4429"
        mid = "#58a6ff" if is_blue else "#39d353"
        bright = "#a8d8ff" if is_blue else "#a7f3d0"

        dim_chars = [random.choice(CHARSET) for _ in range(20)]
        mid_chars = [random.choice(CHARSET) for _ in range(3)]
        bright_char = random.choice(CHARSET)

        if animated:
            dur = round(random.uniform(2.7, 6.5), 2)
            begin = round(random.uniform(0.05, 2.0), 2)

            tspans_dim = "".join(f'<tspan x="{x}" dy="14">{c}</tspan>' for c in dim_chars)
            parts.append(
                f'  <text x="{x}" y="0" font-family="{FONT_MONO}" font-size="12" fill="{dim}" '
                f'dominant-baseline="hanging" xml:space="preserve">{tspans_dim}'
                f'<animate attributeName="y" from="-322" to="{H + 14}" dur="{dur}s" '
                f'begin="{begin}s" repeatCount="indefinite" /></text>'
            )

            tspans_mid = "".join(f'<tspan x="{x}" dy="14">{c}</tspan>' for c in mid_chars)
            parts.append(
                f'  <text x="{x}" y="0" font-family="{FONT_MONO}" font-size="12" fill="{mid}" '
                f'dominant-baseline="hanging" xml:space="preserve">{tspans_mid}'
                f'<animate attributeName="y" from="-42" to="{H + 14}" dur="{dur}s" '
                f'begin="{begin}s" repeatCount="indefinite" /></text>'
            )

            parts.append(
                f'  <text x="{x}" y="0" font-family="{FONT_MONO}" font-size="12" fill="{bright}" '
                f'font-weight="bold" dominant-baseline="hanging">{bright_char}'
                f'<animate attributeName="y" from="-14" to="{H + 14}" dur="{dur}s" '
                f'begin="{begin}s" repeatCount="indefinite" /></text>'
            )
        else:
            # Frozen positions: pick a random start y for this column's streak
            # so columns look staggered like a paused rain animation.
            start_y = random.randint(-260, H - 40)

            tspans_dim = "".join(f'<tspan x="{x}" dy="14">{c}</tspan>' for c in dim_chars)
            parts.append(
                f'  <text x="{x}" y="{start_y}" font-family="{FONT_MONO}" font-size="12" '
                f'fill="{dim}" dominant-baseline="hanging" xml:space="preserve">{tspans_dim}</text>'
            )

            tail_y = start_y + 20 * 14
            tspans_mid = "".join(f'<tspan x="{x}" dy="14">{c}</tspan>' for c in mid_chars)
            parts.append(
                f'  <text x="{x}" y="{tail_y}" font-family="{FONT_MONO}" font-size="12" '
                f'fill="{mid}" dominant-baseline="hanging" xml:space="preserve">{tspans_mid}</text>'
            )

            head_y = tail_y + 3 * 14
            parts.append(
                f'  <text x="{x}" y="{head_y}" font-family="{FONT_MONO}" font-size="12" '
                f'fill="{bright}" font-weight="bold" dominant-baseline="hanging">{bright_char}</text>'
            )

        x += 10
        col_i += 1
    return parts


def gen_banner(
    name="Yash Pawade",
    tagline="PHP · JAVA · KOTLIN · JS",
    projects=("WallHub", "DigiInviteEve", "JobSafer"),
    seed=7,
    animated=True,
):
    svg = []
    svg.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
    svg.append(f'  <rect width="{W}" height="{H}" rx="10" fill="#0d1117" />')
    svg.append('''  <defs>
    <linearGradient id="fadeTop" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%"   stop-color="#0d1117" stop-opacity="1" />
      <stop offset="30%"  stop-color="#0d1117" stop-opacity="0" />
    </linearGradient>
    <linearGradient id="fadeBot" x1="0" y1="0" x2="0" y2="1">
      <stop offset="70%"  stop-color="#0d1117" stop-opacity="0" />
      <stop offset="100%" stop-color="#0d1117" stop-opacity="1" />
    </linearGradient>
  </defs>''')

    svg.extend(gen_rain_columns(seed=seed, animated=animated))

    svg.append(f'  <rect width="{W}" height="{H}" rx="10" fill="url(#fadeTop)" />')
    svg.append(f'  <rect width="{W}" height="{H}" rx="10" fill="url(#fadeBot)" />')

    # Bottom info panel
    panel_w, panel_h = 380, 82
    panel_x = (W - panel_w) / 2
    panel_y = 82
    svg.append(
        f'  <rect x="{panel_x}" y="{panel_y}" width="{panel_w}" height="{panel_h}" '
        f'rx="6" fill="#0d1117" fill-opacity="0.82" />'
    )

    cx = W / 2

    # Name -- bold Unicode math font, rendered via generic sans-serif family
    styled_name = xml_escape(apply_style(name, BOLD))
    svg.append(
        f'  <text x="{cx}" y="{panel_y + 26}" text-anchor="middle" font-family="{FONT_UI}" '
        f'font-size="28" letter-spacing="4" fill="#39d353" opacity="0.95">{styled_name}</text>'
    )

    # Tagline -- monospace Unicode font, bright color
    styled_tagline = xml_escape(apply_style(tagline.replace(" · ", " "), MONOSPACE))
    svg.append(
        f'  <text x="{cx}" y="{panel_y + 46}" text-anchor="middle" font-family="{FONT_MONO}" '
        f'font-size="12" fill="#ffd166" letter-spacing="2">{styled_tagline}</text>'
    )

    # Projects heading -- script Unicode font
    styled_heading = xml_escape(apply_style("Projects", SCRIPT))
    svg.append(
        f'  <text x="{cx}" y="{panel_y + 62}" text-anchor="middle" font-family="{FONT_UI}" '
        f'font-size="13" fill="#8b949e" letter-spacing="1">{styled_heading}</text>'
    )

    # Project names -- double-struck Unicode font
    styled_projects = xml_escape(" · ".join(apply_style(p, DOUBLE_STRUCK) for p in projects))
    svg.append(
        f'  <text x="{cx}" y="{panel_y + 78}" text-anchor="middle" font-family="{FONT_UI}" '
        f'font-size="13" fill="#7ee787" letter-spacing="1">{styled_projects}</text>'
    )

    svg.append(f'  <rect width="{W}" height="{H}" rx="10" fill="none" stroke="#39d353" '
                f'stroke-opacity="0.15" stroke-width="1.5" />')
    svg.append('</svg>')

    return "\n".join(svg)


def validate_xml(path):
    """Parse the file as strict XML. Raises with a clear message on failure
    instead of silently shipping a file GitHub will reject."""
    try:
        xml.dom.minidom.parse(path)
        print(f"  OK: {path} is well-formed XML")
    except Exception as e:
        raise SystemExit(f"  INVALID XML in {path}: {e}")


if __name__ == "__main__":
    # Animated version -- GitHub's blob viewer DOES render <animate>/SMIL
    # fine (contrary to earlier assumption) as long as the XML itself is
    # well-formed. The real cause of "Invalid image source" was unescaped
    # '<'/'>' characters landing in text content -- fixed above.
    svg_animated = gen_banner(
        name="Yash Pawade",
        tagline="PHP · JAVA · KOTLIN · JS",
        projects=("WallHub", "DigiInviteEve", "JobSafer"),
        animated=True,
    )
    with open("matrix_banner.svg", "w", encoding="utf-8") as f:
        f.write(svg_animated)
    print("Wrote matrix_banner.svg (animated)")
    validate_xml("matrix_banner.svg")

    # Static version -- no <animate> tags at all, in case you ever run into
    # an environment that genuinely doesn't support SMIL.
    svg_static = gen_banner(
        name="Yash Pawade",
        tagline="PHP · JAVA · KOTLIN · JS",
        projects=("WallHub", "DigiInviteEve", "JobSafer"),
        animated=False,
    )
    with open("matrix_banner_github.svg", "w", encoding="utf-8") as f:
        f.write(svg_static)
    print("Wrote matrix_banner_github.svg (static)")
    validate_xml("matrix_banner_github.svg")
