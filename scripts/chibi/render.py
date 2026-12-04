"""SVG → PNG via cairosvg.

On macOS with Homebrew cairo, cairocffi cannot find libcairo unless
DYLD_FALLBACK_LIBRARY_PATH is set before the process starts, so we re-exec once.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

_LIB_DIRS = "/opt/homebrew/lib:/usr/local/lib"


def _cairosvg():
    try:
        import cairosvg  # noqa: PLC0415
        return cairosvg
    except ImportError as exc:
        raise SystemExit("Thiếu cairosvg: chạy `python3 -m pip install cairosvg` "
                         "(macOS cần thêm `brew install cairo`).") from exc
    except OSError:
        if os.environ.get("_CHIBI_REEXEC"):
            raise SystemExit("Không tải được thư viện cairo. Cài: `brew install cairo`.")
        env = dict(os.environ, DYLD_FALLBACK_LIBRARY_PATH=_LIB_DIRS, _CHIBI_REEXEC="1")
        os.execve(sys.executable, [sys.executable, *sys.argv], env)


def ensure_ready() -> None:
    """Call at the top of every CLI, before any work, so a re-exec loses nothing."""
    _cairosvg()


def svg_to_png(svg: str, out: Path | str, width: int | None = None,
               height: int | None = None) -> Path:
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    _cairosvg().svg2png(bytestring=svg.encode("utf-8"), write_to=str(out),
                        output_width=width, output_height=height)
    return out
