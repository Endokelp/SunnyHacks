"""
Pydantic models and enums for the ML pipeline.
"""
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel


class MotifType(str, Enum):
    """Classification categories for medieval marginalia motifs."""
    DRAGON = "dragon"
    KNIGHT = "knight"
    HYBRID_CREATURE = "hybrid_creature"
    FLORA = "flora"
    FAUNA = "fauna"
    GROTESQUE = "grotesque"
    HUMAN_FIGURE = "human_figure"
    GEOMETRIC = "geometric"
    OTHER = "other"


class MarginaliaDetection(BaseModel):
    """A detected marginalia region on a folio page."""
    folio_id: Optional[int] = None
    bbox_x: int
    bbox_y: int
    bbox_w: int
    bbox_h: int
    confidence: float = 0.0
    crop_path: Optional[str] = None


class MotifClassification(BaseModel):
    """A classification result for a single marginalia crop."""
    marginalia_id: Optional[int] = None
    motif_type: MotifType = MotifType.OTHER
    confidence: float = 0.0
    model_version: str = "v0.1-pretrained"


class InferenceResult(BaseModel):
    """Combined detection + classification result for a single marginalia."""
    detection: MarginaliaDetection
    classifications: List[MotifClassification] = []

    @property
    def top_classification(self) -> Optional[MotifClassification]:
        """Return the highest-confidence classification, if any."""
        if not self.classifications:
            return None
        return max(self.classifications, key=lambda c: c.confidence)
