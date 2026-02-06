"""
Parcel API routes.
"""
from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from geoalchemy2.functions import ST_AsGeoJSON, ST_Envelope, ST_MakeEnvelope, ST_Intersects, ST_X, ST_Y

from ..database import get_db, SessionLocal
from ..models.parcel import Parcel
from ..models.land_record import LandRecord
from ..models.discrepancy import Discrepancy
from ..schemas.parcel import (
    ParcelResponse, ParcelCreate, ParcelGeoJSON, 
    ParcelFeatureCollection, BoundingBox
)

router = APIRouter(prefix="/parcels", tags=["Parcels"])


@router.get("/", response_model=List[ParcelResponse])
def list_parcels(
    village_code: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db)
):
    """List all parcels with optional village filter."""
    query = db.query(Parcel)
    
    if village_code:
        query = query.filter(Parcel.village_code == village_code)
    
    parcels = query.offset(skip).limit(limit).all()
    return parcels


@router.get("/geojson")
def get_parcels_geojson(village_code: Optional[str] = None):
    """Get all parcels as GeoJSON FeatureCollection with discrepancy info."""
    import json
    import os

    # Always use DB to get accurate discrepancy status
    try:
        db = SessionLocal()
        try:
            # Query parcels
            parcel_query = db.query(Parcel)
            if village_code:
                parcel_query = parcel_query.filter(Parcel.village_code == village_code)
            parcels = parcel_query.all()
            
            # Get all discrepancies keyed by plot_id for quick lookup
            discrepancy_query = db.query(Discrepancy)
            if village_code:
                discrepancy_query = discrepancy_query.filter(Discrepancy.village_code == village_code)
            discrepancies = discrepancy_query.all()
            
            # Create lookup dict: plot_id -> discrepancy info
            discrepancy_map = {}
            for d in discrepancies:
                if d.plot_id not in discrepancy_map:
                    discrepancy_map[d.plot_id] = {
                        "has_discrepancy": True,
                        "discrepancy_type": d.discrepancy_type.value if d.discrepancy_type else "unknown",
                        "discrepancy_severity": d.severity.value if d.severity else "minor",
                        "discrepancy_status": d.status.value if d.status else "open",
                        "discrepancy_explanation": d.explanation
                    }
            
            # Get land records for owner info
            record_query = db.query(LandRecord).filter(LandRecord.is_current == True)
            records = record_query.all()
            record_map = {r.plot_id: r for r in records}
            
            features = []
            for p in parcels:
                geo_feature = p.to_geojson_feature()
                
                # Add land record info
                record = record_map.get(p.plot_id)
                if record:
                    geo_feature["properties"]["owner_name_hi"] = record.owner_name_hindi
                    geo_feature["properties"]["owner_name_en"] = record.owner_name_english
                    geo_feature["properties"]["father_name_hi"] = record.father_name_hindi
                    geo_feature["properties"]["father_name_en"] = record.father_name_english
                    geo_feature["properties"]["recorded_area_sqm"] = record.recorded_area_sqm
                    geo_feature["properties"]["khata_number"] = record.khata_number
                    geo_feature["properties"]["khasra_number"] = record.khatauni_number
                    
                    # Calculate area difference if both areas exist
                    if record.recorded_area_sqm and p.computed_area_sqm:
                        area_diff = record.recorded_area_sqm - p.computed_area_sqm
                        geo_feature["properties"]["area_difference_sqm"] = round(area_diff, 2)
                
                # Add discrepancy info
                disc_info = discrepancy_map.get(p.plot_id)
                if disc_info:
                    geo_feature["properties"]["has_discrepancy"] = True
                    geo_feature["properties"]["discrepancy_type"] = disc_info["discrepancy_type"]
                    geo_feature["properties"]["discrepancy_severity"] = disc_info["discrepancy_severity"]
                    geo_feature["properties"]["discrepancy_status"] = disc_info["discrepancy_status"]
                    geo_feature["properties"]["discrepancy_explanation"] = disc_info["discrepancy_explanation"]
                    geo_feature["properties"]["severity"] = disc_info["discrepancy_severity"]  # For frontend compat
                else:
                    geo_feature["properties"]["has_discrepancy"] = False
                
                features.append(geo_feature)
            
            return {"type": "FeatureCollection", "features": features}
        finally:
            db.close()
    except Exception as e:
        # Fallback to empty if DB fails
        print(f"Error loading parcels: {e}")
        return {"type": "FeatureCollection", "features": []}




@router.get("/bbox")
def get_parcels_in_bbox(
    min_lon: float = Query(..., ge=-180, le=180),
    min_lat: float = Query(..., ge=-90, le=90),
    max_lon: float = Query(..., ge=-180, le=180),
    max_lat: float = Query(..., ge=-90, le=90),
    db: Session = Depends(get_db)
):
    """Get parcels within a bounding box."""
    bbox = ST_MakeEnvelope(min_lon, min_lat, max_lon, max_lat, 4326)
    
    parcels = db.query(Parcel).filter(
        ST_Intersects(Parcel.geometry, bbox)
    ).all()
    
    features = [p.to_geojson_feature() for p in parcels]
    
    return {
        "type": "FeatureCollection",
        "features": features,
        "bbox": [min_lon, min_lat, max_lon, max_lat]
    }


@router.get("/{parcel_id}", response_model=ParcelResponse)
def get_parcel(parcel_id: UUID, db: Session = Depends(get_db)):
    """Get a single parcel by ID."""
    parcel = db.query(Parcel).filter(Parcel.id == parcel_id).first()
    if not parcel:
        raise HTTPException(status_code=404, detail="Parcel not found")
    return parcel


@router.get("/{parcel_id}/geojson")
def get_parcel_geojson(parcel_id: UUID, db: Session = Depends(get_db)):
    """Get a parcel as GeoJSON Feature."""
    parcel = db.query(Parcel).filter(Parcel.id == parcel_id).first()
    if not parcel:
        raise HTTPException(status_code=404, detail="Parcel not found")
    return parcel.to_geojson_feature()


@router.get("/{parcel_id}/records")
def get_parcel_records(parcel_id: UUID, db: Session = Depends(get_db)):
    """Get land records linked to a parcel."""
    parcel = db.query(Parcel).filter(Parcel.id == parcel_id).first()
    if not parcel:
        raise HTTPException(status_code=404, detail="Parcel not found")
    
    records = db.query(LandRecord).filter(
        LandRecord.plot_id == parcel.plot_id,
        LandRecord.is_current == True
    ).all()
    
    return [r.to_dict() for r in records]


@router.get("/by-plot/{plot_id}")
def get_parcel_by_plot_id(plot_id: str, db: Session = Depends(get_db)):
    """Get a parcel by plot ID."""
    parcel = db.query(Parcel).filter(Parcel.plot_id == plot_id).first()
    if not parcel:
        raise HTTPException(status_code=404, detail="Parcel not found")
    return parcel.to_geojson_feature()
