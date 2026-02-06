"""
Discrepancy API routes.
"""
from typing import Optional
from uuid import UUID
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import func

from ..database import get_db
from ..models.discrepancy import Discrepancy, DiscrepancyType, Severity, DiscrepancyStatus
from ..models.parcel import Parcel
from ..schemas.discrepancy import (
    DiscrepancyResponse, DiscrepancyUpdate, 
    DiscrepancyListResponse, DiscrepancyStats
)
from ..services.discrepancy_engine import DiscrepancyEngine

router = APIRouter(prefix="/discrepancies", tags=["Discrepancies"])


@router.get("/")
def list_discrepancies(
    village_code: Optional[str] = None,
    discrepancy_type: Optional[DiscrepancyType] = None,
    severity: Optional[Severity] = None,
    status: Optional[DiscrepancyStatus] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db)
):
    """List discrepancies with filters and pagination."""
    query = db.query(Discrepancy)
    
    if village_code:
        query = query.filter(Discrepancy.village_code == village_code)
    if discrepancy_type:
        query = query.filter(Discrepancy.discrepancy_type == discrepancy_type)
    if severity:
        query = query.filter(Discrepancy.severity == severity)
    if status:
        query = query.filter(Discrepancy.status == status)
    
    total = query.count()
    
    items = query.order_by(
        Discrepancy.severity.desc(),
        Discrepancy.detected_at.desc()
    ).offset((page - 1) * page_size).limit(page_size).all()
    
    # Get village names for discrepancies
    discrepancies = []
    for d in items:
        disc_dict = {
            "id": str(d.id),
            "plot_id": d.plot_id,
            "village_code": d.village_code,
            "village_name": None,
            "type": d.discrepancy_type.value if d.discrepancy_type else None,
            "severity": d.severity.value if d.severity else None,
            "status": d.status.value if d.status else None,
            "explanation": d.explanation,
            "explanation_hindi": d.explanation_hindi,
            "detected_at": d.detected_at.isoformat() if d.detected_at else None,
            "created_at": d.detected_at.isoformat() if d.detected_at else None,
            "resolved_at": d.resolved_at.isoformat() if d.resolved_at else None,
        }
        # Get village name from parcel
        if d.village_code:
            parcel = db.query(Parcel).filter(Parcel.village_code == d.village_code).first()
            if parcel:
                disc_dict["village_name"] = parcel.village_name
        discrepancies.append(disc_dict)
    
    return {
        "discrepancies": discrepancies,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.get("/stats", response_model=DiscrepancyStats)
def get_discrepancy_stats(
    village_code: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get statistical summary of discrepancies."""
    query = db.query(Discrepancy)
    
    if village_code:
        query = query.filter(Discrepancy.village_code == village_code)
    
    total = query.count()
    
    # By severity
    severity_counts = db.query(
        Discrepancy.severity, func.count(Discrepancy.id)
    ).group_by(Discrepancy.severity).all()
    by_severity = {s.value: c for s, c in severity_counts}
    
    # By status
    status_counts = db.query(
        Discrepancy.status, func.count(Discrepancy.id)
    ).group_by(Discrepancy.status).all()
    by_status = {s.value: c for s, c in status_counts}
    
    # By type
    type_counts = db.query(
        Discrepancy.discrepancy_type, func.count(Discrepancy.id)
    ).group_by(Discrepancy.discrepancy_type).all()
    by_type = {t.value: c for t, c in type_counts}
    
    return DiscrepancyStats(
        total=total,
        by_severity=by_severity,
        by_status=by_status,
        by_type=by_type
    )


@router.get("/summary")
def get_discrepancy_summary(
    village_code: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get summary for dashboard - includes total_parcels, by_village, and other stats."""
    query = db.query(Discrepancy)
    
    if village_code:
        query = query.filter(Discrepancy.village_code == village_code)
    
    total = query.count()
    
    # Total parcels count
    total_parcels = db.query(Parcel).count()
    
    # By severity
    severity_counts = db.query(
        Discrepancy.severity, func.count(Discrepancy.id)
    ).group_by(Discrepancy.severity).all()
    by_severity = {s.value: c for s, c in severity_counts}
    
    # By status
    status_counts = db.query(
        Discrepancy.status, func.count(Discrepancy.id)
    ).group_by(Discrepancy.status).all()
    by_status = {s.value: c for s, c in status_counts}
    
    # By type
    type_counts = db.query(
        Discrepancy.discrepancy_type, func.count(Discrepancy.id)
    ).group_by(Discrepancy.discrepancy_type).all()
    by_type = {t.value: c for t, c in type_counts}
    
    # By village - get village-level stats
    village_stats = db.query(
        Discrepancy.village_code,
        func.count(Discrepancy.id).label('total'),
        func.count(func.nullif(Discrepancy.status != DiscrepancyStatus.RESOLVED, True)).label('resolved')
    ).group_by(Discrepancy.village_code).all()
    
    by_village = []
    for vc, vtotal, vresolved in village_stats:
        # Get village name from parcels table
        parcel = db.query(Parcel).filter(Parcel.village_code == vc).first()
        village_name = parcel.village_name if parcel else vc
        by_village.append({
            "village_code": vc,
            "village_name": village_name,
            "total": vtotal,
            "resolved": vresolved or 0
        })
    
    return {
        "total_discrepancies": total,
        "total_parcels": total_parcels,
        "by_severity": by_severity,
        "by_status": by_status,
        "by_type": by_type,
        "by_village": by_village
    }


@router.get("/{discrepancy_id}", response_model=DiscrepancyResponse)
def get_discrepancy(discrepancy_id: UUID, db: Session = Depends(get_db)):
    """Get a single discrepancy by ID."""
    discrepancy = db.query(Discrepancy).filter(Discrepancy.id == discrepancy_id).first()
    if not discrepancy:
        raise HTTPException(status_code=404, detail="Discrepancy not found")
    return discrepancy


@router.patch("/{discrepancy_id}/status", response_model=DiscrepancyResponse)
def update_discrepancy_status(
    discrepancy_id: UUID,
    update: DiscrepancyUpdate,
    db: Session = Depends(get_db)
):
    """Update discrepancy status."""
    discrepancy = db.query(Discrepancy).filter(Discrepancy.id == discrepancy_id).first()
    if not discrepancy:
        raise HTTPException(status_code=404, detail="Discrepancy not found")
    
    discrepancy.status = update.status
    if update.resolution_remarks:
        discrepancy.resolution_remarks = update.resolution_remarks
    
    if update.status == DiscrepancyStatus.RESOLVED:
        discrepancy.resolved_at = datetime.utcnow()
    
    db.commit()
    db.refresh(discrepancy)
    
    return discrepancy


@router.post("/detect")
def run_detection(
    village_code: Optional[str] = None,
    background_tasks: BackgroundTasks = None,
    db: Session = Depends(get_db)
):
    """Trigger discrepancy detection for all parcels or a specific village."""
    engine = DiscrepancyEngine(db)
    
    # Run detection
    results = engine.run_detection(village_code=village_code)
    
    return {
        "status": "completed",
        "village_code": village_code or "all",
        "new_discrepancies": results["created"],
        "updated_discrepancies": results["updated"],
        "total_checked": results["total_checked"]
    }


@router.get("/by-plot/{plot_id}")
def get_discrepancies_by_plot(plot_id: str, db: Session = Depends(get_db)):
    """Get all discrepancies for a plot."""
    discrepancies = db.query(Discrepancy).filter(
        Discrepancy.plot_id == plot_id
    ).order_by(Discrepancy.detected_at.desc()).all()
    
    return [d.to_dict() for d in discrepancies]
