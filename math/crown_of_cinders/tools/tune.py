"""Tuning helper: apply spec overrides, regenerate reels, run the fast simulator.
usage: python tools/tune.py '<python dict of overrides per reel set>' mode:n [mode:n ...]"""
import ast, subprocess, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import gen_reels
ov = ast.literal_eval(sys.argv[1])
for k, v in ov.items():
    gen_reels.SPECS[k].update(v)
gen_reels.main(only=[])
here = os.path.dirname(os.path.abspath(__file__))
for m in sys.argv[2:]:
    mode, n = m.rsplit("@", 1)
    print(subprocess.run([f"{here}/fastsim/target/release/fastsim", f"{here}/..", mode, n], capture_output=True, text=True).stdout)
