"""Showcase reel: every character performs its signature move on Loki.

Each segment: the caster cuts in on the left, the title names the move, the move
lands, Loki reacts on the hit frame (`move.hit`), the caster cuts out.
"""

from chibi.backgrounds import hills
from chibi.cast import CAST
from chibi.chieu import (CardThrow, CloneTrick, Dissolve, GroundSmash, HammerThrow, MagicShield, PortalStep,
                         RepulsorBlast, RingBarrage, RingOrbit, ShieldThrow, SizeShift, Snap, StaffSpin, WebShot, WidowBite)
from chibi.motion import Appear, Dash, Expr, Knockback, Shake, Startle, Vanish
from chibi.scene import Actor, CamKey, Scene, Title

CASTER_X, TARGET_X = 3.2, 8.0
SEG = 2.9


def build() -> Scene:
    loki = Actor("loki", CAST["loki"], x=TARGET_X, facing=-1, expr="vui")
    actors, titles = [], []

    def caster(key: str, i: int, name: str, move: str) -> tuple[Actor, float]:
        s = 0.3 + i * SEG
        a = Actor(key, CAST[key], x=CASTER_X, facing=1, expr="gian", visible=False)
        a.do(Appear(s), Vanish(s + SEG - 0.1))
        actors.append(a)
        titles.append(Title(s, 1.3, name, move))
        loki.do(Expr(s, expr="vui"))
        return a, s

    thor, s = caster("thor", 0, "THOR", "Ném búa Mjölnir")
    m = HammerThrow(s + 0.5, to_x=TARGET_X)
    thor.do(m)
    loki.do(Knockback(m.hit, dx=0.0, dur=0.6, height=0.5, spin=-360), Expr(m.hit, expr="buon"))

    tony, s = caster("iron_man", 1, "IRON MAN", "Tia repulsor")
    m = RepulsorBlast(s + 0.5, to_x=TARGET_X)
    tony.do(m)
    loki.do(Knockback(m.hit, dx=0.0, dur=0.6, height=0.4, spin=-360), Expr(m.hit, expr="so"))

    cap, s = caster("captain", 2, "CAPTAIN AMERICA", "Ném khiên")
    m = ShieldThrow(s + 0.4, to_x=TARGET_X)
    cap.do(m)
    loki.do(Shake(m.hit, dur=0.6), Expr(m.hit, expr="buon"))

    spidey, s = caster("spider_man", 3, "SPIDER-MAN", "Bắn tơ")
    m = WebShot(s + 0.6, to_x=TARGET_X)
    spidey.do(m)
    loki.do(Startle(m.hit), Expr(m.hit + 0.35, expr="so"), Shake(m.hit + 0.35, dur=0.8))

    widow, s = caster("black_widow", 4, "BLACK WIDOW", "Widow's Bite")
    m = WidowBite(s + 0.9, to_x=TARGET_X)
    widow.do(Dash(s + 0.4, dx=TARGET_X - CASTER_X - 1.2), m)
    loki.do(Shake(m.hit, dur=0.6), Expr(m.hit, expr="so"))

    hulk, s = caster("hulk", 5, "HULK", "Đập đất")
    m = GroundSmash(s + 0.5)
    hulk.do(m)
    loki.do(Startle(m.hit), Expr(m.hit + 0.35, expr="so"), Shake(m.hit + 0.35, dur=0.8))

    strange, s = caster("doctor_strange", 6, "DOCTOR STRANGE", "Khiên phép + cổng không gian")
    m = PortalStep(s + 1.2, to_x=TARGET_X - 1.4, dur=1.5)
    strange.do(MagicShield(s + 0.2, dur=1.0), m)
    loki.do(Startle(m.hit + 0.3), Expr(m.hit + 0.6, expr="ngac_nhien"))

    ant, s = caster("ant_man", 7, "ANT-MAN", "Thu nhỏ rồi phóng to")
    small, big = SizeShift(s + 0.5, to=0.15, dur=0.5), SizeShift(s + 1.6, to=1 / 0.15, dur=0.5)
    ant.do(small, big)
    loki.do(Expr(small.hit, expr="ngac_nhien"), Startle(big.hit), Expr(big.hit + 0.3, expr="so"))

    shang, s = caster("shang_chi", 8, "SHANG-CHI", "Mười chiếc vòng")
    m = RingBarrage(s + 1.1, to_x=TARGET_X, gap=1 / 24, orbit_for=0.8)
    shang.do(RingOrbit(s + 0.3, dur=0.8), m)
    loki.do(Expr(s + 0.6, expr="so"), Shake(m.hit, dur=0.5))

    gambit, s = caster("gambit", 9, "GAMBIT", "Xoay gậy + ném bài")
    m = CardThrow(s + 1.2, to_x=TARGET_X)
    gambit.do(StaffSpin(s + 0.2, dur=0.9), m)
    loki.do(Shake(m.hit, dur=0.7), Expr(m.hit, expr="so"))

    s = 0.3 + 10 * SEG
    titles.append(Title(s, 1.3, "LOKI", "Phân thân ảo ảnh"))
    loki.do(Expr(s, expr="vui"), CloneTrick(s + 0.4))

    thanos, s = caster("thanos", 11, "THANOS", "Búng tay")
    m = Snap(s + 0.4)
    thanos.do(m, Expr(m.hit + 1.0, expr="vui"))
    loki.do(Expr(s + 0.5, expr="so"), Dissolve(m.hit + 0.35))

    end = 0.3 + 12 * SEG
    return Scene(duration=end + 0.6, background=hills, actors=[loki, *actors],
                 cam_keys=[CamKey(0.0)], titles=titles)
