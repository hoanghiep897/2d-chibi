"""Showcase of the film moves between characters (vertical 9:16, ~6 s, no dialogue).

Doom puts his mask on, Spider-Man swings in on a web, hugs him (Doom freezes),
then a "?" pops up. Loki, on the left, shapeshifts into Cap (horns and all) and back,
then farts; Doom gags on the smell. Then the toilet queue: Loki does the pee dance
(censored), Doom strains at nothing, Thor calls his hammer back from off-screen,
then his stomach growls; a cartoon brawl cloud rolls.
Render from scripts/:
    python3 dung_canh.py scenes/trinh_dien_tuong_tac.py --out tuong-tac.mp4
"""

from chibi import style as S
from chibi.backgrounds import plaza
from chibi.cast import CAST
from chibi.chieu import HammerRecall
from chibi.hai import Bellyache, Fart, Gag, PeeDance, Strain
from chibi.cast.marvel import CAPTAIN, DOCTOR_DOOM, LOKI, loki_disguise
from chibi.motion import Appear, Dash, Effect, Expr, MaskOn, Nod, SetAlt, Turn
from chibi.scene import Actor, CamKey, Scene
from chibi.tuong_tac import Brace, Hug, Puzzle, Shapeshift, SwingIn

W, H, D_PX, GROUND = 1080, 1920, 240, 0.68


def cam(t: float, cx: float, zoom: float) -> CamKey:
    return CamKey(t, cx, -(GROUND - 0.5) * (H / D_PX) / zoom, zoom)


def build() -> Scene:
    doom = Actor("doom", DOCTOR_DOOM, x=1.6, facing=1, expr="binh_thuong")
    doom.do(SetAlt(0.0), MaskOn(0.4), Nod(1.8, times=1), Brace(3.3, dur=2.2, front_hand=False),
            Expr(5.5, expr="gian"), Expr(7.0, expr="so"), Gag(7.0, dur=1.2), Strain(8.6, dur=1.2))
    spidey = Actor("spidey", CAST["spider_man"], x=3.4, facing=-1, visible=False)
    spidey.do(SwingIn(2.0, dx=3.0), Dash(2.9, dur=0.35, dx=-0.95), Hug(3.3, dur=2.2),
              Turn(5.6), Puzzle(5.7))
    loki = Actor("loki", LOKI, x=0.3, facing=1)
    loki.do(Shapeshift(1.0, into=loki_disguise(CAPTAIN)), Shapeshift(6.0, into=LOKI), Expr(6.5, expr="gian"),
             Fart(6.6, word="PFFRT!"), PeeDance(8.5, dur=1.6),
             Effect(8.9, name="censor", x=0.3, y=-0.55, life=1.0, params=(("w", 1.3),)))
    thor = Actor("thor", CAST["thor"], x=4.2, facing=-1, visible=False)
    thor.do(Appear(8.4), HammerRecall(9.6, from_x=-1.5, from_y=-0.9), Bellyache(10.8, dur=1.2, sweat=True))
    spidey.do(Effect(11.2, name="brawl", x=1.8, y=-1.0, life=1.5))
    return Scene(duration=12.8, background=plaza, actors=[doom, spidey, loki, thor],
                 cam_keys=[cam(0.0, 2.0, 1.0), cam(1.8, 2.0, 1.0), cam(2.3, 2.2, 0.9)],
                 width=W, height=H, d_px=D_PX, ground_at=GROUND)
