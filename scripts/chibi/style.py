"""Style tokens. Every size is in D units: D = head width = 1.0.

Numbers come from measuring the reference frames (see references/quy-tac-ve.md).
Change a number here and the whole cast follows.
"""

# ── Proportions (D units, origin = bottom centre of the body, y grows down) ──
HEAD_R = 0.50            # head is a circle of diameter 1D
HEAD_CY = -1.62          # head centre; head top lands at -2.12D
BODY_TOP = -1.22         # body top, hidden under the head (overlap 0.10D)
BODY_TOP_W = 0.80        # tube is a soft trapezoid, wider at the hem
BODY_BOT_W = 0.94
BODY_R_TOP = 0.16
BODY_R_BOT = 0.10
HEM_H = 0.13             # darker band at the bottom (shoes / hem)
SHADE_W = 0.13           # darker strip on the back (left) side of the body

# ── Line ──
OUTLINE = 0.042          # 0.045D in the source video; 0.042D measured on frames
DETAIL_LINE = 0.028      # inner lines (collar, belt, folds)
INK = "#1d1b20"

# ── Face (head-local coords, origin = head centre) ──
FACE_SHIFT = 0.06        # 3/4 view: features slide right
EYE_DX = 0.165
EYE_Y = 0.02
EYE_RX = 0.047
EYE_RY = 0.068
BROW_Y = -0.115
BROW_LEN = 0.12
BROW_W = 0.030
MOUTH_Y = 0.20
EAR_X, EAR_Y, EAR_R = -0.47, 0.03, 0.085   # only the back ear shows

# ── Hands: floating discs, no arms (Doraemon-style, see references/so-loi.md) ──
HAND_R = 0.105
HAND_FRONT = (0.58, -0.66)
HAND_BACK = (-0.56, -0.60)

# ── Colours ──
SKIN = "#f8e0d8"         # measured (248, 224, 216)
SKIN_SHADE = "#e9c4b8"
BLUSH = "#f4a3a3"
WHITE = "#ffffff"
TEAR = "#7cc3f0"
VEIN = "#e2453c"
FEAR = "#8a63c9"
PAPER = "#f7f5f1"        # measured background (247, 245, 241)

# ── Motion ──
FPS = 24                 # Animate-style timing; keys are held, not tweened

EXPRESSIONS = ("binh_thuong", "vui", "gian", "buon", "ngac_nhien", "so")
EXPRESSION_LABELS = {
    "binh_thuong": "Bình thường",
    "vui": "Vui",
    "gian": "Giận",
    "buon": "Buồn",
    "ngac_nhien": "Ngạc nhiên",
    "so": "Sợ",
}


def darker(hex_color: str, amount: float = 0.18) -> str:
    """Return a darker copy of a #rrggbb colour (used for shade strips and hems)."""
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    k = 1.0 - amount
    return "#{:02x}{:02x}{:02x}".format(int(r * k), int(g * k), int(b * k))
