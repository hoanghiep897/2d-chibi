"""Sample scene: Thor vs Loki, Hulk crashes the party. 14 s, 4 beats.

Beat 1 (0–3s)    face-off, title slams in, Loki teases
Beat 2 (3–5.6s)  Loki poofs behind Thor; Thor startles, trembles, turns
Beat 3 (5.6–9s)  Thor calls lightning, dashes, smashes; Loki flies over his head
Beat 4 (9–14s)   Hulk flips in, the ground shakes, Loki poofs away
"""

from chibi.backgrounds import night_city
from chibi.cast import CAST
from chibi.motion import (Dash, Expr, HeadShake, JumpFlip, Knockback, Nod, PoofIn, PoofOut,
                          Say, Shake, Startle, Summon, Swing, Turn)
from chibi.scene import Actor, CamKey, Scene, Title


def build() -> Scene:
    thor = Actor("thor", CAST["thor"], x=7.5, facing=-1, expr="gian")
    loki = Actor("loki", CAST["loki"], x=3.0, facing=1, expr="vui")
    hulk = Actor("hulk", CAST["hulk"], x=-2.5, facing=1, expr="gian")

    # Beat 1: face-off
    loki.do(Say(1.6, words="Anh trai à~", dur=1.1), HeadShake(2.0, times=2))
    thor.do(Nod(2.6, times=1))

    # Beat 2: Loki teleports behind Thor
    loki.do(PoofOut(3.0), PoofIn(3.45, x=9.9), Turn(3.47), Say(3.7, words="Ở đây cơ!", dur=1.0))
    thor.do(Startle(3.9), Expr(4.25, expr="so"), Shake(4.25, dur=0.65), Turn(4.95),
            Expr(5.0, expr="gian"))

    # Beat 3: lightning, dash, smash; Loki is thrown over Thor's head
    loki.do(Expr(5.9, expr="so"), Knockback(7.23, dx=-4.1, dur=0.9, height=2.3, spin=-720),
            Expr(7.23, expr="buon"), Shake(8.15, dur=0.8))
    thor.do(Summon(5.6), Dash(6.6, dx=1.0), Swing(6.95), Expr(7.6, expr="vui"))

    # Beat 4: Hulk flips in
    hulk.do(JumpFlip(9.3, dx=5.5, dur=1.1, height=2.6), Say(11.0, words="HULK ĐẬP!", dur=1.1))
    loki.do(Startle(10.45), Expr(10.8, expr="so"), Shake(10.8, dur=1.0), PoofOut(11.9))
    thor.do(Turn(10.5), Expr(10.6, expr="ngac_nhien"), Expr(11.6, expr="vui"), Nod(12.2, times=2))

    base_y = -2.2
    cams = [
        CamKey(0.0), CamKey(3.4),
        CamKey(3.9, 8.6, base_y + 0.5, 1.2), CamKey(5.5, 8.6, base_y + 0.5, 1.2),
        CamKey(5.9, 7.9, -1.5, 1.38),            # push in while Thor winds up
        CamKey(6.6, 8.3, -1.6, 1.25),            # pan with the dash
        CamKey(7.05, 8.9, -1.4, 1.3), CamKey(7.22, 9.3, -1.3, 1.45),  # snap in on contact
        CamKey(7.7, None, None, 1.0),            # pull back for the throw
        CamKey(9.2), CamKey(9.6, None, -2.6, 0.92),  # widen for Hulk's jump
        CamKey(11.0, None, -2.6, 0.92), CamKey(12.2, 5.2, -1.8, 1.12), CamKey(14.0, 5.2, -1.8, 1.12),
    ]
    titles = [Title(0.2, 1.6, "THOR vs LOKI", "anh em nhà thần"),
              Title(12.5, 1.5, "CÒN TIẾP...", "")]
    return Scene(duration=14.0, background=night_city, actors=[loki, thor, hulk],
                 cam_keys=cams, titles=titles)
