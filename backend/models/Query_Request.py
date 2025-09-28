from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class QueryRequest(BaseModel):
    prompt: str
    data: List[Dict[str, Any]]
    history: Optional[List[Dict[str, Any]]] = []  # Optional history
