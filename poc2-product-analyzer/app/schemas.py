from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class Detection(BaseModel):
    cls: str
    conf: float
    bbox: List[float]   # [x1,y1,x2,y2] in pixels

class AnalyzeResponse(BaseModel):
    present: bool
    confidence: float
    detections: List[Detection]
    metrics: Dict[str, Any]
    latency_ms: int
