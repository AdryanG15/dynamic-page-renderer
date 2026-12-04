"""Render the real demo transcript + a real UI screenshot into a short MP4.

Inputs:
    docs/demo_transcript.txt  captured from NO_COLOR=1 ./scripts/demo.sh
    docs/ui.png               captured from the running app with headless Chrome

Usage:
    .venv-demo/bin/python scripts/render_demo_video.py
"""

from __future__ import annotations

import argparse
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

import imageio.v2 as imageio
import numpy as np
from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1280, 720
FPS = 15
TITLE_SECONDS = 5.0
BROWSER_SECONDS = 9.0
TERMINAL_SECONDS = 5.4
SUMMARY_SECONDS = 8.5
FADE_SECONDS = 0.3

BG = (11, 15, 22)
PANEL = (13, 17, 23)
TITLEBAR = (22, 27, 34)
BORDER = (48, 54, 61)
TEXT = (201, 209, 217)
MUTED = (139, 148, 158)
ACCENT = (88, 166, 255)
CYAN = (86, 212, 221)
GREEN = (126, 231, 135)
YELLOW = (227, 179, 65)
ORANGE = (255, 166, 87)
RED = (255, 123, 114)
PURPLE = (210, 168, 255)

SANS_CANDIDATES = [
    "/System/Library/Fonts/SFNS.ttf",
    "/Library/Fonts/Arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]
MONO_CANDIDATES = [
    "/System/Library/Fonts/SFNSMono.ttf",
    "/Library/Fonts/Menlo.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
]

ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")
SECTION_RE = re.compile(r"^==\s+(.*?)\s+==$")
WRAP_TOKEN_RE = re.compile(r"\S+\s*")


@dataclass
class Page:
    kind: str  # "title" | "browser" | "terminal" | "summary"
    title: str = ""
    lines: Optional[List[str]] = None
    chapter: int = 0


def load_font(candidates: List[str], size: int) -> ImageFont.FreeTypeFont:
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def strip_ansi(text: str) -> str:
    return ANSI_RE.sub("", text)


def wrap_line(text: str, font: ImageFont.FreeTypeFont, max_width: float) -> List[str]:
    if not text:
        return [""]

    stripped = text.lstrip(" ")
    indent = text[: len(text) - len(stripped)]
    prefix = indent if len(indent) <= 12 else ""

    def split_long(token: str) -> List[str]:
        pieces: List[str] = []
        current = "  "
        for char in token:
            if current.strip() and font.getlength(current + char) > max_width:
                pieces.append(current.rstrip())
                current = "  " + char
            else:
                current += char
        if current.strip():
            pieces.append(current.rstrip())
        return pieces

    lines: List[str] = []
    current = prefix
    for token in WRAP_TOKEN_RE.findall(stripped):
        if font.getlength(token.rstrip()) > max_width:
            if current.strip():
                lines.append(current.rstrip())
            pieces = split_long(token.strip())
            lines.extend(pieces[:-1])
            current = pieces[-1] if pieces else ""
            continue

        candidate = current + token
        if font.getlength(candidate.rstrip()) > max_width and current.strip():
            lines.append(current.rstrip())
            current = "  " + token.lstrip()
        else:
            current = candidate

    if current.strip() or not lines:
        lines.append(current.rstrip())
    return lines


def parse_sections(transcript: str) -> List[tuple[str, List[str]]]:
    sections: List[tuple[str, List[str]]] = []
    title = "Environment"
    body: List[str] = []

    for raw in transcript.splitlines():
        line = strip_ansi(raw).rstrip()
        match = SECTION_RE.match(line)
        if match:
            if body and any(item.strip() for item in body):
                sections.append((title, body))
            title = match.group(1)
            body = []
        else:
            body.append(line)

    if body and any(item.strip() for item in body):
        sections.append((title, body))

    cleaned: List[tuple[str, List[str]]] = []
    for name, lines in sections:
        while lines and not lines[0].strip():
            lines.pop(0)
        while lines and not lines[-1].strip():
            lines.pop()
        if lines:
            cleaned.append((name, lines))
    return cleaned


def build_pages(transcript: str) -> List[Page]:
    body_font = load_font(MONO_CANDIDATES, 13)
    content_width = WIDTH - 128
    max_lines = 25

    pages: List[Page] = [Page(kind="title"), Page(kind="browser")]
    chapter = 0

    for name, lines in parse_sections(transcript):
        if name.lower().startswith("demo complete"):
            continue
        chapter += 1
        wrapped: List[str] = []
        for line in lines:
            wrapped.extend(wrap_line(line, body_font, content_width))

        chunks = [wrapped[i : i + max_lines] for i in range(0, len(wrapped), max_lines)]
        for index, chunk in enumerate(chunks):
            suffix = " (cont.)" if index > 0 else ""
            pages.append(
                Page(
                    kind="terminal",
                    title=f"{name}{suffix}",
                    lines=chunk,
                    chapter=chapter,
                )
            )

    pages.append(Page(kind="summary"))
    return pages


def draw_background(draw: ImageDraw.ImageDraw) -> None:
    draw.rectangle([0, 0, WIDTH, HEIGHT], fill=BG)
    for x in range(0, WIDTH, 40):
        draw.line([(x, 0), (x, HEIGHT)], fill=(16, 21, 30), width=1)
    for y in range(0, HEIGHT, 40):
        draw.line([(0, y), (WIDTH, y)], fill=(16, 21, 30), width=1)


def draw_chip(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    label: str,
    color: tuple[int, int, int],
    font: ImageFont.FreeTypeFont,
) -> int:
    width = int(font.getlength(label) + 34)
    draw.rounded_rectangle(
        [x, y, x + width, y + 30], radius=15, fill=(20, 26, 36), outline=color, width=1
    )
    draw.ellipse([x + 12, y + 11, x + 20, y + 19], fill=color)
    draw.text((x + 28, y + 6), label, font=font, fill=(220, 228, 236))
    return width


def render_title() -> Image.Image:
    image = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(image)
    draw_background(draw)

    draw.ellipse([-180, -240, 440, 380], fill=(13, 30, 48))
    draw.ellipse([880, 500, 1480, 1100], fill=(15, 27, 39))

    draw.line([(88, 118), (188, 118)], fill=CYAN, width=4)
    draw.text(
        (88, 146),
        "DYNAMIC PAGE RENDERER",
        font=load_font(SANS_CANDIDATES, 17),
        fill=ACCENT,
    )

    headline = load_font(SANS_CANDIDATES, 58)
    draw.text((86, 190), "CMS content in.", font=headline, fill=(240, 246, 252))
    draw.text((86, 258), "Components out.", font=headline, fill=(240, 246, 252))

    draw.text(
        (88, 352),
        "A tiny page builder that renders JSON blocks through a component registry",
        font=load_font(SANS_CANDIDATES, 19),
        fill=(174, 186, 200),
    )
    draw.text(
        (88, 382),
        "and safely ignores component types it does not know.",
        font=load_font(SANS_CANDIDATES, 19),
        fill=(174, 186, 200),
    )

    chip_font = load_font(SANS_CANDIDATES, 15)
    x = 88
    for label, color in [
        ("Next.js 16 · App Router", CYAN),
        ("TypeScript", ACCENT),
        ("Vitest 4/4", GREEN),
        ("Docker + CI", PURPLE),
    ]:
        width = draw_chip(draw, x, 444, label, color, chip_font)
        x += width + 12

    draw.text(
        (88, 636),
        "Real local run  ·  real HTTP requests  ·  real headless-Chrome screenshot",
        font=load_font(MONO_CANDIDATES, 12),
        fill=MUTED,
    )
    draw.text(
        (WIDTH - 88 - load_font(MONO_CANDIDATES, 12).getlength("github.com/AdryanG15/dynamic-page-renderer"), 636),
        "github.com/AdryanG15/dynamic-page-renderer",
        font=load_font(MONO_CANDIDATES, 12),
        fill=MUTED,
    )
    return image


def load_ui_screenshot(path: Path) -> Image.Image:
    image = Image.open(path).convert("RGB")
    array = np.asarray(image).astype(int)
    background = array[4, 4]
    changed = np.any(np.abs(array - background) > 6, axis=2)
    rows = np.where(changed.any(axis=1))[0]
    if len(rows):
        top = max(0, int(rows[0]) - 24)
        bottom = min(image.height, int(rows[-1]) + 24)
        image = image.crop((0, top, image.width, bottom))
    return image


def render_browser_page(ui: Optional[Image.Image]) -> Image.Image:
    image = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(image)
    draw_background(draw)

    mono_small = load_font(MONO_CANDIDATES, 12)
    header_font = load_font(MONO_CANDIDATES, 15)

    draw.text((64, 28), "> Live UI  —  rendered by PageBuilder", font=header_font, fill=CYAN)

    left, top, right, bottom = 40, 64, WIDTH - 40, 640
    draw.rounded_rectangle(
        [left, top, right, bottom], radius=14, fill=PANEL, outline=BORDER, width=1
    )
    draw.rounded_rectangle(
        [left, top, right, top + 44], radius=14, fill=TITLEBAR, outline=BORDER, width=1
    )
    draw.rectangle([left, top + 30, right, top + 44], fill=TITLEBAR)

    for index, color in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        draw.ellipse(
            [left + 18 + index * 20, top + 15, left + 30 + index * 20, top + 27],
            fill=color,
        )

    url = "http://localhost:3000"
    url_font = load_font(MONO_CANDIDATES, 12)
    url_width = url_font.getlength(url) + 34
    draw.rounded_rectangle(
        [(WIDTH - url_width) / 2, top + 9, (WIDTH + url_width) / 2, top + 35],
        radius=13,
        fill=(15, 20, 28),
        outline=(45, 53, 64),
        width=1,
    )
    draw.text(
        ((WIDTH - url_font.getlength(url)) / 2, top + 15),
        url,
        font=url_font,
        fill=(190, 200, 214),
    )

    pill = "APP RUNNING"
    pill_font = load_font(MONO_CANDIDATES, 10)
    pill_width = pill_font.getlength(pill) + 22
    draw.rounded_rectangle(
        [right - pill_width - 16, top + 13, right - 16, top + 31],
        radius=9,
        fill=(20, 32, 24),
        outline=(46, 160, 67),
        width=1,
    )
    draw.text(
        (right - pill_width - 5, top + 16),
        pill,
        font=pill_font,
        fill=GREEN,
    )

    content_left = left + 14
    content_top = top + 56
    content_right = right - 14
    content_bottom = bottom - 14
    view_width = content_right - content_left
    view_height = content_bottom - content_top

    if ui is not None:
        scale = view_width / ui.width
        scaled = ui.resize(
            (view_width, max(1, int(ui.height * scale))), Image.Resampling.LANCZOS
        )
        max_pan = max(0, scaled.height - view_height)
        # The pan offset is applied per frame in main(); store it on the image.
        setattr(image, "_browser_scaled", scaled)
        setattr(image, "_browser_box", (content_left, content_top, view_width, view_height))
        setattr(image, "_browser_max_pan", max_pan)
    else:
        draw.text(
            (content_left + 20, content_top + 20),
            "UI screenshot missing: run ./scripts/capture_ui.sh",
            font=load_font(MONO_CANDIDATES, 14),
            fill=ORANGE,
        )
        setattr(image, "_browser_scaled", None)
        setattr(image, "_browser_box", (content_left, content_top, view_width, view_height))
        setattr(image, "_browser_max_pan", 0)

    draw.text(
        (64, 660),
        "data.json also requests a \"slider\" block  →  unknown type skipped (console.warn), page still renders.",
        font=mono_small,
        fill=(160, 172, 188),
    )
    draw.text(
        (WIDTH - 64 - mono_small.getlength("1 CMS payload  ·  2 components"), 660),
        "1 CMS payload  ·  2 components",
        font=mono_small,
        fill=MUTED,
    )
    return image


def line_color(line: str) -> tuple[int, int, int]:
    stripped = line.strip()
    if stripped.startswith("$ "):
        return CYAN
    if "✓" in stripped or "passed" in stripped:
        return GREEN
    if "skipped" in stripped or "unknown component" in stripped:
        return ORANGE
    if "failed" in stripped.lower() or "error" in stripped.lower():
        return RED
    if stripped.startswith(">"):
        return MUTED
    return TEXT


def render_terminal(page: Page, chapter_count: int) -> Image.Image:
    image = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(image)
    draw_background(draw)

    left, top, right, bottom = 40, 28, WIDTH - 40, HEIGHT - 34
    draw.rounded_rectangle(
        [left, top, right, bottom], radius=14, fill=PANEL, outline=BORDER, width=1
    )
    draw.rounded_rectangle(
        [left, top, right, top + 40], radius=14, fill=TITLEBAR, outline=BORDER, width=1
    )
    draw.rectangle([left, top + 26, right, top + 40], fill=TITLEBAR)

    for index, color in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        draw.ellipse(
            [left + 18 + index * 20, top + 13, left + 30 + index * 20, top + 25],
            fill=color,
        )

    title_font = load_font(MONO_CANDIDATES, 12)
    window_title = "dynamic-page-renderer  -  ./scripts/demo.sh"
    draw.text(
        ((WIDTH - title_font.getlength(window_title)) / 2, top + 12),
        window_title,
        font=title_font,
        fill=MUTED,
    )

    header_font = load_font(MONO_CANDIDATES, 15)
    draw.text((64, 82), f"> {page.title}", font=header_font, fill=CYAN)
    draw.line([(64, 108), (WIDTH - 64, 108)], fill=(33, 40, 51), width=1)

    body_font = load_font(MONO_CANDIDATES, 13)
    y = 124
    for line in page.lines or []:
        draw.text((64, y), line, font=body_font, fill=line_color(line))
        y += 19

    footer_font = load_font(MONO_CANDIDATES, 11)
    draw.text(
        (64, HEIGHT - 54),
        "Dynamic Page Renderer  -  real local output",
        font=footer_font,
        fill=MUTED,
    )
    counter = f"{page.chapter}/{chapter_count}"
    draw.text(
        (WIDTH - 64 - footer_font.getlength(counter), HEIGHT - 54),
        counter,
        font=footer_font,
        fill=MUTED,
    )
    return image


def render_summary() -> Image.Image:
    image = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(image)
    draw_background(draw)

    draw.line([(88, 84), (188, 84)], fill=GREEN, width=4)
    draw.text(
        (88, 108),
        "WHAT THE DEMO PROVES",
        font=load_font(SANS_CANDIDATES, 16),
        fill=GREEN,
    )
    draw.text(
        (86, 142),
        "Small surface, safe failure mode",
        font=load_font(SANS_CANDIDATES, 40),
        fill=(240, 246, 252),
    )

    bullets = [
        (
            "CMS-driven rendering",
            "data.json maps each type to Hero or Pricing through a registry.",
            CYAN,
        ),
        (
            "Unknown types fail closed",
            "A slider block is logged and skipped; the rest of the page still renders.",
            ORANGE,
        ),
        (
            "Tests are the gate",
            "4 Vitest + Testing Library tests cover the unknown-type case.",
            GREEN,
        ),
        (
            "Ships in Docker",
            "Multi-stage standalone image, non-root, healthcheck, CI smoke test.",
            PURPLE,
        ),
    ]

    bullet_font = load_font(SANS_CANDIDATES, 18)
    text_font = load_font(SANS_CANDIDATES, 14)
    y = 218
    for headline, detail, color in bullets:
        draw.ellipse([94, y + 6, 106, y + 18], fill=color)
        draw.text((124, y), headline, font=bullet_font, fill=(226, 232, 240))
        draw.text((124, y + 25), detail, font=text_font, fill=(150, 162, 178))
        y += 66

    footer_font = load_font(MONO_CANDIDATES, 12)
    draw.line([(88, 606), (WIDTH - 88, 606)], fill=(33, 40, 51), width=1)
    draw.text(
        (88, 626),
        "4/4 tests  ·  CI Node 22 + 24  ·  Docker smoke test  ·  Next.js 16",
        font=footer_font,
        fill=MUTED,
    )
    draw.text(
        (WIDTH - 88 - footer_font.getlength("github.com/AdryanG15/dynamic-page-renderer"), 626),
        "github.com/AdryanG15/dynamic-page-renderer",
        font=footer_font,
        fill=MUTED,
    )
    return image


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--transcript", default="docs/demo_transcript.txt")
    parser.add_argument("--ui", default="docs/ui.png")
    parser.add_argument("--output", default="docs/demo.mp4")
    args = parser.parse_args()

    transcript = Path(args.transcript).read_text(encoding="utf-8")
    pages = build_pages(transcript)
    chapter_count = max((page.chapter for page in pages), default=0)

    ui_path = Path(args.ui)
    ui = load_ui_screenshot(ui_path) if ui_path.exists() else None
    browser_page = render_browser_page(ui)

    rendered = []
    durations = []
    for page in pages:
        if page.kind == "title":
            rendered.append(render_title())
            durations.append(TITLE_SECONDS)
        elif page.kind == "browser":
            rendered.append(browser_page)
            durations.append(BROWSER_SECONDS)
        elif page.kind == "summary":
            rendered.append(render_summary())
            durations.append(SUMMARY_SECONDS)
        else:
            rendered.append(render_terminal(page, chapter_count))
            durations.append(TERMINAL_SECONDS)

    total_frames = sum(int(duration * FPS) for duration in durations)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)

    writer = imageio.get_writer(
        str(output),
        fps=FPS,
        codec="libx264",
        quality=7,
        macro_block_size=1,
        ffmpeg_params=["-pix_fmt", "yuv420p", "-movflags", "+faststart"],
    )

    frame_index = 0
    try:
        for page_index, (image, duration) in enumerate(zip(rendered, durations)):
            frames = int(duration * FPS)
            for local in range(frames):
                frame = image.copy()
                draw = ImageDraw.Draw(frame)

                if pages[page_index].kind == "browser":
                    scaled = getattr(image, "_browser_scaled", None)
                    box = getattr(image, "_browser_box", None)
                    max_pan = getattr(image, "_browser_max_pan", 0)
                    if scaled is not None and box is not None:
                        progress = local / max(1, frames - 1)
                        eased = progress * progress * (3 - 2 * progress)
                        pan = int(max_pan * eased)
                        crop = scaled.crop(
                            (0, pan, box[2], pan + box[3])
                        )
                        frame.paste(crop, (box[0], box[1]))

                if pages[page_index].kind == "terminal":
                    blink_on = (frame_index // (FPS // 2)) % 2 == 0
                    if blink_on:
                        last_y = 124 + 19 * len(pages[page_index].lines or [])
                        draw.rectangle(
                            [
                                64,
                                min(last_y + 2, HEIGHT - 70),
                                72,
                                min(last_y + 16, HEIGHT - 56),
                            ],
                            fill=CYAN,
                        )

                progress = frame_index / max(1, total_frames - 1)
                draw.rectangle([0, HEIGHT - 6, WIDTH, HEIGHT], fill=(16, 21, 30))
                draw.rectangle(
                    [0, HEIGHT - 6, int(WIDTH * progress), HEIGHT],
                    fill=ACCENT,
                )

                elapsed = local / FPS
                if page_index > 0 and elapsed < FADE_SECONDS:
                    alpha = elapsed / FADE_SECONDS
                    frame = Image.blend(rendered[page_index - 1], frame, alpha)

                writer.append_data(np.asarray(frame))
                frame_index += 1
    finally:
        writer.close()

    size_mb = output.stat().st_size / (1024 * 1024)
    print(
        f"Wrote {output} ({size_mb:.2f} MB, {total_frames / FPS:.1f}s, {total_frames} frames)"
    )


if __name__ == "__main__":
    main()
