#!/usr/bin/env python3
"""Export characters: one expression sheet per character + a cast line-up.

    python3 xuat_nhan_vat.py --out OUT_DIR            # whole cast
    python3 xuat_nhan_vat.py --out OUT_DIR thor loki  # some characters

Runs the self-checks in chibi/kiem_tra.py first and stops on any failure.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from chibi.render import ensure_ready, svg_to_png  # noqa: E402

ensure_ready()

from PIL import Image, ImageDraw, ImageFont  # noqa: E402

from chibi import style as S  # noqa: E402
from chibi.cast import CAST  # noqa: E402
from chibi.character import Pose, portrait_svg  # noqa: E402
from chibi.kiem_tra import check_looks  # noqa: E402

CELL = 320
LABEL_H = 54


def _font(size: int) -> ImageFont.ImageFont:
    for f in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf",
              "/System/Library/Fonts/Helvetica.ttc",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def _cell(look_key: str, expr: str, tmp: Path) -> Image.Image:
    look = CAST[look_key]
    svg = portrait_svg(look, Pose(expr=expr), CELL, uid=f"{look_key}-{expr}")
    return Image.open(svg_to_png(svg, tmp / f"{look_key}_{expr}.png")).convert("RGBA")


def expression_sheet(key: str, out: Path, tmp: Path) -> Path:
    look = CAST[key]
    exprs = S.EXPRESSIONS if look.humanoid else ("binh_thuong",)
    sheet = Image.new("RGB", (CELL * len(exprs), CELL + LABEL_H * 2), S.PAPER)
    draw = ImageDraw.Draw(sheet)
    draw.text((20, 12), look.name, fill=S.INK, font=_font(30))
    for i, e in enumerate(exprs):
        im = _cell(key, e, tmp)
        sheet.paste(im, (i * CELL, LABEL_H), im)
        label = S.EXPRESSION_LABELS[e]
        w = draw.textlength(label, font=_font(24))
        draw.text((i * CELL + (CELL - w) / 2, CELL + LABEL_H + 8), label, fill="#55525c",
                  font=_font(24))
    path = out / f"bieu-cam_{key}.png"
    sheet.save(path)
    return path


def lineup(keys: list[str], out: Path, tmp: Path) -> Path:
    sheet = Image.new("RGB", (CELL * len(keys), CELL + LABEL_H), S.PAPER)
    draw = ImageDraw.Draw(sheet)
    for i, k in enumerate(keys):
        im = _cell(k, "binh_thuong", tmp)
        sheet.paste(im, (i * CELL, 0), im)
        name = CAST[k].name
        w = draw.textlength(name, font=_font(24))
        draw.text((i * CELL + (CELL - w) / 2, CELL + 6), name, fill=S.INK, font=_font(24))
    path = out / "dan-nhan-vat.png"
    sheet.save(path)
    return path


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("keys", nargs="*", help=f"character keys (default: all of {list(CAST)})")
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    keys = args.keys or list(CAST)
    unknown = [k for k in keys if k not in CAST]
    if unknown:
        print(f"Không có nhân vật: {unknown}. Có sẵn: {list(CAST)}", file=sys.stderr)
        return 2

    problems = check_looks([CAST[k] for k in keys])
    if problems:
        print("Kiểm tra thất bại:\n- " + "\n- ".join(problems), file=sys.stderr)
        return 1

    args.out.mkdir(parents=True, exist_ok=True)
    tmp = args.out / ".cells"
    tmp.mkdir(exist_ok=True)
    for k in keys:
        print("bảng biểu cảm:", expression_sheet(k, args.out, tmp))
    print("dàn nhân vật:", lineup(keys, args.out, tmp))
    return 0


if __name__ == "__main__":
    sys.exit(main())
