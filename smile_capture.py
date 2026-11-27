# """
# Smile Capture - takes a picture automatically when you smile.

# Install:   pip install opencv-python mediapipe==0.10.11 protobuf==4.25.3 numpy
# Optional:  pip install pyautogui      (only for full-screen screenshot mode)

# Keys:  q = quit    [ / ] = lower / raise smile threshold    m = toggle CAMERA / SCREEN mode
# """

# import os
# import time
# from datetime import datetime

# import cv2
# import mediapipe as mp
# import numpy as np

# # ----------------------------- SETTINGS ----------------------------------
# SAVE_DIR = "smile_shots"   # folder where pictures are saved
# THRESHOLD = 0.46           # smile score needed (use [ and ] to tune live)
# HOLD_SECONDS = 0.6         # how long you must keep smiling
# COOLDOWN = 3.0             # seconds before another shot can be taken
# DISPLAY_SCALE = 0.9        # window size
# MODE = "CAMERA"            # "CAMERA" = webcam photo, "SCREEN" = full desktop screenshot
# CAM_INDEX = 0
# # --------------------------------------------------------------------------

# try:
#     import pyautogui
# except Exception:
#     pyautogui = None

# mp_face = mp.solutions.face_mesh

# # Landmark ids: mouth corners and left/right face edges
# MOUTH_L, MOUTH_R = 61, 291
# FACE_L, FACE_R = 234, 454

# CYAN = (255, 229, 0)
# GREEN = (120, 255, 120)
# WHITE = (255, 255, 255)
# DARK = (25, 20, 15)


# def smile_score(lm, w, h):
#     """Mouth width divided by face width. Grows when you smile."""
#     p = lambda i: np.array([lm[i].x * w, lm[i].y * h])
#     mouth = np.linalg.norm(p(MOUTH_L) - p(MOUTH_R))
#     face = np.linalg.norm(p(FACE_L) - p(FACE_R))
#     return mouth / face if face > 0 else 0.0


# def panel(img, x1, y1, x2, y2, alpha=0.55):
#     """Translucent dark rectangle."""
#     roi = img[y1:y2, x1:x2]
#     overlay = np.full_like(roi, DARK)
#     img[y1:y2, x1:x2] = cv2.addWeighted(overlay, alpha, roi, 1 - alpha, 0)


# def save_shot(clean_frame, mode):
#     os.makedirs(SAVE_DIR, exist_ok=True)
#     name = datetime.now().strftime("smile_%Y%m%d_%H%M%S.png")
#     path = os.path.join(SAVE_DIR, name)
#     if mode == "SCREEN" and pyautogui is not None:
#         pyautogui.screenshot().save(path)
#     else:
#         cv2.imwrite(path, clean_frame)
#     return path


# def main():
#     global THRESHOLD, MODE
#     cap = cv2.VideoCapture(CAM_INDEX)
#     if not cap.isOpened():
#         print("Could not open webcam.")
#         return

#     face_mesh = mp_face.FaceMesh(max_num_faces=1, refine_landmarks=False,
#                                  min_detection_confidence=0.6,
#                                  min_tracking_confidence=0.6)

#     smile_start = None
#     last_shot = 0.0
#     flash_until = 0.0
#     last_path = ""
#     count = 0
#     smoothed = 0.0

#     while True:
#         ok, frame = cap.read()
#         if not ok:
#             break
#         frame = cv2.flip(frame, 1)
#         clean = frame.copy()              # saved photo has no HUD on it
#         h, w = frame.shape[:2]
#         now = time.time()

#         res = face_mesh.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
#         face_found = bool(res.multi_face_landmarks)
#         smiling = False

#         if face_found:
#             lm = res.multi_face_landmarks[0].landmark
#             raw = smile_score(lm, w, h)
#             smoothed = 0.6 * smoothed + 0.4 * raw   # reduce jitter
#             smiling = smoothed >= THRESHOLD

#             # mouth corners + face bounding box
#             xs = [int(l.x * w) for l in lm]
#             ys = [int(l.y * h) for l in lm]
#             x1, x2, y1, y2 = min(xs), max(xs), min(ys), max(ys)
#             col = GREEN if smiling else CYAN
#             L = 22
#             for (cx, cy, dx, dy) in [(x1, y1, 1, 1), (x2, y1, -1, 1),
#                                      (x1, y2, 1, -1), (x2, y2, -1, -1)]:
#                 cv2.line(frame, (cx, cy), (cx + dx * L, cy), col, 3)
#                 cv2.line(frame, (cx, cy), (cx, cy + dy * L), col, 3)
#             for i in (MOUTH_L, MOUTH_R):
#                 cv2.circle(frame, (int(lm[i].x * w), int(lm[i].y * h)), 5, col, -1)
#         else:
#             smoothed = 0.0

#         # ---- hold-to-capture logic ----
#         progress = 0.0
#         ready = (now - last_shot) > COOLDOWN
#         if smiling and ready:
#             if smile_start is None:
#                 smile_start = now
#             progress = min((now - smile_start) / HOLD_SECONDS, 1.0)
#             if progress >= 1.0:
#                 last_path = save_shot(clean, MODE)
#                 last_shot = now
#                 flash_until = now + 0.25
#                 count += 1
#                 smile_start = None
#                 print("Saved:", last_path)
#         else:
#             smile_start = None

#         # ---- HUD ----
#         panel(frame, 0, 0, w, 56)
#         cv2.putText(frame, "SMILE CAPTURE", (16, 36),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.8, CYAN, 2, cv2.LINE_AA)
#         cv2.putText(frame, f"MODE: {MODE}   SHOTS: {count}", (w - 300, 36),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.6, WHITE, 1, cv2.LINE_AA)

#         # smile meter (left side, vertical)
#         mx, my, mh = 24, 110, h - 220
#         panel(frame, mx - 12, my - 30, mx + 40, my + mh + 30)
#         lo, hi = 0.35, 0.60
#         level = np.clip((smoothed - lo) / (hi - lo), 0, 1)
#         cv2.rectangle(frame, (mx, my), (mx + 16, my + mh), (90, 90, 90), 1)
#         fill_top = int(my + mh * (1 - level))
#         cv2.rectangle(frame, (mx, fill_top), (mx + 16, my + mh),
#                       GREEN if smiling else CYAN, -1)
#         ty = int(my + mh * (1 - np.clip((THRESHOLD - lo) / (hi - lo), 0, 1)))
#         cv2.line(frame, (mx - 8, ty), (mx + 24, ty), (80, 80, 255), 2)
#         cv2.putText(frame, "SMILE", (mx - 8, my + mh + 22),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.4, WHITE, 1, cv2.LINE_AA)

#         # status text + progress ring
#         if not face_found:
#             status, scol = "NO FACE DETECTED", (80, 80, 255)
#         elif not ready:
#             status, scol = "SAVED!  cooling down...", GREEN
#         elif smiling:
#             status, scol = "HOLD IT...", GREEN
#         else:
#             status, scol = "SMILE TO TAKE A PHOTO", WHITE
#         (tw, _), _ = cv2.getTextSize(status, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)
#         panel(frame, w // 2 - tw // 2 - 16, h - 70, w // 2 + tw // 2 + 16, h - 22)
#         cv2.putText(frame, status, (w // 2 - tw // 2, h - 38),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.8, scol, 2, cv2.LINE_AA)

#         if progress > 0:
#             cv2.ellipse(frame, (w - 60, 120), (32, 32), -90, 0,
#                         int(360 * progress), GREEN, 5, cv2.LINE_AA)

#         cv2.putText(frame, f"thr {THRESHOLD:.2f}   [ ] adjust   m mode   q quit",
#                     (16, h - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.4, WHITE, 1, cv2.LINE_AA)

#         # white flash on capture
#         if now < flash_until:
#             frame = cv2.addWeighted(frame, 0.4, np.full_like(frame, 255), 0.6, 0)

#         out = cv2.resize(frame, None, fx=DISPLAY_SCALE, fy=DISPLAY_SCALE)
#         cv2.imshow("Smile Capture", out)

#         key = cv2.waitKey(1) & 0xFF
#         if key == ord("q"):
#             break
#         elif key == ord("["):
#             THRESHOLD = max(0.35, THRESHOLD - 0.01)
#         elif key == ord("]"):
#             THRESHOLD = min(0.60, THRESHOLD + 0.01)
#         elif key == ord("m"):
#             if MODE == "CAMERA" and pyautogui is not None:
#                 MODE = "SCREEN"
#             else:
#                 MODE = "CAMERA"

#     cap.release()
#     cv2.destroyAllWindows()


# if __name__ == "__main__":
#     main()








"""
Smile Capture v2 - takes a picture automatically when you smile (no teeth needed).

Install:   pip install opencv-python mediapipe==0.10.11 protobuf==4.25.3 numpy
Optional:  pip install pyautogui      (only for full-screen screenshot mode)

How it detects a closed-mouth smile:
  1. At start it learns YOUR neutral face (keep a relaxed face for ~1.5 seconds).
  2. Then it watches two things: the mouth getting WIDER and the mouth corners
     LIFTING above the middle of your lips. A small closed smile changes both.

Keys:  q = quit   c = recalibrate neutral face   [ / ] = more / less sensitive
       m = toggle CAMERA / SCREEN mode
"""

import os
import time
from datetime import datetime
import cv2
import mediapipe as mp
import numpy as np

SAVE_DIR = "smile_shots"   
THRESHOLD = 0.05           
                           
LIFT_WEIGHT = 1.5          # how much corner-lift counts compared to mouth width
HOLD_SECONDS = 0.6         # how long you must keep smiling
COOLDOWN = 3.0             # seconds before another shot can be taken
DISPLAY_SCALE = 1.1        # window size (a little larger than before)
CALIB_FRAMES = 40          # frames used to learn your neutral face
MODE = "CAMERA"            # "CAMERA" = webcam photo, "SCREEN" = full desktop screenshot
CAM_INDEX = 0
# --------------------------------------------------------------------------

try:
    import pyautogui
except Exception:
    pyautogui = None

mp_face = mp.solutions.face_mesh

# Landmark ids
MOUTH_L, MOUTH_R = 61, 291      # mouth corners
LIP_TOP, LIP_BOT = 13, 14       # inner lip centre
FACE_L, FACE_R = 234, 454       # face edges

CYAN = (255, 229, 0)
GREEN = (120, 255, 120)
RED = (80, 80, 255)
WHITE = (255, 255, 255)
DARK = (25, 20, 15)


def smile_score(lm, w, h):
    """
    Combines mouth width and mouth-corner lift, both measured relative to the
    face width and along the face's own tilt, so it works at any distance
    and head angle. Works for closed-mouth smiles.
    """
    p = lambda i: np.array([lm[i].x * w, lm[i].y * h])
    left, right = p(FACE_L), p(FACE_R)
    face_w = np.linalg.norm(right - left)
    if face_w == 0:
        return 0.0
    u = (right - left) / face_w            # face "horizontal" direction
    up = np.array([u[1], -u[0]])           # face "up" direction

    mouth_w = abs(np.dot(p(MOUTH_R) - p(MOUTH_L), u)) / face_w
    corners = (p(MOUTH_L) + p(MOUTH_R)) / 2
    lip_mid = (p(LIP_TOP) + p(LIP_BOT)) / 2
    lift = np.dot(corners - lip_mid, up) / face_w   # positive = corners above lips
    return mouth_w + LIFT_WEIGHT * lift


def panel(img, x1, y1, x2, y2, alpha=0.55):
    """Translucent dark rectangle."""
    roi = img[y1:y2, x1:x2]
    overlay = np.full_like(roi, DARK)
    img[y1:y2, x1:x2] = cv2.addWeighted(overlay, alpha, roi, 1 - alpha, 0)


def save_shot(clean_frame, mode):
    os.makedirs(SAVE_DIR, exist_ok=True)
    name = datetime.now().strftime("smile_%Y%m%d_%H%M%S.png")
    path = os.path.join(SAVE_DIR, name)
    if mode == "SCREEN" and pyautogui is not None:
        pyautogui.screenshot().save(path)
    else:
        cv2.imwrite(path, clean_frame)
    return path


def main():
    global THRESHOLD, MODE
    cap = cv2.VideoCapture(CAM_INDEX)
    if not cap.isOpened():
        print("Could not open webcam.")
        return

    face_mesh = mp_face.FaceMesh(max_num_faces=1, refine_landmarks=False,
                                 min_detection_confidence=0.6,
                                 min_tracking_confidence=0.6)

    smile_start = None
    last_shot = 0.0
    flash_until = 0.0
    count = 0
    smoothed = None
    baseline = None
    calib_vals = []

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frame = cv2.flip(frame, 1)
        clean = frame.copy()              # saved photo has no HUD on it
        h, w = frame.shape[:2]
        now = time.time()

        res = face_mesh.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        face_found = bool(res.multi_face_landmarks)
        smiling = False
        delta = 0.0
        calibrating = baseline is None

        if face_found:
            lm = res.multi_face_landmarks[0].landmark
            raw = smile_score(lm, w, h)
            smoothed = raw if smoothed is None else 0.6 * smoothed + 0.4 * raw

            if calibrating:
                calib_vals.append(raw)
                if len(calib_vals) >= CALIB_FRAMES:
                    baseline = float(np.mean(calib_vals))
                    calibrating = False
            else:
                delta = smoothed - baseline
                smiling = delta >= THRESHOLD

            # face bounding corners + mouth corner dots
            xs = [int(l.x * w) for l in lm]
            ys = [int(l.y * h) for l in lm]
            x1, x2, y1, y2 = min(xs), max(xs), min(ys), max(ys)
            col = GREEN if smiling else CYAN
            L = 22
            for (cx, cy, dx, dy) in [(x1, y1, 1, 1), (x2, y1, -1, 1),
                                     (x1, y2, 1, -1), (x2, y2, -1, -1)]:
                cv2.line(frame, (cx, cy), (cx + dx * L, cy), col, 3)
                cv2.line(frame, (cx, cy), (cx, cy + dy * L), col, 3)
            for i in (MOUTH_L, MOUTH_R):
                cv2.circle(frame, (int(lm[i].x * w), int(lm[i].y * h)), 5, col, -1)
        else:
            smoothed = None

        # ---- hold-to-capture logic ----
        progress = 0.0
        ready = (now - last_shot) > COOLDOWN
        if smiling and ready:
            if smile_start is None:
                smile_start = now
            progress = min((now - smile_start) / HOLD_SECONDS, 1.0)
            if progress >= 1.0:
                path = save_shot(clean, MODE)
                last_shot = now
                flash_until = now + 0.25
                count += 1
                smile_start = None
                print("Saved:", path)
        else:
            smile_start = None

        # ---- HUD ----
        panel(frame, 0, 0, w, 56)
        cv2.putText(frame, "SMILE CAPTURE", (16, 36),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, CYAN, 2, cv2.LINE_AA)
        cv2.putText(frame, f"MODE: {MODE}   SHOTS: {count}", (w - 300, 36),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, WHITE, 1, cv2.LINE_AA)

        # smile meter (left side, vertical) - shows how far above neutral you are
        mx, my, mh = 24, 110, h - 220
        panel(frame, mx - 12, my - 30, mx + 40, my + mh + 30)
        lo, hi = -0.02, 0.15
        level = float(np.clip((delta - lo) / (hi - lo), 0, 1))
        cv2.rectangle(frame, (mx, my), (mx + 16, my + mh), (90, 90, 90), 1)
        fill_top = int(my + mh * (1 - level))
        cv2.rectangle(frame, (mx, fill_top), (mx + 16, my + mh),
                      GREEN if smiling else CYAN, -1)
        ty = int(my + mh * (1 - np.clip((THRESHOLD - lo) / (hi - lo), 0, 1)))
        cv2.line(frame, (mx - 8, ty), (mx + 24, ty), RED, 2)
        cv2.putText(frame, "SMILE", (mx - 8, my + mh + 22),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, WHITE, 1, cv2.LINE_AA)

        # status text
        if not face_found:
            status, scol = "NO FACE DETECTED", RED
        elif calibrating:
            status, scol = "KEEP A RELAXED, NEUTRAL FACE...", CYAN
        elif not ready:
            status, scol = "SAVED!  cooling down...", GREEN
        elif smiling:
            status, scol = "HOLD IT...", GREEN
        else:
            status, scol = "SMILE TO TAKE A PHOTO", WHITE
        (tw, _), _ = cv2.getTextSize(status, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)
        panel(frame, w // 2 - tw // 2 - 16, h - 70, w // 2 + tw // 2 + 16, h - 22)
        cv2.putText(frame, status, (w // 2 - tw // 2, h - 38),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, scol, 2, cv2.LINE_AA)

        # progress ring (calibration = cyan, smile hold = green)
        if calibrating and calib_vals:
            frac = min(len(calib_vals) / CALIB_FRAMES, 1.0)
            cv2.ellipse(frame, (w - 60, 120), (32, 32), -90, 0,
                        int(360 * frac), CYAN, 5, cv2.LINE_AA)
        elif progress > 0:
            cv2.ellipse(frame, (w - 60, 120), (32, 32), -90, 0,
                        int(360 * progress), GREEN, 5, cv2.LINE_AA)

        cv2.putText(frame, f"sens {THRESHOLD:.3f}  [ ] adjust  c recalibrate  m mode  q quit",
                    (16, h - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.4, WHITE, 1, cv2.LINE_AA)

        # white flash on capture
        if now < flash_until:
            frame = cv2.addWeighted(frame, 0.4, np.full_like(frame, 255), 0.6, 0)

        out = cv2.resize(frame, None, fx=DISPLAY_SCALE, fy=DISPLAY_SCALE)
        cv2.imshow("Smile Capture", out)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        elif key == ord("c"):
            baseline, calib_vals, smoothed = None, [], None
        elif key == ord("["):      # more sensitive (smaller smile triggers)
            THRESHOLD = max(0.01, THRESHOLD - 0.005)
        elif key == ord("]"):      # less sensitive
            THRESHOLD = min(0.15, THRESHOLD + 0.005)
        elif key == ord("m"):
            if MODE == "CAMERA" and pyautogui is not None:
                MODE = "SCREEN"
            else:
                MODE = "CAMERA"

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()