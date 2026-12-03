import cv2, numpy as np

def detect_scene(image_path):
    img = cv2.imread(image_path)
    if img is None:
        return "unknown"
    img_small = cv2.resize(img, (256, 256))
    hsv = cv2.cvtColor(img_small, cv2.COLOR_BGR2HSV)
    brightness = hsv[..., 2].mean()

    skin = cv2.inRange(hsv, (0, 40, 80), (25, 255, 255))
    skin_ratio = np.count_nonzero(skin) / (256 * 256)

    sky = cv2.inRange(hsv, (90, 30, 120), (140, 255, 255))
    sky_ratio = np.count_nonzero(sky) / (256 * 256)

    if sky_ratio > 0.15:
        return "outdoor"
    if skin_ratio > 0.25:
        return "portrait"
    if skin_ratio > 0.12:
        return "group"
    if brightness < 80:
        return "indoor"
    return "unknown"