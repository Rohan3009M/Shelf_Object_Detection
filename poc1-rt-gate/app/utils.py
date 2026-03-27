import numpy as np
import cv2
from fastapi import UploadFile

async def read_image_bgr(file: UploadFile) -> np.ndarray:
    data = await file.read()
    arr = np.frombuffer(data, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("Invalid image bytes")
    return img
