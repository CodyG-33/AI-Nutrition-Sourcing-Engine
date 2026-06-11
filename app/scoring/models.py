from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class Citation(BaseModel):
    id: str
    text: str
    url: Optional[str] = None

class ScoreComponent(BaseModel):
    score: float = Field(..., ge=0, le=100)
    reason: str
    citations: List[Citation] = []

class SourcingScoreResponse(BaseModel):
    product_name: str
    upc: Optional[str] = None
    overall_score: float = Field(..., ge=0, le=100)
    confidence_score: float = Field(..., ge=0, le=100)
    processing_level: ScoreComponent
    sourcing_quality: ScoreComponent
    nutrient_density: ScoreComponent
    fat_profile: ScoreComponent
    metadata: Dict[str, Any] = {}
