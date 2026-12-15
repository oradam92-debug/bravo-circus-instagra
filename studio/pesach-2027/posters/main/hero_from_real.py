"""Kling environment + the REAL aerialist: replace the central hero zone of the face-restored Kling render
with the same zone from the real-photo composite (round 6), blended softly into the clouds.
usage: python3 hero_from_real.py kling_faces.png real_composite.jpg out.png
"""
import sys, numpy as np, cv2
from PIL import Image
W, H = 1440, 2560
K = np.array(Image.open(sys.argv[1]).convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32)
R = np.array(Image.open(sys.argv[2]).convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32)
R = cv2.fastNlMeansDenoisingColored(np.clip(R, 0, 255).astype(np.uint8), None, 2, 2, 5, 15).astype(np.float32)   # match Kling's clean grain
R = R + 0.25*(R - cv2.GaussianBlur(R, (0, 0), 0.8))                                                                     # a touch crisper
m = np.zeros((H, W), np.float32)
cv2.rectangle(m, (450, 700), (975, 1500), 1.0, -1)        # body, ball, legs
cv2.rectangle(m, (630, 600), (830, 700), 1.0, -1)          # net column top (up under the ribbon)
cv2.rectangle(m, (650, 640), (810, 940), 1.0, -1)          # her aerial net down to the hand
cv2.rectangle(m, (900, 1080), (1015, 1320), 1.0, -1)        # Kling's own ball near the door
m = cv2.GaussianBlur(m, (0, 0), 38)
# match the real zone's overall tone to Kling's surroundings before blending
ring = (m > 0.05) & (m < 0.5)
for c in range(3):
    R[..., c] = (R[..., c] - R[..., c][ring].mean())*1.0 + K[..., c][ring].mean()
out = K*(1-m[..., None]) + R*m[..., None]
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(sys.argv[3])
print('saved', sys.argv[3])
