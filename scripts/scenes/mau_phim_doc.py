"""Sample vertical short with dialogue: "That's Not Iron Man" (9:16, ~60 s).

The voice clips are not shipped with the skill. Put your own wav files in a
`voice/` folder next to this file (names below), or point VOICE elsewhere:
    VOICE=/path/to/voice python3 dung_canh.py scenes/mau_phim_doc.py --out film.mp4

Seven beats: portal + unmask, mistaken identity, the phone zap, the real Iron Man,
the autograph table (Decor), and a full-screen photo insert (screen Decor).
The score (SCORE) follows the beats and drops out for the punchlines.
"""

import os
from dataclasses import replace
from pathlib import Path

from chibi import style as S
from chibi.backgrounds import plaza
from chibi.cast.doi_thuong import KID, MUM
from chibi.cast.marvel import DOCTOR_DOOM, DOOM_UNMASKED, IRON_MAN_ARMOR, THOR_PHONE
from chibi.character import Pose, draw
from chibi.loi_thoai import add_line
from chibi.nhac import Cue, Sting
from chibi.motion import (Appear, DropIn, Effect, Expr, LiftOff, Nod, Reach, Scribble, SetAlt,
                          SetPose, Startle, Turn, Unmask, Vanish, Walk)
from chibi.scene import Actor, CamKey, Decor, Scene, Title
from chibi.svg import circle, group, n, path, rect, text

HERE = Path(__file__).resolve().parent
VOICE = Path(os.environ.get("VOICE", HERE / "voice"))

W, H, D_PX = 1080, 1920, 240
WORLD_H = H / D_PX
GROUND = 0.68          # ground line, fraction of the frame height
CUT_TABLE, CUT_PHOTO, END = 48.0, 54.0, 60.0

DOOM_X, KID_X, MUM_X, THOR_X, IRON_X = 1.6, 3.4, 4.4, 3.5, 4.2


def cam(t: float, cx: float, zoom: float, cy: float | None = None) -> CamKey:
    """Camera key that keeps the ground line at GROUND unless cy is given."""
    return CamKey(t, cx, cy if cy is not None else -(GROUND - 0.5) * WORLD_H / zoom, zoom)


def cut(t: float, cx: float, zoom: float, cy: float | None = None) -> list[CamKey]:
    """Hard cut: two keys one frame apart so the camera jumps instead of easing."""
    return [cam(t - 1 / S.FPS, cx, zoom, cy), cam(t, cx, zoom, cy)]


# ── Set pieces ──────────────────────────────────────────────────────────────


def pen_svg() -> str:
    return group(rect(-0.02, -0.30, 0.04, 0.30, "#1d1d22", sw=0.02) + rect(-0.02, -0.06, 0.04, 0.06, "#c8312e",
                                                                           stroke=None), "rotate(25)")


DOOM_SIGNING = replace(DOOM_UNMASKED, key="doom_signing", prop=lambda u, p: pen_svg())


def autograph_room(scene: Scene, t: float) -> str:
    """Event hall wall with the AUTOGRAPHS banner (world units)."""
    wall = rect(-10, -14, 30, 14, "#f3e6d3", stroke=None) + rect(-10, 0, 30, 6, "#d9c7ae", stroke=None)
    stripes = "".join(rect(x, -14, 0.5, 14, "#efdcc4", stroke=None) for x in range(-10, 20, 1))
    banner = (rect(0.3, -4.2, 3.9, 0.9, "#2f4f8f", sw=0.04)
              + text(2.25, -3.55, "AUTOGRAPHS", 0.55, "#f2c230", stroke=S.INK, sw=0.08))
    posters = "".join(rect(x, -2.9, 0.8, 1.1, c, sw=0.03) for x, c in ((-0.9, "#c8312e"), (4.6, "#3d6b3c")))
    return wall + stripes + path("M -10 0 L 20 0", sw=0.04) + banner + posters


def signing_table(scene: Scene, t: float) -> str:
    """Table in front of Doom: drawn over bodies, under hands (fx_under layer)."""
    top = path("M 0.2 -1.12 L 3.0 -1.12 L 3.1 -0.95 L 0.1 -0.95 Z", fill="#b07a4f", sw=0.04)
    front = rect(0.1, -0.95, 3.0, 0.95, "#2f4f8f", sw=0.04)
    cloth = text(1.6, -0.36, "MEET IRON MAN", 0.28, "#f2c230", stroke=S.INK, sw=0.05)
    photos = rect(2.25, -1.11, 0.55, 0.12, "#ffffff", sw=0.025) + rect(2.3, -1.15, 0.5, 0.06, "#f0f0f0",
                                                                        sw=0.02)
    card = path("M 0.95 -1.10 L 1.55 -1.10 L 1.6 -0.98 L 0.9 -0.98 Z", fill="#ffffff", sw=0.025)
    return top + front + cloth + photos + card


def photo_closeup(scene: Scene, t: float) -> str:
    """Final insert, screen space: the signed photo with IRON MAN struck out."""
    lt = t - CUT_PHOTO
    zoom = 1.0 + 0.05 * min(1.0, lt / 5.0)
    table = rect(0, 0, W, H, "#9a6a43", stroke=None) + "".join(
        rect(0, y, W, 6, "#8b5d39", stroke=None) for y in range(80, H, 170))
    pw, ph = 760, 1040
    x0, y0 = -pw / 2, -ph / 2
    card = (rect(x0 + 14, y0 + 18, pw, ph, "#000000", stroke=None, extra='opacity="0.25"')
            + rect(x0, y0, pw, ph, "#ffffff", stroke=S.INK, sw=6)
            + rect(x0 + 40, y0 + 40, pw - 80, 700, "#cfe3f2", stroke=S.INK, sw=4))
    hero = draw(DOOM_UNMASKED, Pose(expr="vui", show_front_hand=False))
    portrait = group(hero.back + hero.main, f"translate(0 {n(y0 + 700)}) scale(300)")
    printed = text(0, y0 + 850, "IRON MAN", 92, S.INK, stroke=None, weight="900")
    strike = path(f"M {n(-250)} {n(y0 + 820)} L {n(250)} {n(y0 + 806)}", stroke="#d62b2b", sw=16)
    hand = "Marker Felt, Chalkboard SE, Avenir Next"
    signed = text(0, y0 + 970, "DOCTOR DOOM", 86, "#d62b2b", stroke=None, weight="700", family=hand,
                  extra='transform="rotate(-4)"')
    photo = group(card + portrait + printed + strike + signed,
                  f"translate({n(W / 2)} {n(H * 0.42)}) rotate(-3) scale({n(zoom)})")
    return table + photo


# ── Music: follows the beats, drops out for the punchlines ─────────────────

SCORE = [
    Cue(0.0, 2.7, "mystery"), Sting(2.4, "reveal"),                 # portal, unmask (DUNNN on the face)
    Cue(3.1, 5.2, "sneaky"),                                         # the kid wanders in
    Sting(7.0, "boing"),                                             # after "It's Iron Man!"
    Cue(7.4, 10.1, "sneaky", 0.8),
    Sting(12.75, "hit", 0.8),                                        # after "I am... Doctor Doom."
    Cue(13.0, 14.3, "bouncy", 1.1), Sting(14.2, "riser", 0.7),            # they walk off, Thor incoming
    Cue(15.4, 16.6, "heroic"),                                       # chord lands with Thor
    Cue(18.8, 20.5, "sneaky", 0.8), Cue(20.5, 23.3, "tension"),      # Doom eyes the phone
    Sting(23.9, "crickets", 0.45),                                  # no music: the dead phone + crickets
    Sting(29.05, "rimshot"),                                         # after "Yep. That's Tony."
    Sting(30.2, "riser", 0.7), Cue(31.4, 34.0, "heroic"),            # Iron Man lands
    Cue(34.2, 37.1, "sneaky", 0.8),
    Sting(38.5, "hit", 0.6),                                         # after "That is Iron Man."
    Cue(39.0, 43.2, "bouncy", 1.1),                                  # the kid goes over
    Sting(46.6, "comic_drop"),                                       # after "...dress up for photos?"
    Cue(49.0, 53.8, "bouncy", 1.0),                                  # autograph table
    # 54.0 - 57.3: photo close-up, the kid's line plays on silence
    Sting(57.35, "button"), Cue(57.9, END, "bouncy", 0.6),
]


# ── The film ────────────────────────────────────────────────────────────────


def build() -> Scene:
    voices, caps = [], []

    doom = Actor("doom", DOCTOR_DOOM, x=DOOM_X - 0.4, facing=1, expr="gian", visible=False)
    kid = Actor("kid", KID, x=6.6, facing=-1, expr="binh_thuong")
    mum = Actor("mum", MUM, x=7.4, facing=-1)
    thor = Actor("thor", THOR_PHONE, x=THOR_X, facing=-1, expr="vui", visible=False)
    iron = Actor("iron_man", IRON_MAN_ARMOR, x=IRON_X, facing=-1, visible=False)

    # 1 · 00:00 Doom steps out of a green portal, unmasks; the kid runs in
    doom.do(Effect(0.2, name="portal", x=DOOM_X - 0.2, y=-1.2, life=2.2, sound="portal",
                   params=(("inside", "#16301c"), ("ring", "#7dff8a"), ("r", 1.35))),
            Appear(0.7), Walk(0.75, dur=0.85, dx=0.4),
            Unmask(2.4), Expr(3.7, expr="binh_thuong"))
    kid.do(Walk(3.2, dur=1.25, dx=KID_X - 6.6, steps=True), Expr(4.45, expr="ngac_nhien"))

    # 2 · 00:05 "Mom! It's Iron Man!"
    mum.do(Walk(3.9, dur=1.25, dx=MUM_X - 7.4, steps=True))
    kid.do(Expr(5.2, expr="vui"), Startle(5.3))
    add_line(kid, 5.48, VOICE / "01_kid_its_iron_man.wav", "Mom! It's Iron Man!", voices, caps, wide=True)
    doom.do(Expr(6.0, expr="ngac_nhien"))
    mum.do(Expr(6.3, expr="ngac_nhien"))

    # 3 · 00:10 "I am... Doctor Doom."
    doom.do(Expr(10.1, expr="gian"), Reach(10.2, dur=2.6, to=(-0.45, -0.3)))
    add_line(doom, 10.38, VOICE / "02_doom_i_am_doom.wav", "I am... Doctor Doom.", voices, caps)
    kid.do(Expr(11.2, expr="ngac_nhien"))
    kid.do(Turn(13.0), Walk(13.1, dur=1.3, dx=3.2, steps=True))
    mum.do(Turn(13.0), Walk(13.1, dur=1.3, dx=3.2))
    doom.do(Expr(13.9, expr="ngac_nhien"), SetPose(14.2, pose=(("show_prop", False),)))  # mask tucked away

    # 4 · 00:15 Thor lands: "Tony. Can you charge my phone?"
    thor.do(DropIn(15.0), Reach(16.0, dur=8.1, to=(0.25, -0.15)))
    add_line(thor, 16.45, VOICE / "03_thor_charge_phone.wav", "Tony. Can you charge my phone?", voices, caps)
    doom.do(Expr(19.0, expr="gian"), Reach(20.6, dur=3.6, to=(0.25, -0.12)))
    zap_from, zap_to = (DOOM_X + 0.83 + 0.08, -0.78), (THOR_X - 0.83 - 0.02, -0.98)
    arc = (("hx", zap_from[0]), ("hy", zap_from[1]), ("tx", zap_to[0]), ("ty", zap_to[1]))
    doom.do(Effect(23.36, name="arcs", life=0.5, sound="zap", params=arc),
            Effect(23.36, name="bracelet_burst", x=zap_to[0], y=zap_to[1], life=0.45),
            Effect(23.42, name="word", x=zap_to[0] + 0.15, y=zap_to[1] - 0.5, life=0.55, params=(("word", "BZZT!"), ("size", 0.3))),
            Effect(23.6, name="star", x=zap_to[0], y=zap_to[1], life=0.25, sound="pop", params=(("size", 0.45),)),
            Effect(23.65, name="smoke", x=zap_to[0], y=zap_to[1] - 0.3, life=1.0, params=(("size", 0.32),)))
    thor.do(SetAlt(23.6), Expr(23.6, expr="ngac_nhien"), Reach(24.2, dur=2.9, to=(-0.2, -0.62)),
            Expr(25.4, expr="binh_thuong"), Nod(26.3, times=2))
    add_line(thor, 27.48, VOICE / "04_thor_thats_tony.wav", "Yep. That's Tony.", voices, caps)
    doom.do(Expr(28.6, expr="gian"))
    thor.do(LiftOff(29.6))

    # 5 · 00:31 Iron Man lands: "Somebody say my name?"
    iron.do(DropIn(31.0))
    add_line(iron, 32.16, VOICE / "05_ironman_say_my_name.wav", "Somebody say my name?", voices, caps)
    doom.do(Expr(34.2, expr="binh_thuong"), Reach(37.0, dur=2.3, to=(0.35, -0.3)), Expr(37.2, expr="gian"))
    add_line(doom, 37.35, VOICE / "06_doom_that_is_iron_man.wav", "That is Iron Man.", voices, caps)
    kid.do(Turn(40.0), Walk(40.1, dur=1.4, dx=-1.3, steps=True), Expr(41.6, expr="binh_thuong"))
    iron.do(Turn(42.2))
    add_line(kid, 43.43, VOICE / "07_kid_dress_up.wav", "Are you the guy they pay to dress up for photos?",
             voices, caps)
    doom.do(Expr(46.4, expr="ngac_nhien"), Expr(47.2, expr="gian"))
    iron.do(Expr(46.5, expr="ngac_nhien"))
    for a in (doom, kid, iron):
        a.do(Vanish(CUT_TABLE))

    # 6 · 00:48 Autograph table: Doom fixes the printed name
    doom_t = Actor("doom_table", DOOM_SIGNING, x=1.5, facing=1, expr="gian", visible=False)
    kid_t = Actor("kid_table", KID, x=3.7, facing=-1, expr="vui", visible=False)
    mum_t = Actor("mum_table", MUM, x=4.6, facing=-1, expr="vui", visible=False)
    for a in (doom_t, kid_t, mum_t):
        a.do(Appear(CUT_TABLE), Vanish(CUT_PHOTO))
    doom_t.do(Scribble(49.2, dur=3.6, at=(-0.2, -0.36)), Expr(52.9, expr="buon"))
    kid_t.do(Nod(50.5, times=1))

    # 7 · 00:54 Close-up of the photo; the kid speaks off-screen
    add_line(None, 54.88, VOICE / "08_kid_spelled_wrong.wav", "Mom! Iron Man spelled his name wrong!",
             voices, caps)

    cams = [cam(0.0, 2.7, 0.8), cam(1.6, 2.7, 0.8), cam(2.3, 1.75, 1.55, cy=-1.35), cam(3.4, 1.75, 1.55, cy=-1.35),
            cam(4.2, 3.0, 0.8), cam(9.8, 3.0, 0.82), cam(10.4, 2.1, 1.3), cam(12.9, 2.1, 1.3),
            cam(14.4, 2.55, 1.05), cam(21.0, 2.55, 1.05), cam(22.0, 2.68, 2.3, cy=-0.95),
            cam(24.4, 2.68, 2.3, cy=-0.95), cam(25.0, 2.55, 1.05), cam(30.4, 2.55, 1.05),
            cam(31.2, 3.0, 0.85), cam(39.6, 3.0, 0.85), cam(41.0, 3.3, 0.82), cam(45.8, 3.3, 0.82),
            cam(46.4, 2.2, 1.25), cam(47.9, 2.2, 1.25),
            *cut(CUT_TABLE, 2.55, 0.95), cam(53.9, 2.55, 1.02)]

    decor = [Decor(CUT_TABLE, CUT_PHOTO, autograph_room),
             Decor(CUT_TABLE, CUT_PHOTO, signing_table, layer="fx_under"),
             Decor(CUT_PHOTO, END + 1, photo_closeup, screen=True)]

    return Scene(duration=END, background=plaza,
                 actors=[doom, kid, mum, thor, iron, doom_t, kid_t, mum_t],
                 cam_keys=cams, titles=[Title(0.3, 4.3, "THAT'S NOT\nIRON MAN")],
                 captions=caps, voices=voices, decor=decor, music=0.35, score=SCORE,
                 width=W, height=H, d_px=D_PX, ground_at=GROUND, caption_y=0.83)
