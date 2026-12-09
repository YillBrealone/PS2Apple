"""Generate a compact, title-specific PS2 cover-style icon without external assets."""
from __future__ import annotations

import hashlib
import struct
import textwrap
import unicodedata
import zlib
from pathlib import Path

WIDTH = HEIGHT = 1024
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01111", "10000", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "J": ("00111", "00010", "00010", "00010", "10010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11110", "00001", "00001", "00110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "10000", "11110", "00001", "00001", "11110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    ":": ("00000", "00100", "00100", "00000", "00100", "00100", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "00100", "00100"),
    "'": ("00100", "00100", "00010", "00000", "00000", "00000", "00000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
}


def _chunk(kind: bytes, payload: bytes) -> bytes:
    body = kind + payload
    return struct.pack(">I", len(payload)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)


def _draw_text(pixels: bytearray, text: str, x: int, y: int, scale: int, color: tuple[int, int, int]) -> None:
    cursor = x
    for char in text:
        glyph = FONT.get(char, FONT.get(" "))
        if glyph:
            for row, bits in enumerate(glyph):
                for column, bit in enumerate(bits):
                    if bit == "1":
                        left = cursor + column * scale
                        top = y + row * scale
                        if left >= WIDTH or top >= HEIGHT:
                            continue
                        width = min(scale, WIDTH - left)
                        for py in range(max(0, top), min(top + scale, HEIGHT)):
                            start = (py * WIDTH + left) * 3
                            pixels[start:start + width * 3] = bytes(color) * width
        cursor += 6 * scale


def _normalise(text: str) -> str:
    text = text.replace("’", "'").replace("‘", "'").replace("–", "-").replace("—", "-")
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii").upper()


def make_game_art(title: str, region: str, serial: str, target: Path) -> None:
    """Write a deterministic 1024px RGB title card/icon for an app bundle."""
    identity = f"{serial}\0{title}".encode("utf-8")
    digest = hashlib.sha256(identity).digest()
    accent = (70 + digest[0] % 100, 100 + digest[1] % 110, 130 + digest[2] % 115)
    dark = (8 + digest[3] % 14, 13 + digest[4] % 18, 28 + digest[5] % 26)
    pixels = bytearray(WIDTH * HEIGHT * 3)

    # Midnight gradient with restrained diagonal light to make title cards distinct.
    for y in range(HEIGHT):
        t = y / (HEIGHT - 1)
        for x in range(WIDTH):
            diagonal = max(0.0, 1.0 - abs((x - 220) - y * 0.58) / 360.0) * 0.12
            offset = (y * WIDTH + x) * 3
            for channel in range(3):
                value = int(dark[channel] * (1.0 - t * 0.45) + accent[channel] * t * 0.12)
                pixels[offset + channel] = min(255, int(value + accent[channel] * diagonal))

    # Stylised optical disc / orbit motif, rendered as crisp concentric rings.
    cx, cy = 760, 304
    for y in range(max(0, cy - 300), min(HEIGHT, cy + 301)):
        dy = y - cy
        for x in range(max(0, cx - 300), min(WIDTH, cx + 301)):
            dx = x - cx
            d2 = dx * dx + dy * dy
            if d2 > 300 * 300:
                continue
            radius = int(d2 ** 0.5)
            if 276 <= radius <= 286 or 242 <= radius <= 246 or 178 <= radius <= 182:
                shade = tuple(min(255, c + 50) for c in accent)
            elif 44 <= radius <= 45:
                shade = (220, 235, 255)
            elif radius < 276:
                shade = tuple(min(255, c + 16) for c in dark)
            else:
                continue
            offset = (y * WIDTH + x) * 3
            pixels[offset:offset + 3] = bytes(shade)

    # Subtle frame and a compact PS2 label.
    for y in range(44, 980):
        for x in (44, 45, 978, 979):
            offset = (y * WIDTH + x) * 3
            pixels[offset:offset + 3] = bytes(accent)
    for x in range(44, 980):
        for y in (44, 45, 978, 979):
            offset = (y * WIDTH + x) * 3
            pixels[offset:offset + 3] = bytes(accent)
    label = "PS2 GAME"
    scale = 10
    _draw_text(pixels, label, (WIDTH - len(label) * 6 * scale + scale) // 2, 104, scale, (234, 242, 255))

    title_text = _normalise(title) or _normalise(serial) or "PS2 GAME"
    lines = textwrap.wrap(title_text, width=13, break_long_words=True, break_on_hyphens=False) or [title_text]
    scale = 11 if len(lines) <= 4 else 9
    line_height = 8 * scale
    group_height = len(lines) * line_height
    y = 540 + max(0, (380 - group_height) // 2)
    for line in lines[:6]:
        width = max(0, len(line) * 6 * scale - scale)
        _draw_text(pixels, line, max(54, (WIDTH - width) // 2), y, scale, (249, 250, 255))
        y += line_height

    detail = _normalise(f"{region}  {serial}").strip()[:26]
    detail_scale = 5
    detail_width = max(0, len(detail) * 6 * detail_scale - detail_scale)
    _draw_text(pixels, detail, max(54, (WIDTH - detail_width) // 2), 914, detail_scale, (190, 204, 229))

    scanlines = b"".join(b"\0" + pixels[y * WIDTH * 3:(y + 1) * WIDTH * 3] for y in range(HEIGHT))
    png = (b"\x89PNG\r\n\x1a\n"
           + _chunk(b"IHDR", struct.pack(">2I5B", WIDTH, HEIGHT, 8, 2, 0, 0, 0))
           + _chunk(b"IDAT", zlib.compress(scanlines, 6))
           + _chunk(b"IEND", b""))
    target.write_bytes(png)
