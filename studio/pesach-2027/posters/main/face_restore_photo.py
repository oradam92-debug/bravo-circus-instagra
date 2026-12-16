"""Put her REAL facial features (from the original stage photo) back onto a Kling-enhanced version of the same photo.
usage: python3 face_restore_photo.py landmarker.task original.jpg enhanced.png out.png  (face box searched near the top-middle)
"""
import sys, numpy as np, cv2, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
from PIL import Image
from skimage.transform import PiecewiseAffineTransform, warp
det = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=sys.argv[1]),
      num_faces=1, min_face_detection_confidence=0.1, min_face_presence_confidence=0.1))
O = np.array(Image.open(sys.argv[2]).convert('RGB')).astype(np.float32)
E = np.array(Image.open(sys.argv[3]).convert('RGB')).astype(np.float32)
O = cv2.resize(O, (E.shape[1], E.shape[0]), interpolation=cv2.INTER_CUBIC)       # same frame, same scale
H, W = E.shape[:2]
def lm(img, box):
    x0, y0, x1, y1 = box; c = np.ascontiguousarray(np.clip(img[y0:y1, x0:x1], 0, 255).astype(np.uint8))
    r = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=c))
    return None if not r.face_landmarks else np.array([[p.x*c.shape[1] + x0, p.y*c.shape[0] + y0] for p in r.face_landmarks[0]])
box = (int(W*0.42), int(H*0.18), int(W*0.69), int(H*0.33))
Lo, Le = lm(O, box), lm(E, box)
print('found', Lo is not None, Le is not None)
x0, y0, x1, y1 = [int(v) for v in (Le[:, 0].min() - 120, Le[:, 1].min() - 120, Le[:, 0].max() + 120, Le[:, 1].max() + 120)]
t = PiecewiseAffineTransform(); t.estimate(Le - [x0, y0], Lo)
warped = warp(O/255, t, output_shape=(y1 - y0, x1 - x0), order=3, mode='edge')*255
FORE = {10,338,297,332,284,251,21,54,103,67,109,151,108,69,104,68,71,337,299,333,298,301,9,107,66,105,63,70,336,296,334,293,300,46,53,52,65,55,285,295,282,283,276,139,162,127,34,143,156,389,356,264,368,383}
keep = [i for i in range(len(Le)) if i not in FORE]
m = np.zeros((y1 - y0, x1 - x0), np.float32); cv2.fillConvexPoly(m, cv2.convexHull((Le[keep] - [x0, y0]).astype(np.int32)), 1.0)
m = cv2.GaussianBlur(cv2.erode(m, np.ones((7, 7), np.uint8)), (0, 0), 7)[..., None]
crop = E[y0:y1, x0:x1]
SIG = 8
low = cv2.GaussianBlur(crop, (0, 0), SIG); hi = warped - cv2.GaussianBlur(warped, (0, 0), SIG)
lowR = cv2.GaussianBlur(warped, (0, 0), SIG)
face = low*0.85 + lowR*0.15 + hi*0.95
E[y0:y1, x0:x1] = crop*(1 - m) + face*m
Image.fromarray(np.clip(E, 0, 255).astype(np.uint8)).save(sys.argv[4]); print('saved', sys.argv[4], (x0, y0, x1, y1))
