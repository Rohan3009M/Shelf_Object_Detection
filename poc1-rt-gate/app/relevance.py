from ultralytics import YOLO
import numpy as np

class ShelfFridgeDetector:
    def __init__(self, model_path: str, conf_thr: float = 0.4):
        self.model = YOLO(model_path)
        self.conf_thr = conf_thr

    def detect(self, img_bgr: np.ndarray):
        """
        Returns:
          present: bool
          best_conf: float
          best_bbox: [x1,y1,x2,y2] or None
          coverage_pct: float (bbox_area / image_area)
        """
        h, w = img_bgr.shape[:2]
        image_area = float(h * w)

        res = self.model.predict(img_bgr, verbose=False)[0]
        if res.boxes is None or len(res.boxes) == 0:
            return False, 0.0, None, 0.0

        best_conf = 0.0
        best_bbox = None

        for b in res.boxes:
            conf = float(b.conf.item())
            if conf < self.conf_thr:
                continue
            x1, y1, x2, y2 = [float(v) for v in b.xyxy[0].tolist()]
            if conf > best_conf:
                best_conf = conf
                best_bbox = [x1, y1, x2, y2]

        if best_bbox is None:
            return False, 0.0, None, 0.0

        x1, y1, x2, y2 = best_bbox
        bbox_area = max(0.0, x2 - x1) * max(0.0, y2 - y1)
        coverage_pct = (bbox_area / image_area) if image_area > 0 else 0.0

        return True, best_conf, best_bbox, coverage_pct
