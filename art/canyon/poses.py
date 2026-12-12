"""Rest values and reactions of the side figure. Shared with the first theme so both figures move the same way;
the channel names are explained in the packed king_rig.json."""
REST = {"root.x": 0, "root.y": 0, "root.rotation": 0, "root.scale": 1, "head.rotation": 0, "head.x": 0, "head.y": 0, "jaw.y": 0, "crown.y": 0,
        "shoulders.y": 0, "arm.rotation": 0, "arm.x": 0, "arm.y": 0, "hand.rotation": 0, "hand.x": 0, "hand.y": 0, "cape.skew": 0, "tabard.rotation": 0, "torso.scale": 1, "wings.alpha": 0, "wings.rotation": 0, "eyes.alpha": 1, "flare.alpha": 0,
        "heat.alpha": 0, "flames.scale": 1}

# Poses. "peak" is the pose at its strongest (design units and degrees; a positive angle turns clockwise).
# "loop" entries swing about the rest value: [amount, period in ms]. "keys" entries are [ms, value] and end back at rest.
POSES = {
    "idle": {
        "note": "Always running in the base game: slow breathing, a slight sway of the sceptre, eyes and crown flames flickering.",
        "peak": {"shoulders.y": -8, "head.y": -4, "flames.scale": 1.1},
        "loop": {"shoulders.y": [8, 3800], "head.y": [4, 3800], "arm.rotation": [0.8, 5600], "eyes.alpha": [0.12, 1300], "flames.scale": [0.12, 420]},
    },
    "win_small": {
        "note": "A nod: the head dips, the eyes flare once.",
        "peak": {"head.rotation": 0, "head.y": 16, "flare.alpha": 0.7, "flames.scale": 1.35, "shoulders.y": 6},
        "keys": {"head.y": [[0, 0], [160, 16], [520, 0]], "flare.alpha": [[0, 0], [160, 0.7], [700, 0]], "flames.scale": [[0, 1], [200, 1.35], [800, 1]], "shoulders.y": [[0, 0], [200, 6], [600, 0]]},
    },
    "win_big": {
        "note": "He rears up, throws the head back and roars: jaw open on the fire inside, wings out, sceptre raised and brought down.",
        "peak": {"root.y": -40, "root.scale": 1.05, "head.rotation": -5, "head.y": -26, "jaw.y": 40, "flare.alpha": 1, "heat.alpha": 1, "wings.alpha": 1,
                 "wings.rotation": -10, "flames.scale": 1.9, "shoulders.y": -22, "arm.y": -110, "arm.rotation": -7},
        "keys": {"root.y": [[0, 0], [350, -40], [1900, -40], [2400, 0]], "root.scale": [[0, 1], [350, 1.05], [1900, 1.05], [2400, 1]],
                 "head.rotation": [[0, 0], [350, -5], [1900, -5], [2300, 0]], "head.y": [[0, 0], [350, -26], [1900, -26], [2300, 0]],
                 "jaw.y": [[0, 0], [300, 0], [480, 40], [1800, 34], [2100, 0]], "flare.alpha": [[0, 0], [350, 1], [1900, 1], [2600, 0]],
                 "heat.alpha": [[0, 0], [400, 1], [1900, 1], [2800, 0]], "wings.alpha": [[0, 0], [300, 1], [1900, 1], [2600, 0]],
                 "wings.rotation": [[0, 14], [450, -10], [1900, -6], [2600, 10]], "flames.scale": [[0, 1], [400, 1.9], [1900, 1.7], [2600, 1]],
                 "shoulders.y": [[0, 0], [350, -22], [1900, -22], [2400, 0]], "arm.y": [[0, 0], [400, -110], [1700, -110], [1850, 14], [2100, 0]],
                 "arm.rotation": [[0, 0], [400, -7], [1700, -7], [1850, 0]]},
    },
    "near_miss": {
        "note": "Two bonus symbols are in and a reel is still turning: he leans toward the board and stares, eyes narrowing to a hot line.",
        "peak": {"root.rotation": -7, "root.x": -30, "head.rotation": -9, "head.y": 10, "flare.alpha": 0.55, "flames.scale": 1.3, "arm.rotation": 3},
        "keys": {"root.rotation": [[0, 0], [500, -7]], "root.x": [[0, 0], [500, -30]], "head.rotation": [[0, 0], [600, -9]], "head.y": [[0, 0], [600, 10]],
                 "flare.alpha": [[0, 0], [600, 0.55]], "flames.scale": [[0, 1], [600, 1.3]], "arm.rotation": [[0, 0], [500, 3]]},
        "release": "Hold until the reel stops, then go back to rest over 500 ms (a miss), or straight into 'trigger'.",
    },
    "trigger": {
        "note": "Free spins are won: he strikes the sceptre on the ground, the body heats up and the wings burst out and stay.",
        "peak": {"root.y": -20, "head.rotation": 0, "head.y": -14, "jaw.y": 26, "flare.alpha": 1, "heat.alpha": 1, "wings.alpha": 1, "wings.rotation": -6,
                 "flames.scale": 2.1, "arm.y": 16, "shoulders.y": -14},
        "keys": {"arm.y": [[0, 0], [300, -120], [420, 16], [700, 0]], "root.y": [[0, 0], [300, -20], [460, 6], [800, 0]], "jaw.y": [[0, 0], [420, 26], [1500, 26], [1900, 0]],
                 "flare.alpha": [[0, 0], [420, 1], [1600, 1], [2200, 0.35]], "heat.alpha": [[0, 0], [420, 1], [2200, 0.6]], "wings.alpha": [[0, 0], [420, 0], [700, 1]],
                 "wings.rotation": [[0, 18], [420, 18], [800, -6], [1400, 0]], "flames.scale": [[0, 1], [420, 2.1], [2200, 1.4]]},
    },
    "free_spins": {
        "note": "His standing look for the whole of free spins: wings out and beating slowly, body glowing, hotter eyes, taller crown flames.",
        "peak": {"wings.alpha": 1, "wings.rotation": -4, "heat.alpha": 0.6, "flare.alpha": 0.35, "flames.scale": 1.45, "shoulders.y": -8, "head.y": -4},
        "rest": {"wings.alpha": 1, "heat.alpha": 0.6, "flare.alpha": 0.35, "flames.scale": 1.4},
        "loop": {"wings.rotation": [4, 2600], "shoulders.y": [8, 3000], "head.y": [4, 3000], "heat.alpha": [0.15, 1900], "flames.scale": [0.15, 380], "arm.rotation": [0.8, 5600]},
    },
}
