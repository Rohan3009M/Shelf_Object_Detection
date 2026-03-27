import cv2
import numpy as np
from typing import Tuple, List, Dict, Any

def blur_score_laplacian(img_bgr: np.ndarray) -> float:
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    return float(cv2.Laplacian(gray, cv2.CV_64F).var())

def brightness_mean(img_bgr: np.ndarray) -> float:
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    return float(np.mean(gray))

def resolution_ok(img_bgr: np.ndarray, min_w: int, min_h: int) -> bool:
    h, w = img_bgr.shape[:2]
    return (w >= min_w) and (h >= min_h)

def validate_image_basic(
    img_bgr: np.ndarray,
    blur_thr: float,
    dark_thr: float,
    bright_thr: float,
    min_w: int,
    min_h: int
) -> Tuple[bool, List[str], Dict[str, Any]]:
    reasons: List[str] = []
    metrics: Dict[str, Any] = {}

    h, w = img_bgr.shape[:2]
    metrics["width"] = w
    metrics["height"] = h

    if not resolution_ok(img_bgr, min_w, min_h):
        reasons.append("low_resolution")

    blur = blur_score_laplacian(img_bgr)
    metrics["blur_score"] = blur
    if blur < blur_thr:
        reasons.append("blur")

    br = brightness_mean(img_bgr)
    metrics["brightness_mean"] = br
    if br < dark_thr:
        reasons.append("too_dark")
    elif br > bright_thr:
        reasons.append("too_bright")

    accept = len(reasons) == 0
    return accept, reasons, metrics
