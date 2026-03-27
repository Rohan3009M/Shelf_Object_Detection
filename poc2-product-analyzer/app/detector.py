from ultralytics import YOLO
import numpy as np

class ProductDetector:
    def __init__(self, model_path: str, conf_thr: float = 0.5, iou_thr: float = 0.5):
        self.model = YOLO(model_path)
        self.conf_thr = conf_thr
        self.iou_thr = iou_thr

    def predict(self, img_bgr: np.ndarray):
        """
        Returns list of dicts: {cls, conf, bbox=[x1,y1,x2,y2]} in pixel coords
        """
        res = self.model.predict(
            img_bgr,
            conf=self.conf_thr,
            iou=self.iou_thr,
            verbose=False
        )[0]

        dets = []
        if res.boxes is None or len(res.boxes) == 0:
            return dets

        for b in res.boxes:
            conf = float(b.conf.item())
            if conf < self.conf_thr:
                continue
            x1, y1, x2, y2 = [float(v) for v in b.xyxy[0].tolist()]
            cls_id = int(b.cls.item())
            cls_name = self.model.names.get(cls_id, str(cls_id))
            dets.append({"cls": cls_name, "conf": conf, "bbox": [x1, y1, x2, y2]})
        return dets
