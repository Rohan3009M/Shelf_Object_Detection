# from pydantic import BaseModel
# from typing import List, Dict, Any

# class ValidateResponse(BaseModel):
#     accept: bool
#     reasons: List[str]
#     metrics: Dict[str, Any]
#     latency_ms: int
    

from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class ValidateResponse(BaseModel):
    accept: bool
    reasons: List[str]
    metrics: Dict[str, Any]
    latency_ms: int
