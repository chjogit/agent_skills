"""The generator as first written for this skill (kept as the 'before' example).

Problems logo_check.py finds in its output: white background rect, a white circle/polygon
drawn on top instead of a <mask>, Arial <text> that is not outlined, opacity that 1-color
printing loses. Run: python3 examples/before/original_logo.py examples/before
"""
import math
import sys
from pathlib import Path

PHI = (1 + math.sqrt(5)) / 2


def _golden_ratio_group(primary, accent):
    r1 = 78.0
    r2 = r1 / PHI
    r3 = r2 / PHI
    cx, cy = 200.0, 165.0
    return "\n  ".join([
        f'<circle cx="{cx}" cy="{cy}" r="{r1:.2f}" fill="none" stroke="{primary}" stroke-width="10"/>',
        f'<circle cx="{cx + (r1 - r2):.2f}" cy="{cy}" r="{r2:.2f}" fill="{accent}" fill-opacity="0.82"/>',
        f'<circle cx="{cx + (r1 - r2) - (r2 - r3):.2f}" cy="{cy}" r="{r3:.2f}" fill="#FFFFFF"/>',
    ])


def _isometric_group(primary, accent, light):
    cx, cy, s = 200.0, 165.0, 74.0
    dx = s * math.cos(math.radians(30))
    dy = s * math.sin(math.radians(30))
    top = f"{cx},{cy - s} {cx + dx:.2f},{cy - dy:.2f} {cx},{cy} {cx - dx:.2f},{cy - dy:.2f}"
    left = f"{cx - dx:.2f},{cy - dy:.2f} {cx},{cy} {cx},{cy + s} {cx - dx:.2f},{cy + dy:.2f}"
    right = f"{cx + dx:.2f},{cy - dy:.2f} {cx + dx:.2f},{cy + dy:.2f} {cx},{cy + s} {cx},{cy}"
    return "\n  ".join([
        f'<polygon points="{top}" fill="{light}"/>',
        f'<polygon points="{left}" fill="{primary}"/>',
        f'<polygon points="{right}" fill="{accent}"/>',
        f'<polygon points="{cx},{cy - 26} {cx + 22.5},{cy - 13} {cx},{cy} {cx - 22.5},{cy - 13}" fill="#FFFFFF"/>',
    ])


def generate_logo_svg(brand_name, mode, output_path, primary="#0F172A", accent="#2563EB", light="#93C5FD"):
    mark = _golden_ratio_group(primary, accent) if mode == "golden_ratio" else _isometric_group(primary, accent, light)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="400" height="400" role="img" aria-label="{brand_name} logo">
  <rect width="400" height="400" fill="#FFFFFF"/>
  {mark}
  <text x="200" y="318" text-anchor="middle" font-family="Arial, Helvetica, sans-serif"
        font-size="30" font-weight="700" letter-spacing="8" fill="{primary}">{brand_name.upper()}</text>
</svg>
"""
    out = Path(output_path)
    out.write_text(svg, encoding="utf-8")
    return out


if __name__ == "__main__":
    folder = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    for style in ("golden_ratio", "isometric"):
        print(generate_logo_svg("KIRI", style, folder / f"logo_{style}.svg"))
