"""
Nakal (Land Record Copy) PDF Generation API.
Generates a downloadable PDF document with plot details and discrepancy information.
"""
from io import BytesIO
from uuid import UUID
from fastapi import APIRouter, HTTPException, Response
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from ..database import SessionLocal
from ..models.parcel import Parcel
from ..models.land_record import LandRecord
from ..models.discrepancy import Discrepancy

router = APIRouter(prefix="/nakal", tags=["nakal"])


def generate_nakal_pdf(
    plot_id: str,
    parcel: Parcel,
    record: LandRecord,
    discrepancy: Discrepancy = None
) -> bytes:
    """Generate a PDF Nakal document for a plot."""
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm, mm
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from datetime import datetime
    import os
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=1.5*cm,
        leftMargin=1.5*cm,
        topMargin=1.5*cm,
        bottomMargin=1.5*cm
    )
    
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#1e40af'),
        spaceAfter=12,
        alignment=1  # Center
    )
    
    header_style = ParagraphStyle(
        'CustomHeader',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#374151'),
        spaceBefore=18,
        spaceAfter=8
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=11,
        textColor=colors.HexColor('#1f2937'),
        spaceAfter=4
    )
    
    small_style = ParagraphStyle(
        'SmallText',
        parent=styles['Normal'],
        fontSize=9,
        textColor=colors.HexColor('#6b7280')
    )
    
    # Alert styles
    warning_style = ParagraphStyle(
        'Warning',
        parent=styles['Normal'],
        fontSize=11,
        textColor=colors.HexColor('#b45309'),
        backColor=colors.HexColor('#fef3c7'),
        borderPadding=8,
        spaceBefore=8,
        spaceAfter=8
    )
    
    story = []
    
    # Title
    story.append(Paragraph("भू-अभिलेख नकल / Land Record Copy (Nakal)", title_style))
    story.append(Paragraph("राजस्थान सरकार - राजस्व विभाग", small_style))
    story.append(Paragraph("Government of Rajasthan - Revenue Department", small_style))
    story.append(Spacer(1, 12))
    
    # Horizontal line
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#e5e7eb')))
    story.append(Spacer(1, 12))
    
    # Plot Details Section
    story.append(Paragraph("प्लॉट विवरण / Plot Details", header_style))
    
    plot_data = [
        ["Plot ID / खसरा संख्या:", plot_id],
        ["Village / गाँव:", f"{parcel.village_name} ({parcel.village_code})"],
        ["Tehsil / तहसील:", "Amer"],
        ["District / जिला:", "Jaipur"],
        ["State / राज्य:", "Rajasthan"],
    ]
    
    plot_table = Table(plot_data, colWidths=[6*cm, 11*cm])
    plot_table.setStyle(TableStyle([
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#6b7280')),
        ('TEXTCOLOR', (1, 0), (1, -1), colors.HexColor('#111827')),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(plot_table)
    story.append(Spacer(1, 8))
    
    # Owner Details Section
    story.append(Paragraph("स्वामित्व विवरण / Ownership Details", header_style))
    
    owner_data = [
        ["Owner Name (Hindi):", record.owner_name_hindi or "N/A"],
        ["Owner Name (English):", record.owner_name_english or "N/A"],
        ["Father's Name (Hindi):", record.father_name_hindi or "N/A"],
        ["Father's Name (English):", record.father_name_english or "N/A"],
        ["Khata Number / खाता संख्या:", record.khata_number or "N/A"],
        ["Khasra Number / खसरा संख्या:", record.khatauni_number or "N/A"],
    ]
    
    owner_table = Table(owner_data, colWidths=[6*cm, 11*cm])
    owner_table.setStyle(TableStyle([
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#6b7280')),
        ('TEXTCOLOR', (1, 0), (1, -1), colors.HexColor('#111827')),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(owner_table)
    story.append(Spacer(1, 8))
    
    # Area Comparison Section
    story.append(Paragraph("क्षेत्रफल तुलना / Area Comparison", header_style))
    
    computed_area = parcel.computed_area_sqm or 0
    recorded_area = record.recorded_area_sqm or 0
    
    # Format areas in different units
    computed_hectares = computed_area / 10000
    recorded_hectares = recorded_area / 10000
    computed_bigha = computed_hectares * 4  # 1 hectare ≈ 4 bigha in Rajasthan
    recorded_bigha = recorded_hectares * 4
    
    # Calculate difference
    if recorded_area > 0:
        area_diff_percent = ((computed_area - recorded_area) / recorded_area) * 100
    else:
        area_diff_percent = 0
    
    area_data = [
        ["", "Map (Computed)", "Record (Official)", "Difference"],
        ["Area (sq m)", f"{computed_area:,.2f}", f"{recorded_area:,.2f}", f"{computed_area - recorded_area:+,.2f}"],
        ["Area (hectare)", f"{computed_hectares:.4f}", f"{recorded_hectares:.4f}", f"{computed_hectares - recorded_hectares:+.4f}"],
        ["Area (bigha)", f"{computed_bigha:.2f}", f"{recorded_bigha:.2f}", f"{computed_bigha - recorded_bigha:+.2f}"],
        ["", "", "Percentage Difference:", f"{area_diff_percent:+.1f}%"],
    ]
    
    area_table = Table(area_data, colWidths=[4*cm, 4*cm, 4*cm, 4*cm])
    area_table.setStyle(TableStyle([
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f3f4f6')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#374151')),
        ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
        ('GRID', (0, 0), (-1, -2), 0.5, colors.HexColor('#e5e7eb')),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        # Highlight difference if significant
        ('TEXTCOLOR', (-1, 1), (-1, -2), colors.HexColor('#dc2626') if abs(area_diff_percent) > 10 else colors.HexColor('#059669')),
        ('FONTNAME', (-1, -1), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (-1, -1), (-1, -1), 12),
        ('TEXTCOLOR', (-1, -1), (-1, -1), colors.HexColor('#dc2626') if abs(area_diff_percent) > 10 else (colors.HexColor('#d97706') if abs(area_diff_percent) > 5 else colors.HexColor('#059669'))),
    ]))
    story.append(area_table)
    story.append(Spacer(1, 12))
    
    # Discrepancy Section
    if discrepancy:
        story.append(Paragraph("विसंगति विवरण / Discrepancy Details", header_style))
        
        # Warning box
        story.append(Paragraph(
            f"⚠ विसंगति पाई गई / Discrepancy Detected",
            ParagraphStyle('WarningTitle', parent=normal_style, textColor=colors.HexColor('#b45309'), fontName='Helvetica-Bold')
        ))
        story.append(Spacer(1, 6))
        
        disc_data = [
            ["Discrepancy Type:", discrepancy.discrepancy_type.value.replace('_', ' ').title() if discrepancy.discrepancy_type else "N/A"],
            ["Severity:", discrepancy.severity.value.title() if discrepancy.severity else "N/A"],
            ["Status:", discrepancy.status.value.title() if discrepancy.status else "Open"],
            ["Explanation:", discrepancy.explanation or "Data mismatch detected between map and official records."],
        ]
        
        disc_table = Table(disc_data, colWidths=[4*cm, 13*cm])
        disc_table.setStyle(TableStyle([
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#6b7280')),
            ('TEXTCOLOR', (1, 0), (1, -1), colors.HexColor('#b45309')),
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#fffbeb')),
            ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#fbbf24')),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ]))
        story.append(disc_table)
    else:
        story.append(Paragraph("रिकॉर्ड स्थिति / Record Status", header_style))
        story.append(Paragraph(
            "✓ कोई विसंगति नहीं पाई गई / No Discrepancy Found - This record matches official records.",
            ParagraphStyle('Success', parent=normal_style, textColor=colors.HexColor('#059669'))
        ))
    
    story.append(Spacer(1, 24))
    
    # Footer
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#e5e7eb')))
    story.append(Spacer(1, 8))
    
    footer_data = [
        [f"Generated on: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}", "Apni Zameen - Land Digitization System"],
        ["This is a computer-generated document.", "For official purposes, please verify with Revenue Department."],
    ]
    
    footer_table = Table(footer_data, colWidths=[8.5*cm, 8.5*cm])
    footer_table.setStyle(TableStyle([
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#9ca3af')),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
    ]))
    story.append(footer_table)
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()


@router.get("/{plot_id}")
def get_nakal_pdf(plot_id: str):
    """Generate and return a PDF Nakal document for a plot."""
    db = SessionLocal()
    
    try:
        # Get parcel
        parcel = db.query(Parcel).filter(Parcel.plot_id == plot_id).first()
        if not parcel:
            raise HTTPException(status_code=404, detail=f"Plot {plot_id} not found")
        
        # Get land record
        record = db.query(LandRecord).filter(
            LandRecord.plot_id == plot_id,
            LandRecord.is_current == True
        ).first()
        
        if not record:
            raise HTTPException(status_code=404, detail=f"Land record for plot {plot_id} not found")
        
        # Get discrepancy if any
        discrepancy = db.query(Discrepancy).filter(Discrepancy.plot_id == plot_id).first()
        
        # Generate PDF
        pdf_bytes = generate_nakal_pdf(plot_id, parcel, record, discrepancy)
        
        # Return as downloadable file
        filename = f"Nakal_{plot_id.replace('/', '_')}.pdf"
        
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
    finally:
        db.close()


@router.get("/preview/{plot_id}")
def preview_nakal_pdf(plot_id: str):
    """Preview a PDF Nakal document in browser."""
    db = SessionLocal()
    
    try:
        # Get parcel
        parcel = db.query(Parcel).filter(Parcel.plot_id == plot_id).first()
        if not parcel:
            raise HTTPException(status_code=404, detail=f"Plot {plot_id} not found")
        
        # Get land record
        record = db.query(LandRecord).filter(
            LandRecord.plot_id == plot_id,
            LandRecord.is_current == True
        ).first()
        
        if not record:
            raise HTTPException(status_code=404, detail=f"Land record for plot {plot_id} not found")
        
        # Get discrepancy if any
        discrepancy = db.query(Discrepancy).filter(Discrepancy.plot_id == plot_id).first()
        
        # Generate PDF
        pdf_bytes = generate_nakal_pdf(plot_id, parcel, record, discrepancy)
        
        # Return for browser preview (inline)
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"inline; filename=Nakal_{plot_id.replace('/', '_')}.pdf"
            }
        )
    finally:
        db.close()
