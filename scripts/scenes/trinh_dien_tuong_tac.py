"""Showcase of the film moves between characters (vertical 9:16, ~6 s, no dialogue).

Doom puts his mask on, Spider-Man swings in on a web, hugs him (Doom freezes),
then a "?" pops up. Render from scripts/:
    python3 dung_canh.py scenes/trinh_dien_tuong_tac.py --out tuong-tac.mp4
"""

from chibi import style as S
from chibi.backgrounds import plaza
from chibi.cast import CAST
from chibi.cast.marvel import DOCTOR_DOOM
from chibi.motion import Dash, Expr, MaskOn, Nod, SetAlt, Turn
from chibi.scene import Actor, CamKey, Scene
from chibi.tuong_tac import Brace, Hug, Puzzle, SwingIn

W, H, D_PX, GROUND = 1080, 1920, 240, 0.68


def cam(t: float, cx: float, zoom: float) -> CamKey:
    return CamKey(t, cx, -(GROUND - 0.5) * (H / D_PX) / zoom, zoom)


def build() -> Scene:
    doom = Actor("doom", DOCTOR_DOOM, x=1.6, facing=1, expr="binh_thuong")
    doom.do(SetAlt(0.0), MaskOn(0.4), Nod(1.8, times=1), Brace(3.3, dur=2.2, front_hand=False),
            Expr(5.5, expr="gian"))
    spidey = Actor("spidey", CAST["spider_man"], x=3.4, facing=-1, visible=False)
    spidey.do(SwingIn(2.0, dx=3.0), Dash(2.9, dur=0.35, dx=-0.95), Hug(3.3, dur=2.2),
              Turn(5.6), Puzzle(5.7))
    return Scene(duration=6.6, background=plaza, actors=[doom, spidey],
                 cam_keys=[cam(0.0, 2.3, 1.2), cam(1.8, 2.3, 1.2), cam(2.3, 2.5, 0.95)],
                 width=W, height=H, d_px=D_PX, ground_at=GROUND)
