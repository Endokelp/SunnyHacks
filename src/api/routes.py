from fastapi import APIRouter, Depends, Query, Request
from typing import List, Optional
from .models import MarginaliaResponse, TimelinePoint, GeographicPoint, StatsResponse
from .dependencies import get_db
from src.data.storage import DatabaseManager

router = APIRouter()

@router.get("/manuscripts")
async def list_manuscripts(db: DatabaseManager = Depends(get_db)):
    return db.get_all_manuscripts()

@router.get("/marginalia", response_model=List[MarginaliaResponse])
async def list_marginalia(
    request: Request,
    motif_type: Optional[str] = None,
    motif: Optional[str] = None,
    date_min: Optional[int] = None,
    date_max: Optional[int] = None,
    db: DatabaseManager = Depends(get_db)
):
    # Support both 'motif_type' and 'motif' query params
    effective_motif = motif_type or motif
    results = db.get_marginalia_with_filters(effective_motif, date_min, date_max)
    
    # Transform crop_path to absolute URL
    base_url = str(request.base_url).rstrip('/')
    for r in results:
        if r.get('crop_path'):
            # crop_path is like 'data/images_e2e/crops/37/crop_0.jpg'
            # Backend serves data/images_e2e at /images_e2e
            path = r['crop_path'].replace('\\', '/')
            path = path.replace('data/images_e2e/', '')
            r['image_url'] = f"{base_url}/images_e2e/{path}"
        else:
            r['image_url'] = None
    return results

@router.get("/analytics/timeline", response_model=List[TimelinePoint])
async def get_timeline(db: DatabaseManager = Depends(get_db)):
    return db.get_analytics_timeline()

@router.get("/analytics/geographic", response_model=List[GeographicPoint])
async def get_geographic(db: DatabaseManager = Depends(get_db)):
    return db.get_analytics_geographic()

@router.get("/stats", response_model=StatsResponse)
async def get_stats(db: DatabaseManager = Depends(get_db)):
    return {
        "manuscripts": db.count_manuscripts(),
        "folios": db.count_folios(),
        "marginalia": db.count_marginalia()
    }
