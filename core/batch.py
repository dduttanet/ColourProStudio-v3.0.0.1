import os, glob, cv2, numpy as np
from core.color_engine import auto_correct
from core.scene_detect import detect_scene

def process_batch(folder, harmony=True, progress_cb=None):
    exts = ("*.jpg", "*.jpeg", "*.png", "*.webp", "*.JPG", "*.JPEG")
    files = []
    for e in exts:
        files.extend(glob.glob(os.path.join(folder, e)))
    files.sort()
    total = len(files)
    if total == 0:
        return
    for i, f in enumerate(files):
        scene = detect_scene(f)
        auto_correct(f, scene)
        if progress_cb:
            progress_cb(int((i + 1) / total * 100))
    if harmony:
        harmonize_outputs()

def harmonize_outputs(out_dir="output"):
    files = glob.glob(os.path.join(out_dir, "corrected_*"))
    if not files:
        return
    imgs = [cv2.imread(f) for f in files]
    target = np.mean([cv2.cvtColor(im, cv2.COLOR_BGR2LAB)[..., 0].mean() for im in imgs])
    for f, im in zip(files, imgs):
        lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype("float32")
        shift = target - lab[..., 0].mean()
        lab[..., 0] = (lab[..., 0] + shift).clip(0, 255)
        fixed = cv2.cvtColor(lab.astype("uint8"), cv2.COLOR_LAB2BGR)
        cv2.imwrite(f, fixed)