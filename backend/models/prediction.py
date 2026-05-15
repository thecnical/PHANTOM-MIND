"""
PHANTOM MIND v2.0 - Prediction Models
Pydantic models for attack prediction data
"""

from pydantic import BaseModel
from typing import List, Optional


class ActionPrediction(BaseModel):
    """Single action prediction"""
    action: str
    confidence: float
    reasoning: Optional[str] = None
    validated: bool = False
    validation_score: Optional[float] = None


class Prediction(BaseModel):
    """Attack prediction model"""
    attacker_id: str
    predictions: List[ActionPrediction]
    classification: str
    generated_at: str
    horizon_minutes: int
    validated: bool = False
    validated_at: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "attacker_id": "attacker_123",
                "predictions": [
                    {
                        "action": "random_port_scan",
                        "confidence": 0.85,
                        "reasoning": "SCRIPT_KIDDIE typically performs random port scans"
                    }
                ],
                "classification": "SCRIPT_KIDDIE",
                "generated_at": "2026-01-01T00:00:00",
                "horizon_minutes": 30,
                "validated": False
            }
        }
