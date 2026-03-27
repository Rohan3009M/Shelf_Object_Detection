from pydantic import BaseModel

class Settings(BaseModel):
    model_path: str = "models/hector_product_yolov8n.pt"
    conf_thr: float = 0.5
    iou_thr: float = 0.5

settings = Settings()
