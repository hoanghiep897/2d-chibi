#!/usr/bin/env python3
"""Render a scene file to MP4 (with synthesised SFX), or dump stills to inspect.

    python3 dung_canh.py scenes/mau_thor_loki.py --out OUT.mp4
    python3 dung_canh.py scenes/mau_thor_loki.py --stills 2.1,5.4 --out-dir CHECK/
    python3 dung_canh.py scenes/mau_thor_loki.py --hits --out-dir CHECK/   # every impact frame

A scene file defines `build() -> Scene`. Scene checks run before any rendering.
"""

from __future__ import annotations

import argparse
import importlib.util
import multiprocessing as mp
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from chibi.render import ensure_ready, svg_to_png  # noqa: E402

ensure_ready()

from chibi import audio  # noqa: E402
from chibi.kiem_tra import check_looks, check_scene  # noqa: E402
from chibi.scene import Scene, frame_times  # noqa: E402

_SCENE: Scene | None = None


def _init_worker(scene_path: str) -> None:
    """Each worker rebuilds the scene itself. We use 'spawn', never 'fork': forking
    after cairo/CoreText are loaded deadlocks on macOS (so-loi.md #9)."""
    global _SCENE
    _SCENE = load_scene(Path(scene_path))


def load_scene(path: Path) -> Scene:
    spec = importlib.util.spec_from_file_location("chibi_scene", path)
    if spec is None or spec.loader is None:
        raise SystemExit(f"Không đọc được cảnh: {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod   # dataclasses defined in the scene file look their module up here
    spec.loader.exec_module(mod)
    return mod.build()


def _render_one(job: tuple[int, float, str, float]) -> int:
    i, t, out_dir, scale = job
    assert _SCENE is not None
    w, h = int(_SCENE.width * scale), int(_SCENE.height * scale)
    svg_to_png(_SCENE.frame_svg(t), Path(out_dir) / f"{i:05d}.png", w, h)
    return i


def mix_scene(scene: Scene, wav: Path, sfx_dir: Path | None) -> Path:
    return audio.mix([(e.t, e.name) for e in scene.sound_events()], scene.duration, wav, sfx_dir,
                     voices=[(v.t, v.path, v.gain) for v in scene.voices], music=scene.music,
                     score=scene.score)


def remix_audio(scene: Scene, out: Path, sfx_dir: Path | None) -> None:
    """Swap only the soundtrack of an already rendered video (music / voice changes)."""
    if not out.exists():
        raise SystemExit(f"--audio-only cần video đã render sẵn ở {out}")
    tmp = Path(tempfile.mkdtemp(prefix="chibi_audio_"))
    try:
        wav = mix_scene(scene, tmp / "mix.wav", sfx_dir)
        new = tmp / out.name
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-i", str(wav), "-map", "0:v",
                        "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                        str(new)], check=True)
        shutil.move(str(new), str(out))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def render_video(scene: Scene, scene_path: Path, out: Path, workers: int, scale: float,
                 sfx_dir: Path | None) -> None:
    times = frame_times(scene)
    tmp = Path(tempfile.mkdtemp(prefix="chibi_frames_"))
    try:
        t0 = time.time()
        jobs = [(i, t, str(tmp), scale) for i, t in enumerate(times)]
        ctx = mp.get_context("spawn")
        with ctx.Pool(workers, initializer=_init_worker, initargs=(str(scene_path.resolve()),)) as pool:
            for k, _ in enumerate(pool.imap_unordered(_render_one, jobs, chunksize=4)):
                if k % 48 == 0:
                    print(f"  khung {k}/{len(jobs)}", flush=True)
        print(f"  đã vẽ {len(jobs)} khung trong {time.time() - t0:.0f}s")
        wav = mix_scene(scene, tmp / "sfx.wav", sfx_dir)
        out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(scene.fps),
                        "-i", str(tmp / "%05d.png"), "-i", str(wav),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                        "-c:a", "aac", "-b:a", "192k", "-shortest", str(out)], check=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def dump_stills(scene: Scene, times: list[float], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for t in times:
        p = svg_to_png(scene.frame_svg(t), out_dir / f"t{t:06.2f}.png",
                       scene.width // 2, scene.height // 2)
        print("ảnh:", p)


def hit_times(scene: Scene) -> list[float]:
    """Impact frames plus one frame after: where hands vanish under stars (so-loi.md #5)."""
    ts = sorted({round(e.t, 3) for _, e in scene.events if e.name in ("star", "lightning")})
    return [x for t in ts for x in (t, t + 1 / scene.fps)]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("scene", type=Path)
    ap.add_argument("--out", type=Path, help="MP4 output")
    ap.add_argument("--stills", help="comma-separated seconds to dump as PNG")
    ap.add_argument("--hits", action="store_true", help="dump every impact frame")
    ap.add_argument("--out-dir", type=Path, default=Path("kiem-tra-khung"))
    ap.add_argument("--workers", type=int, default=max(1, mp.cpu_count() - 1))
    ap.add_argument("--scale", type=float, default=1.0, help="0.5 = 960x540 preview")
    ap.add_argument("--sfx-dir", type=Path, help="folder of <name>.wav to replace synth SFX")
    ap.add_argument("--audio-only", action="store_true",
                    help="keep the frames of --out, re-mix only the soundtrack (music/voice edits)")
    args = ap.parse_args()

    scene = load_scene(args.scene)
    problems = check_looks([a.look for a in scene.actors]) + check_scene(scene)
    if problems:
        print("Kiểm tra cảnh thất bại:\n- " + "\n- ".join(problems), file=sys.stderr)
        return 1
    print(f"Cảnh {scene.duration}s, {len(scene.actors)} nhân vật, "
          f"{len(scene.sound_events())} tiếng động: kiểm tra OK")

    if args.stills:
        dump_stills(scene, [float(s) for s in args.stills.split(",")], args.out_dir)
    if args.hits:
        dump_stills(scene, hit_times(scene), args.out_dir)
    if args.out and args.audio_only:
        remix_audio(scene, args.out, args.sfx_dir)
        print("đã thay âm thanh:", args.out)
    elif args.out:
        render_video(scene, args.scene, args.out, args.workers, args.scale, args.sfx_dir)
        print("video:", args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
