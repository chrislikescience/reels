# geography helpers: Web-Mercator degrees, us-atlas topojson decode, NE polygons
import json, math, numpy as np
def my(lat): return math.degrees(math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))
def myv(lat): return np.degrees(np.log(np.tan(np.pi / 4 + np.radians(lat) / 2)))
def inv_my(y): return math.degrees(2 * math.atan(math.exp(math.radians(y))) - math.pi / 2)
