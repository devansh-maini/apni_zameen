"""
Ticket API for citizen-raised issues on land record discrepancies.
Allows citizens to raise tickets and officials to manage them.
"""
from datetime import datetime
from typing import Optional, List
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, EmailStr
from sqlalchemy import desc
import uuid

from ..database import SessionLocal
from ..models.ticket import Ticket, TicketComment, TicketStatus, TicketPriority
from ..models.discrepancy import Discrepancy

router = APIRouter(prefix="/tickets", tags=["tickets"])


# Request/Response Models
class TicketCreate(BaseModel):
    """Request model for creating a ticket."""
    plot_id: str
    village_code: Optional[str] = None
    discrepancy_id: Optional[str] = None
    subject: str
    description: str
    citizen_name: str
    citizen_phone: str
    citizen_email: Optional[str] = None
    citizen_address: Optional[str] = None
    priority: Optional[str] = "medium"


class TicketUpdate(BaseModel):
    """Request model for updating a ticket."""
    status: Optional[str] = None
    priority: Optional[str] = None
    assigned_to: Optional[str] = None
    resolution_notes: Optional[str] = None


class CommentCreate(BaseModel):
    """Request model for adding a comment."""
    author_name: str
    author_type: str  # "citizen" or "official"
    comment: str


class TicketResponse(BaseModel):
    """Response model for a ticket."""
    id: str
    ticket_number: str
    plot_id: str
    village_code: Optional[str]
    subject: str
    description: str
    citizen_name: str
    citizen_phone: str
    status: str
    priority: str
    assigned_to: Optional[str]
    created_at: datetime
    updated_at: datetime
    comments_count: int = 0

    class Config:
        from_attributes = True


def generate_ticket_number():
    """Generate unique ticket number."""
    year = datetime.now().year
    random_part = str(uuid.uuid4().int)[:5].zfill(5)
    return f"TKT-{year}-{random_part}"


@router.post("", response_model=dict)
def create_ticket(ticket_data: TicketCreate):
    """
    Create a new ticket for a discrepancy issue.
    Citizens can raise tickets to get help from officials.
    """
    db = SessionLocal()
    
    try:
        # Validate priority
        try:
            priority = TicketPriority(ticket_data.priority.lower())
        except ValueError:
            priority = TicketPriority.MEDIUM
        
        # Create ticket
        ticket = Ticket(
            id=str(uuid.uuid4()),
            ticket_number=generate_ticket_number(),
            plot_id=ticket_data.plot_id,
            village_code=ticket_data.village_code,
            discrepancy_id=ticket_data.discrepancy_id,
            subject=ticket_data.subject,
            description=ticket_data.description,
            citizen_name=ticket_data.citizen_name,
            citizen_phone=ticket_data.citizen_phone,
            citizen_email=ticket_data.citizen_email,
            citizen_address=ticket_data.citizen_address,
            status=TicketStatus.OPEN,
            priority=priority
        )
        
        db.add(ticket)
        db.commit()
        db.refresh(ticket)
        
        return {
            "success": True,
            "message": "Ticket created successfully. Officials will be notified.",
            "ticket_number": ticket.ticket_number,
            "ticket_id": ticket.id
        }
    finally:
        db.close()


@router.get("")
def list_tickets(
    status: Optional[str] = Query(None, description="Filter by status"),
    priority: Optional[str] = Query(None, description="Filter by priority"),
    village: Optional[str] = Query(None, description="Filter by village code"),
    plot_id: Optional[str] = Query(None, description="Filter by plot ID"),
    limit: int = Query(50, le=200),
    offset: int = Query(0)
):
    """
    List all tickets with optional filtering.
    For officials to view and manage citizen issues.
    """
    db = SessionLocal()
    
    try:
        query = db.query(Ticket)
        
        # Apply filters
        if status:
            try:
                status_enum = TicketStatus(status.lower())
                query = query.filter(Ticket.status == status_enum)
            except ValueError:
                pass
        
        if priority:
            try:
                priority_enum = TicketPriority(priority.lower())
                query = query.filter(Ticket.priority == priority_enum)
            except ValueError:
                pass
        
        if village:
            query = query.filter(Ticket.village_code == village)
        
        if plot_id:
            query = query.filter(Ticket.plot_id == plot_id)
        
        # Get total count
        total = query.count()
        
        # Order by most recent and paginate
        tickets = query.order_by(desc(Ticket.created_at)).offset(offset).limit(limit).all()
        
        # Format response
        result = []
        for t in tickets:
            comments_count = db.query(TicketComment).filter(TicketComment.ticket_id == t.id).count()
            result.append({
                "id": t.id,
                "ticket_number": t.ticket_number,
                "plot_id": t.plot_id,
                "village_code": t.village_code,
                "subject": t.subject,
                "description": t.description[:100] + "..." if len(t.description) > 100 else t.description,
                "citizen_name": t.citizen_name,
                "citizen_phone": t.citizen_phone,
                "status": t.status.value,
                "priority": t.priority.value,
                "assigned_to": t.assigned_to,
                "created_at": t.created_at.isoformat() if t.created_at else None,
                "updated_at": t.updated_at.isoformat() if t.updated_at else None,
                "comments_count": comments_count
            })
        
        # Count by status for dashboard
        status_counts = {
            "open": db.query(Ticket).filter(Ticket.status == TicketStatus.OPEN).count(),
            "in_progress": db.query(Ticket).filter(Ticket.status == TicketStatus.IN_PROGRESS).count(),
            "resolved": db.query(Ticket).filter(Ticket.status == TicketStatus.RESOLVED).count()
        }
        
        return {
            "tickets": result,
            "total": total,
            "limit": limit,
            "offset": offset,
            "status_counts": status_counts
        }
    finally:
        db.close()


@router.get("/{ticket_id}")
def get_ticket(ticket_id: str):
    """Get detailed ticket information with comments."""
    db = SessionLocal()
    
    try:
        ticket = db.query(Ticket).filter(
            (Ticket.id == ticket_id) | (Ticket.ticket_number == ticket_id)
        ).first()
        
        if not ticket:
            raise HTTPException(status_code=404, detail="Ticket not found")
        
        # Get comments
        comments = db.query(TicketComment).filter(
            TicketComment.ticket_id == ticket.id
        ).order_by(TicketComment.created_at).all()
        
        return {
            "id": ticket.id,
            "ticket_number": ticket.ticket_number,
            "plot_id": ticket.plot_id,
            "village_code": ticket.village_code,
            "discrepancy_id": ticket.discrepancy_id,
            "subject": ticket.subject,
            "description": ticket.description,
            "citizen_name": ticket.citizen_name,
            "citizen_phone": ticket.citizen_phone,
            "citizen_email": ticket.citizen_email,
            "citizen_address": ticket.citizen_address,
            "status": ticket.status.value,
            "priority": ticket.priority.value,
            "assigned_to": ticket.assigned_to,
            "assigned_at": ticket.assigned_at.isoformat() if ticket.assigned_at else None,
            "resolution_notes": ticket.resolution_notes,
            "resolved_at": ticket.resolved_at.isoformat() if ticket.resolved_at else None,
            "created_at": ticket.created_at.isoformat() if ticket.created_at else None,
            "updated_at": ticket.updated_at.isoformat() if ticket.updated_at else None,
            "comments": [
                {
                    "id": c.id,
                    "author_name": c.author_name,
                    "author_type": c.author_type,
                    "comment": c.comment,
                    "created_at": c.created_at.isoformat() if c.created_at else None
                }
                for c in comments
            ]
        }
    finally:
        db.close()


@router.patch("/{ticket_id}")
def update_ticket(ticket_id: str, update_data: TicketUpdate):
    """
    Update ticket status, priority, or assignment.
    For officials to manage tickets.
    """
    db = SessionLocal()
    
    try:
        ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
        
        if not ticket:
            raise HTTPException(status_code=404, detail="Ticket not found")
        
        # Update fields
        if update_data.status:
            try:
                ticket.status = TicketStatus(update_data.status.lower())
                if update_data.status.lower() == "resolved":
                    ticket.resolved_at = datetime.utcnow()
            except ValueError:
                raise HTTPException(status_code=400, detail="Invalid status")
        
        if update_data.priority:
            try:
                ticket.priority = TicketPriority(update_data.priority.lower())
            except ValueError:
                raise HTTPException(status_code=400, detail="Invalid priority")
        
        if update_data.assigned_to:
            ticket.assigned_to = update_data.assigned_to
            ticket.assigned_at = datetime.utcnow()
        
        if update_data.resolution_notes:
            ticket.resolution_notes = update_data.resolution_notes
        
        ticket.updated_at = datetime.utcnow()
        db.commit()
        
        return {
            "success": True,
            "message": "Ticket updated successfully",
            "ticket_number": ticket.ticket_number,
            "status": ticket.status.value
        }
    finally:
        db.close()


@router.post("/{ticket_id}/comments")
def add_comment(ticket_id: str, comment_data: CommentCreate):
    """Add a comment to a ticket."""
    db = SessionLocal()
    
    try:
        ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
        
        if not ticket:
            raise HTTPException(status_code=404, detail="Ticket not found")
        
        comment = TicketComment(
            id=str(uuid.uuid4()),
            ticket_id=ticket_id,
            author_name=comment_data.author_name,
            author_type=comment_data.author_type,
            comment=comment_data.comment
        )
        
        db.add(comment)
        ticket.updated_at = datetime.utcnow()
        db.commit()
        
        return {
            "success": True,
            "message": "Comment added successfully",
            "comment_id": comment.id
        }
    finally:
        db.close()


@router.get("/citizen/{phone}")
def get_citizen_tickets(phone: str):
    """Get all tickets raised by a citizen using their phone number."""
    db = SessionLocal()
    
    try:
        tickets = db.query(Ticket).filter(
            Ticket.citizen_phone == phone
        ).order_by(desc(Ticket.created_at)).all()
        
        return {
            "tickets": [
                {
                    "id": t.id,
                    "ticket_number": t.ticket_number,
                    "plot_id": t.plot_id,
                    "subject": t.subject,
                    "status": t.status.value,
                    "priority": t.priority.value,
                    "created_at": t.created_at.isoformat() if t.created_at else None
                }
                for t in tickets
            ],
            "total": len(tickets)
        }
    finally:
        db.close()


@router.get("/stats/dashboard")
def get_ticket_stats():
    """Get ticket statistics for admin dashboard."""
    db = SessionLocal()
    
    try:
        total = db.query(Ticket).count()
        open_count = db.query(Ticket).filter(Ticket.status == TicketStatus.OPEN).count()
        in_progress = db.query(Ticket).filter(Ticket.status == TicketStatus.IN_PROGRESS).count()
        resolved = db.query(Ticket).filter(Ticket.status == TicketStatus.RESOLVED).count()
        
        # Priority breakdown
        urgent = db.query(Ticket).filter(Ticket.priority == TicketPriority.URGENT).count()
        high = db.query(Ticket).filter(Ticket.priority == TicketPriority.HIGH).count()
        
        # Recent tickets (last 7 days)
        from datetime import timedelta
        week_ago = datetime.utcnow() - timedelta(days=7)
        recent = db.query(Ticket).filter(Ticket.created_at >= week_ago).count()
        
        return {
            "total_tickets": total,
            "open": open_count,
            "in_progress": in_progress,
            "resolved": resolved,
            "urgent_priority": urgent,
            "high_priority": high,
            "raised_this_week": recent,
            "pending_action": open_count + in_progress
        }
    finally:
        db.close()
