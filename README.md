# smile_capture

Smile Capture v2 - takes a picture automatically when you smile (no teeth needed).

Install:   pip install opencv-python mediapipe==0.10.11 protobuf==4.25.3 numpy
Optional:  pip install pyautogui      (only for full-screen screenshot mode)

How it detects a closed-mouth smile:
  1. At start it learns YOUR neutral face (keep a relaxed face for ~1.5 seconds).
  2. Then it watches two things: the mouth getting WIDER and the mouth corners
     LIFTING above the middle of your lips. A small closed smile changes both.

Keys:  q = quit   c = recalibrate neutral face   [ / ] = more / less sensitive
       m = toggle CAMERA / SCREEN mode
