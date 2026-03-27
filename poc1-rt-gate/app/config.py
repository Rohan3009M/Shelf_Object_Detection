# from pydantic import BaseModel

# class Settings(BaseModel):
#     blur_thr: float = 120.0        # Laplacian variance threshold
#     dark_thr: float = 45.0         # mean grayscale threshold
#     bright_thr: float = 220.0      # mean grayscale threshold
#     min_width: int = 640
#     min_height: int = 480

# settings = Settings()


from pydantic import BaseModel

class Settings(BaseModel):
    # quality thresholds
    blur_thr: float = 120.0
    dark_thr: float = 45.0
    bright_thr: float = 220.0
    min_width: int = 640
    min_height: int = 480

    # relevance (YOLO) thresholds
    yolo_model_path: str = "models/shelf_fridge_yolov8n.pt"
    shelf_conf_thr: float = 0.4
    min_coverage_pct: float = 0.12   # 12% of image area

settings = Settings()
