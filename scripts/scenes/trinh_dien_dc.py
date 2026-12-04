"""DC showcase: Superman, Batman and Wonder Woman each use their moves on Thanos.

Same layout as trinh_dien_chieu.py. Thanos reacts on each move's `.hit`; in the
last beat he fires a blast and Wonder Woman blocks it with her bracelet.
"""

from chibi.backgrounds import hills
from chibi.cast import CAST
from chibi.chieu import (BatarangThrow, BraceletBlock, FlyingPunch, HeatVision, LassoBind,
                         RepulsorBlast)
from chibi.motion import Appear, Expr, Knockback, PoofOut, Shake, Vanish
from chibi.scene import Actor, CamKey, Scene, Title

CASTER_X, TARGET_X = 3.2, 8.0
SEG = 2.9


def build() -> Scene:
    thanos = Actor("thanos", CAST["thanos"], x=TARGET_X, facing=-1, expr="vui")
    actors, titles = [], []

    def caster(key: str, i: int, name: str, move: str) -> tuple[Actor, float]:
        s = 0.3 + i * SEG
        a = Actor(key, CAST[key], x=CASTER_X, facing=1, expr="gian", visible=False)
        a.do(Appear(s), Vanish(s + SEG - 0.1))
        actors.append(a)
        titles.append(Title(s, 1.3, name, move))
        thanos.do(Expr(s, expr="vui"))
        return a, s

    sup, s = caster("superman", 0, "SUPERMAN", "Mắt nhiệt")
    m = HeatVision(s + 0.6, to_x=TARGET_X)
    sup.do(m)
    thanos.do(Shake(m.hit, dur=0.7), Expr(m.hit, expr="so"))

    sup2, s = caster("superman", 1, "SUPERMAN", "Bay tới đấm")
    m = FlyingPunch(s + 0.5, dx=TARGET_X - CASTER_X - 1.7)
    sup2.do(m)
    thanos.do(Knockback(m.hit, dx=0.0, dur=0.6, height=0.4, spin=-360), Expr(m.hit, expr="buon"))

    bat, s = caster("batman", 2, "BATMAN", "Phi tiêu dơi + bom khói")
    m = BatarangThrow(s + 0.5, to_x=TARGET_X)
    bat.do(m, PoofOut(m.end + 0.3))
    thanos.do(Shake(m.hit, dur=0.5), Expr(m.hit, expr="gian"), Expr(m.end + 0.4, expr="ngac_nhien"))

    ww, s = caster("wonder_woman", 3, "WONDER WOMAN", "Dây thừng chân lý")
    m = LassoBind(s + 0.5, to_x=TARGET_X)
    ww.do(m)
    thanos.do(Shake(m.hit, dur=1.4), Expr(m.hit, expr="so"))

    ww2, s = caster("wonder_woman", 4, "WONDER WOMAN", "Vòng tay đỡ đòn")
    block = BraceletBlock(s + 1.0)
    ww2.do(block)
    # the blast lands exactly on the block: RepulsorBlast hits 0.4 * 0.9 s after it starts
    thanos.do(Expr(s + 0.3, expr="gian"),
              RepulsorBlast(block.hit - 0.36, to_x=CASTER_X + 0.48, to_y=-1.26),
              Expr(block.hit + 0.3, expr="ngac_nhien"))

    end = 0.3 + 5 * SEG
    return Scene(duration=end + 0.4, background=hills, actors=[thanos, *actors],
                 cam_keys=[CamKey(0.0)], titles=titles)
