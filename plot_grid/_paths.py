# Paths shared by the plot-grid scripts. Run every script from an empty working folder (it keeps the intermediate
# files there); HTP_ROOT is the project folder with input_blues_PC.txt, input_blue_EYT.txt, the E8 maps and
# processed_picture/; POLY_OUT is where the polygon files are written (default: processed_picture/, as originally).
import os
CODE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("HTP_ROOT", os.path.abspath(os.path.join(CODE, "..", "..")))
POLY_OUT = os.environ.get("POLY_OUT", os.path.join(ROOT, "processed_picture"))
PP = os.path.join(ROOT, "processed_picture")
TILES = lambda fl, pref: os.path.join(PP, fl, "4_index", "reflectance", "tiles", pref)
