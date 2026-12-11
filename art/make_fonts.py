"""Cuts fixed-weight copies of the bundled Cinzel variable font into build/fonts. They are only used to render text into the art."""
import os
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

here = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(here, "build", "fonts"), exist_ok=True)
for weight, name in ((900, "Black"), (700, "Bold")):
    font = instantiateVariableFont(TTFont(os.path.join(here, "fonts", "Cinzel.ttf")), {"wght": weight})
    family = f"Cinzel {name}"
    for rec in font["name"].names:
        if rec.nameID in (1, 4, 16):
            rec.string = family
        if rec.nameID in (2, 17):
            rec.string = "Regular"
        if rec.nameID == 6:
            rec.string = family.replace(" ", "")
    font["OS/2"].usWeightClass = 400
    font.save(os.path.join(here, "build", "fonts", f"Cinzel-{name}.ttf"))
print("fonts ready")
