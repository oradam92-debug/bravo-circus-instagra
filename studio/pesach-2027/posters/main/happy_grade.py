"""Gentle 'happier colours' grade on a finished art layer (no layout changes).
usage: python3 happy_grade.py in.jpg out.jpg
"""
import sys, numpy as np
from PIL import Image
a = np.array(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32)/255
H, W = a.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]
a = a**0.88                                                     # lift shadows and mids, highlights stay
g = a.mean(2, keepdims=True); a = g + (a-g)*1.15                # more colour
a *= np.array([1.03, 1.0, 0.97])                                # a touch warmer
dv = np.sqrt(((xx-W/2)/(W/2))**2 + ((yy-H*0.45)/(H*0.62))**2)
a *= np.clip(1 + 0.12*dv**2, 1, 1.18)[..., None]                # open up the dark edges
t = np.clip((yy/H-0.76)/0.12, 0, 1)[..., None]                  # navy bottom -> royal violet-blue
a = a*(1-t*0.35) + np.array([78, 44, 140])/255*t*0.35
Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)).save(sys.argv[2], quality=94)
print('graded', sys.argv[2])
