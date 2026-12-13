"""Exports the storybook Ash King as separate parts for the game to move.
usage: python3 kingrig.py <out dir>     Each part is a 600 x 900 picture (y from -120 to 780);
build/king_rig.json lists every part's joint, measured from the point between his feet."""
import json, os, sys
import kingparts as K
from lib import svg, shadow

ORIGIN = (300, 730)
# name: (drawing, joint in the 600 x 780 frame). A part turns and scales about its joint.
PARTS = {
    "k_shadow": (lambda: shadow(300, 736, 190, 34, .55).replace("<!--S-->", "").replace("<!--/S-->", ""), (300, 736)),
    "k_cloak": (K.cloak, (300, 730)),
    "k_boot_l": (lambda: K.boot(-1), (244, 730)),
    "k_boot_r": (lambda: K.boot(1), (356, 730)),
    "k_tunic": (K.tunic, (300, 716)),
    "k_arm_l": (lambda: K.sleeve(-1), (182, 468)),
    "k_arm_r": (lambda: K.sleeve(1), (418, 468)),
    "k_poker": (K.poker, (300, 560)),
    "k_collar": (K.collar, (300, 470)),
    "k_head": (K.head, (300, 440)),
    "k_eye_l": (lambda: K.eye(-1), (244, 326)),
    "k_eye_r": (lambda: K.eye(1), (356, 326)),
    "k_lid_l": (lambda: K.lid(-1), (244, 326)),
    "k_lid_r": (lambda: K.lid(1), (356, 326)),
    "k_beard": (K.beard, (300, 400)),
    "k_nose": (K.nose, (300, 372)),
    "k_brow_l": (lambda: K.brow(-1), (240, 284)),
    "k_brow_r": (lambda: K.brow(1), (360, 284)),
    "k_crown": (lambda: K.crown(False), (300, 256)),
}
# where things hang from: the head's own joint is the neck; the hands are where the poker is held
RIG = {
    "neck": (300, 440), "hand_l": (162, 622), "hand_r": (438, 622), "crown_fire": [(226, 236, 84, 176), (378, 236, 80, 160), (300, 240, 120, 250)],
    "poker_tip": (0, -430),   # from the grip, with the poker upright: the glowing hook
}

if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for n, (draw, _) in PARTS.items():
        body = draw().replace("<!--S-->", "").replace("<!--/S-->", "")
        open(os.path.join(out, n + ".svg"), "w").write(
            svg(f'<g transform="translate(60 180)">{body}</g>', 720, 1020, grain=n != "k_shadow"))
    rel = lambda p: [p[0] - ORIGIN[0], p[1] - ORIGIN[1]]
    json.dump({"frame": {"dx": 60, "dy": 180}, "origin": list(ORIGIN),
               "joints": {n: list(j) for n, (_, j) in PARTS.items()},
               "neck": list(RIG["neck"]), "hand_l": list(RIG["hand_l"]), "hand_r": list(RIG["hand_r"]),
               "crown_fire": [list(f) for f in RIG["crown_fire"]], "poker_tip": list(RIG["poker_tip"])},
              open(os.path.join(out, "..", "king_joints.json"), "w"))
    print("king parts", len(PARTS))
