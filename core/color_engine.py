import os, cv2, numpy as np

PRESETS = {
    "portrait": {"gamma": 1.02, "saturation": 1.05},
    "group":    {"gamma": 1.00, "saturation": 1.02},
    "outdoor":  {"gamma": 0.98, "saturation": 1.10},
    "indoor":   {"gamma": 1.05, "saturation": 1.02},
    "bride":    {"gamma": 1.03, "saturation": 1.08},
    "unknown":  {"gamma": 1.00, "saturation": 1.03},
}

def gray_world_balance(img):
    b, g, r = cv2.split(img.astype("float32"))
    mb, mg, mr = b.mean(), g.mean(), r.mean()
    gray = (mb + mg + mr) / 3
    b, g, r = b * (gray / mb), g * (gray / mg), r * (gray / mr)
    return cv2.merge([b, g, r]).clip(0, 255).astype("uint8")

def apply_gamma(img, gamma):
    inv = 1.0 / gamma
    table = np.array([((i / 255.0) ** inv) * 255 for i in range(256)], dtype="uint8")
    return cv2.LUT(img, table)

def boost_saturation(img, factor):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype("float32")
    hsv[..., 1] = (hsv[..., 1] * factor).clip(0, 255)
    return cv2.cvtColor(hsv.astype("uint8"), cv2.COLOR_HSV2BGR)

def auto_correct(image_path, scene="unknown"):
    img = cv2.imread(image_path)
    if img is None:
        return image_path
    preset = PRESETS.get(scene, PRESETS["unknown"])
    result = gray_world_balance(img)
    result = apply_gamma(result, preset["gamma"])
    result = boost_saturation(result, preset["saturation"])
    result = cv2.detailEnhance(result, sigma_s=10, sigma_r=0.15)
    out_dir = "output"
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "corrected_" + os.path.basename(image_path))
    cv2.imwrite(out, result)
    return out