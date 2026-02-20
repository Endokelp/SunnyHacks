from pydantic import BaseModel
from typing import List, Optional
from src.ml.schema import MotifType

class MarginaliaBase(BaseModel):
    folio_id: int
    bbox_x: int
    bbox_y: int
    bbox_w: int
    bbox_h: int
    det_conf: float
    crop_path: Optional[str] = None

class MarginaliaResponse(MarginaliaBase):
    id: int
    ms_id: str
    folio_number: str
    title: str
    date_min: Optional[int] = None
    date_max: Optional[int] = None
    origin_place: Optional[str] = None
    lat: Optional[float] = None
    lon: Optional[float] = None
    motif_type: Optional[MotifType] = None
    class_conf: Optional[float] = None
    image_url: Optional[str] = None

class TimelinePoint(BaseModel):
    century: int
    motif_type: MotifType
    count: int

class GeographicPoint(BaseModel):
    origin_place: str
    lat: float
    lon: float
    motif_type: MotifType
    count: int

class StatsResponse(BaseModel):
    manuscripts: int
    folios: int
    marginalia: int
