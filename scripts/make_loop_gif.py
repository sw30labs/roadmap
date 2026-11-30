#!/usr/bin/env python3
"""Regenerate the idea-capture loop diagram.

The orbit follows the SW30 research-landscape GIF: a fixed oblique camera,
one full turn, pill labels that stay upright, on the same dark field
(#0c1320) with the same series colors.

    pip install pillow
    python scripts/make_loop_gif.py

Writes docs/idea-loop.gif and docs/idea-loop.svg.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"

# Logical canvas. Frames are drawn at SUPERSAMPLE and scaled down so the
# GIF edges stay soft, the way the landscape orbit does.
WIDTH = 900
HEIGHT = 480
SUPERSAMPLE = 2
FRAMES = 48
DURATION_MS = 160  # centiseconds in the file; 48 × 160 ms is one slow turn

BG = (12, 19, 32)  # #0c1320
FG = (226, 234, 244)  # #e2eaf4
MUTED = (180, 194, 213)  # #b4c2d5
RING = (74, 92, 117)  # #4a5c75
PILL = (21, 34, 53)  # #152235
PILL_BORDER = (74, 92, 117)  # #4a5c75
CYAN = (101, 216, 239)  # #65d8ef
GOLD = (245, 199, 119)  # #f5c777
PURPLE = (211, 164, 255)  # #d3a4ff

# Story order. The last stage joins back to the first.
STAGES = (
    ("Commute conversation", CYAN),
    ("Idea / hypothesis", GOLD),
    ("Captured here", PURPLE),
    ("Prioritized", CYAN),
    ("Researched", GOLD),
    ("Open-sourced", PURPLE),
    ("Contributed to by others", CYAN),
)

TITLE = "Idea-capture loop"
SUBTITLE = "Slow orbit · conversation to contribution, and back around"
FOOTER = "The insight is the artifact"

# Ellipse of the loop, in logical pixels. The two longest labels are neighbors
# (the loop closes from "contributed" back to "commute"), so the radius has to
# keep that pair apart at the top of the ellipse, where the gap is horizontal.
CENTER = (450, 278)
RADIUS_X = 262
RADIUS_Y = 108

FONT_CANDIDATES = (
    (
        "/usr/share/fonts/truetype/macos/Inter-Regular.ttf",
        "/usr/share/fonts/truetype/macos/Inter-SemiBold.ttf",
    ),
    (
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ),
    (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ),
)


def load_fonts(scale: int) -> dict[str, ImageFont.FreeTypeFont]:
    regular, bold = None, None
    for regular_path, bold_path in FONT_CANDIDATES:
        if Path(regular_path).is_file() and Path(bold_path).is_file():
            regular, bold = regular_path, bold_path
            break
    if regular is None:
        sys.exit("No sans font found. Install Inter, Liberation Sans, or DejaVu.")
    return {
        "title": ImageFont.truetype(bold, 22 * scale),
        "sub": ImageFont.truetype(regular, 14 * scale),
        "pill": ImageFont.truetype(regular, 14 * scale),
        "footer": ImageFont.truetype(regular, 13 * scale),
    }


def hex_color(rgb: tuple[int, int, int]) -> str:
    return "#{:02x}{:02x}{:02x}".format(*rgb)


def text_size(font: ImageFont.FreeTypeFont, text: str) -> tuple[float, float]:
    box = font.getbbox(text)
    return box[2] - box[0], box[3] - box[1]


def pill_metrics(font: ImageFont.FreeTypeFont, text: str, scale: int) -> tuple[float, float, float]:
    tw, th = text_size(font, text)
    dot = 8 * scale
    pad_x = 11 * scale
    pad_y = 6 * scale
    gap = 7 * scale
    return pad_x + dot + gap + tw + pad_x, max(th, dot) + pad_y * 2, tw


def node_xy(index: int, turn: float) -> tuple[float, float]:
    """Screen position. turn=0 puts stage 0 at the top; increasing turn is clockwise."""
    phi = -math.pi / 2 + turn + index * (2 * math.pi / len(STAGES))
    x = CENTER[0] + RADIUS_X * math.cos(phi)
    y = CENTER[1] + RADIUS_Y * math.sin(phi)
    return x, y


def layout(scale: int, fonts: dict[str, ImageFont.FreeTypeFont], turn: float) -> dict:
    pills = []
    for index, (label, color) in enumerate(STAGES):
        cx, cy = node_xy(index, turn)
        pw, ph, tw = pill_metrics(fonts["pill"], label, scale)
        sx, sy = cx * scale, cy * scale
        box = (sx - pw / 2, sy - ph / 2, sx + pw / 2, sy + ph / 2)
        pills.append(
            {
                "label": label,
                "color": color,
                "box": box,
                "center": (sx, sy),
                "text_width": tw,
            }
        )

    arrows = []
    for index in range(len(STAGES)):
        tip = arrow_tip(index, turn, pills, scale)
        if tip is None:
            continue
        arrows.append(tip)
    return {"pills": pills, "arrows": arrows, "scale": scale}


def point_in_box(px: float, py: float, box: tuple[float, float, float, float], pad: float) -> bool:
    x0, y0, x1, y1 = box
    return (x0 - pad) <= px <= (x1 + pad) and (y0 - pad) <= py <= (y1 + pad)


def arrow_tip(index: int, turn: float, pills: list[dict], scale: int) -> dict | None:
    """A chevron in the gap ahead of this stage, pointing clockwise."""
    n = len(STAGES)
    # Sample the arc from this node toward the next and keep the point that
    # sits in the open gap, nearest the destination pill.
    best = None
    for step in range(12, 2, -1):
        t = step / 14
        phi = -math.pi / 2 + turn + (index + t) * (2 * math.pi / n)
        px = (CENTER[0] + RADIUS_X * math.cos(phi)) * scale
        py = (CENTER[1] + RADIUS_Y * math.sin(phi)) * scale
        blocked = any(point_in_box(px, py, pill["box"], 3 * scale) for pill in pills)
        if blocked:
            continue
        tangent = (-RADIUS_X * math.sin(phi), RADIUS_Y * math.cos(phi))
        best = {"at": (px, py), "tangent": tangent, "color": STAGES[index][1]}
        break
    return best


def boxes_overlap(a: tuple[float, float, float, float], b: tuple[float, float, float, float], gap: float) -> bool:
    return not (a[2] + gap < b[0] or b[2] + gap < a[0] or a[3] + gap < b[1] or b[3] + gap < a[1])


def layout_problems(geom: dict, scale: int) -> list[str]:
    problems = []
    width, height = WIDTH * scale, HEIGHT * scale
    margin = 8 * scale
    boxes = [pill["box"] for pill in geom["pills"]]
    for i, box in enumerate(boxes):
        if box[0] < margin or box[1] < 78 * scale or box[2] > width - margin or box[3] > height - 28 * scale:
            problems.append(f"stage {i} clipped {tuple(round(v) for v in box)}")
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            if boxes_overlap(boxes[i], boxes[j], 4 * scale):
                problems.append(f"stages {i} and {j} overlap")
    return problems


def draw_frame(geom: dict, fonts: dict[str, ImageFont.FreeTypeFont], scale: int) -> Image.Image:
    image = Image.new("RGB", (WIDTH * scale, HEIGHT * scale), BG)
    draw = ImageDraw.Draw(image)
    cx, cy = CENTER[0] * scale, CENTER[1] * scale
    rx, ry = RADIUS_X * scale, RADIUS_Y * scale
    draw.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=RING, width=max(2, 2 * scale // 2))

    for arrow in geom["arrows"]:
        draw_arrow(draw, arrow["at"], arrow["tangent"], 11 * scale, arrow["color"])

    for pill in geom["pills"]:
        draw_pill(draw, pill, fonts["pill"], scale)

    draw.text((36 * scale, 28 * scale), TITLE, font=fonts["title"], fill=FG)
    draw.text((36 * scale, 56 * scale), SUBTITLE, font=fonts["sub"], fill=MUTED)
    draw.text((36 * scale, HEIGHT * scale - 32 * scale), FOOTER, font=fonts["footer"], fill=MUTED)
    return image


def draw_arrow(
    draw: ImageDraw.ImageDraw,
    tip: tuple[float, float],
    tangent: tuple[float, float],
    size: float,
    color: tuple[int, int, int],
) -> None:
    length = math.hypot(*tangent) or 1
    ux, uy = tangent[0] / length, tangent[1] / length
    px, py = -uy, ux
    back = size
    wing = size * 0.48
    p1 = (tip[0] - ux * back + px * wing, tip[1] - uy * back + py * wing)
    p2 = (tip[0] - ux * back - px * wing, tip[1] - uy * back - py * wing)
    draw.polygon((tip, p1, p2), fill=color)


def draw_pill(draw: ImageDraw.ImageDraw, pill: dict, font: ImageFont.FreeTypeFont, scale: int) -> None:
    x0, y0, x1, y1 = pill["box"]
    radius = (y1 - y0) / 2
    draw.rounded_rectangle((x0, y0, x1, y1), radius=radius, fill=PILL, outline=PILL_BORDER, width=max(1, scale))
    dot_r = 4 * scale
    dot_cx = x0 + 11 * scale + dot_r
    dot_cy = (y0 + y1) / 2
    draw.ellipse((dot_cx - dot_r, dot_cy - dot_r, dot_cx + dot_r, dot_cy + dot_r), fill=pill["color"])
    text_x = dot_cx + dot_r + 7 * scale
    # Anchor on the visual center of the remaining text box.
    text_y = dot_cy
    draw.text((text_x, text_y), pill["label"], font=font, fill=FG, anchor="lm")


def render_gif_frame(turn: float, fonts_2x: dict[str, ImageFont.FreeTypeFont]) -> Image.Image:
    geom = layout(SUPERSAMPLE, fonts_2x, turn)
    frame = draw_frame(geom, fonts_2x, SUPERSAMPLE)
    return frame.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)


def mix(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(round(a[i] * (1 - t) + b[i] * t) for i in range(3))


def fixed_palette() -> Image.Image:
    """Palette with the series colors reserved.

    Adaptive quantization of this drawing drops cyan, gold, and purple:
    the field is almost all #0c1320, so the small dots lose the split.
    """
    colors = [BG, FG, MUTED, RING, PILL, PILL_BORDER, CYAN, GOLD, PURPLE]
    for color in (FG, MUTED, RING, PILL_BORDER, CYAN, GOLD, PURPLE):
        for t in (0.33, 0.66):
            colors.append(mix(BG, color, t))
    for t in (0.4, 0.7):
        colors.append(mix(PILL, FG, t))
        colors.append(mix(PILL, MUTED, t))
    flat: list[int] = []
    seen = set()
    for color in colors:
        if color in seen:
            continue
        seen.add(color)
        flat.extend(color)
    palette = Image.new("P", (1, 1))
    palette.putpalette(flat + [0] * (768 - len(flat)))
    return palette


def write_gif(frames: list[Image.Image], path: Path) -> None:
    palette = fixed_palette()
    quantized = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]
    quantized[0].save(
        path,
        save_all=True,
        append_images=quantized[1:],
        duration=DURATION_MS,
        loop=0,
        optimize=True,
        disposal=2,
    )


def write_svg(geom: dict, path: Path) -> None:
    scale = geom["scale"]
    width, height = WIDTH * scale, HEIGHT * scale
    cx, cy = CENTER[0] * scale, CENTER[1] * scale
    rx, ry = RADIUS_X * scale, RADIUS_Y * scale
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        "<title>Idea-capture loop</title>",
        "<desc>Commute conversation, idea, capture, priority, research, open source, contribution, and back around.</desc>",
        f'<rect width="{width}" height="{height}" fill="{hex_color(BG)}"/>',
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="none" stroke="{hex_color(RING)}" stroke-width="{2 * scale}"/>',
    ]
    for arrow in geom["arrows"]:
        tip = arrow["at"]
        tangent = arrow["tangent"]
        length = math.hypot(*tangent) or 1
        ux, uy = tangent[0] / length, tangent[1] / length
        px, py = -uy, ux
        size = 11 * scale
        wing = size * 0.48
        p1 = (tip[0] - ux * size + px * wing, tip[1] - uy * size + py * wing)
        p2 = (tip[0] - ux * size - px * wing, tip[1] - uy * size - py * wing)
        points = " ".join(f"{x:.1f},{y:.1f}" for x, y in (tip, p1, p2))
        parts.append(f'<polygon points="{points}" fill="{hex_color(arrow["color"])}"/>')
    for pill in geom["pills"]:
        x0, y0, x1, y1 = pill["box"]
        pw, ph = x1 - x0, y1 - y0
        parts.append(
            f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{pw:.1f}" height="{ph:.1f}" rx="{ph / 2:.1f}" '
            f'fill="{hex_color(PILL)}" stroke="{hex_color(PILL_BORDER)}" stroke-width="{scale}"/>'
        )
        dot_r = 4 * scale
        dot_cx = x0 + 11 * scale + dot_r
        dot_cy = (y0 + y1) / 2
        parts.append(f'<circle cx="{dot_cx:.1f}" cy="{dot_cy:.1f}" r="{dot_r}" fill="{hex_color(pill["color"])}"/>')
        text_x = dot_cx + dot_r + 7 * scale
        # textLength keeps the label inside the pill when the viewer font is not Inter.
        parts.append(
            f'<text x="{text_x:.1f}" y="{dot_cy:.1f}" fill="{hex_color(FG)}" '
            f'font-family="Inter, ui-sans-serif, system-ui, sans-serif" font-size="{14 * scale}" '
            f'dominant-baseline="central" textLength="{pill["text_width"]:.1f}" '
            f'lengthAdjust="spacingAndGlyphs">{escape(pill["label"])}</text>'
        )
    parts.append(
        f'<text x="{36 * scale}" y="{46 * scale}" fill="{hex_color(FG)}" '
        f'font-family="Inter, ui-sans-serif, system-ui, sans-serif" font-size="{22 * scale}" '
        f'font-weight="600">{escape(TITLE)}</text>'
    )
    parts.append(
        f'<text x="{36 * scale}" y="{74 * scale}" fill="{hex_color(MUTED)}" '
        f'font-family="Inter, ui-sans-serif, system-ui, sans-serif" font-size="{14 * scale}">'
        f"{escape(SUBTITLE)}</text>"
    )
    parts.append(
        f'<text x="{36 * scale}" y="{height - 22 * scale}" fill="{hex_color(MUTED)}" '
        f'font-family="Inter, ui-sans-serif, system-ui, sans-serif" font-size="{13 * scale}">'
        f"{escape(FOOTER)}</text>"
    )
    parts.append("</svg>")
    path.write_text("\n".join(parts) + "\n", encoding="utf-8")


def escape(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def closest_channel_distance(image: Image.Image, target: tuple[int, int, int]) -> int:
    pixels = image.load()
    best = 255 * 3
    for y in range(image.height):
        for x in range(image.width):
            red, green, blue = pixels[x, y]
            dist = abs(red - target[0]) + abs(green - target[1]) + abs(blue - target[2])
            if dist < best:
                best = dist
                if best <= 12:
                    return best
    return best


def mean_abs_diff(a: Image.Image, b: Image.Image) -> float:
    left = a.resize((90, 48), Image.Resampling.BOX).convert("RGB").tobytes()
    right = b.resize((90, 48), Image.Resampling.BOX).convert("RGB").tobytes()
    total = sum(abs(p - q) for p, q in zip(left, right))
    return total / len(left)


def main() -> None:
    fonts = {scale: load_fonts(scale) for scale in (1, SUPERSAMPLE)}
    # Reject a layout that clips or collides on any frame of the turn.
    worst: list[str] = []
    for index in range(FRAMES):
        turn = 2 * math.pi * index / FRAMES
        problems = layout_problems(layout(1, fonts[1], turn), 1)
        if len(problems) > len(worst):
            worst = problems
    if worst:
        sys.exit("Layout collides or clips:\n  " + "\n  ".join(worst))

    frames = [render_gif_frame(2 * math.pi * i / FRAMES, fonts[SUPERSAMPLE]) for i in range(FRAMES)]
    # The step across the loop point should match a normal step.
    step = mean_abs_diff(frames[0], frames[1])
    seam = mean_abs_diff(frames[-1], frames[0])
    if step == 0 or not (0.75 <= seam / step <= 1.25):
        sys.exit(f"Loop is not even: step {step:.3f}, seam {seam:.3f}")

    gif_path = DOCS / "idea-loop.gif"
    svg_path = DOCS / "idea-loop.svg"
    write_gif(frames, gif_path)
    # Static diagram: stage 0 just left of the top, where the loop reads clockwise.
    write_svg(layout(SUPERSAMPLE, fonts[SUPERSAMPLE], -0.55), svg_path)

    with Image.open(gif_path) as saved:
        saved.seek(0)
        frame_count = saved.n_frames
        duration = saved.info.get("duration")
        loop = saved.info.get("loop")
        decoded = saved.convert("RGB")
    size = gif_path.stat().st_size
    if frame_count != FRAMES or duration != DURATION_MS or loop != 0:
        sys.exit(f"Unexpected GIF metadata: frames={frame_count} duration={duration} loop={loop}")
    if size > 2_500_000:
        sys.exit(f"GIF is {size} bytes, over the 2.5 MB ceiling")
    for name, color in ("cyan", CYAN), ("gold", GOLD), ("purple", PURPLE):
        distance = closest_channel_distance(decoded, color)
        if distance > 24:
            sys.exit(f"GIF dropped the {name} series color (distance {distance})")
    print(f"{gif_path.relative_to(ROOT)}: {size} bytes, {frame_count} frames, {duration} ms, loop={loop}")
    print(f"{svg_path.relative_to(ROOT)}: {svg_path.stat().st_size} bytes")
    print(f"motion step {step:.3f}, loop seam {seam:.3f}")


if __name__ == "__main__":
    main()
