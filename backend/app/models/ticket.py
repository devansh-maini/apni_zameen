"""
Ticket model for citizen-raised issues on discrepancies.
"""
import enum
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, Enum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid

from ..database import Base


class TicketStatus(enum.Enum):
    """Status of a support ticket."""
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    AWAITING_INFO = "awaiting_info"
    RESOLVED = "resolved"
    CLOSED = "closed"


class TicketPriority(enum.Enum):
    """Priority level of a ticket."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class Ticket(Base):
    """Model for citizen-raised tickets on land record discrepancies."""
    __tablename__ = "tickets"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # Ticket details
    ticket_number = Column(String(20), unique=True, nullable=False)
    subject = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    
    # Link to plot/discrepancy
    plot_id = Column(String(50), nullable=False, index=True)
    village_code = Column(String(10), nullable=True)
    discrepancy_id = Column(String(36), ForeignKey("discrepancies.id"), nullable=True)
    
    # Citizen details
    citizen_name = Column(String(100), nullable=False)
    citizen_phone = Column(String(15), nullable=False)
    citizen_email = Column(String(100), nullable=True)
    citizen_address = Column(Text, nullable=True)
    
    # Ticket status
    status = Column(Enum(TicketStatus), default=TicketStatus.OPEN)
    priority = Column(Enum(TicketPriority), default=TicketPriority.MEDIUM)
    
    # Assignment
    assigned_to = Column(String(100), nullable=True)  # Official name/ID
    assigned_at = Column(DateTime, nullable=True)
    
    # Resolution
    resolution_notes = Column(Text, nullable=True)
    resolved_at = Column(DateTime, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    discrepancy = relationship("Discrepancy", backref="tickets")
    
    def generate_ticket_number(self):
        """Generate a unique ticket number like TKT-2026-00001."""
        year = datetime.now().year
        return f"TKT-{year}-{str(uuid.uuid4().int)[:5].zfill(5)}"


class TicketComment(Base):
    """Comments/updates on a ticket."""
    __tablename__ = "ticket_comments"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    ticket_id = Column(String(36), ForeignKey("tickets.id"), nullable=False)
    
    author_name = Column(String(100), nullable=False)
    author_type = Column(String(20), nullable=False)  # "citizen" or "official"
    comment = Column(Text, nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship
    ticket = relationship("Ticket", backref="comments")
