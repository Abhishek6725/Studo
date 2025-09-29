from io import BytesIO
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from django.http import HttpResponse
from ..models import Student, AcademicRecord, BehaviorRecord

def generate_report_card_pdf(report_card):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.5*inch, bottomMargin=0.5*inch)
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        spaceAfter=30,
        alignment=1,  # Center alignment
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        spaceAfter=12,
    )
    
    # Story to hold all elements
    story = []
    
    # Title
    title = Paragraph("STUDO - STUDENT REPORT CARD", title_style)
    story.append(title)
    story.append(Spacer(1, 0.2*inch))
    
    # Student Information
    student = report_card.student
    student_data = [
        ['Student ID', student.student_id],
        ['Name', student.full_name],
        ['Grade', f"Grade {student.grade}"],
        ['Term', f"Term {report_card.term}"],
        ['Year', str(report_card.year)],
    ]
    
    student_table = Table(student_data, colWidths=[2*inch, 4*inch])
    student_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(Paragraph("Student Information", heading_style))
    story.append(student_table)
    story.append(Spacer(1, 0.3*inch))
    
    # Academic Performance
    story.append(Paragraph("Academic Performance", heading_style))
    
    academic_records = AcademicRecord.objects.filter(
        student=student, 
        term=report_card.term, 
        year=report_card.year
    )
    
    academic_data = [['Subject', 'Marks', 'Grade', 'Comments']]
    for record in academic_records:
        academic_data.append([
            record.subject.name,
            f"{record.marks}%",
            record.grade,
            record.comments[:50] + "..." if len(record.comments) > 50 else record.comments
        ])
    
    academic_table = Table(academic_data, colWidths=[2*inch, 1*inch, 1*inch, 2.5*inch])
    academic_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('ALIGN', (1, 0), (2, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(academic_table)
    story.append(Spacer(1, 0.3*inch))
    
    # Overall Performance
    overall_data = [
        ['Average Marks', f"{report_card.average_marks:.2f}%"],
        ['Overall Grade', report_card.overall_grade],
    ]
    
    overall_table = Table(overall_data, colWidths=[2*inch, 4*inch])
    overall_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.lightgreen),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(Paragraph("Overall Performance", heading_style))
    story.append(overall_table)
    story.append(Spacer(1, 0.3*inch))
    
    # Behavior Record
    try:
        behavior_record = BehaviorRecord.objects.get(
            student=student, 
            term=report_card.term, 
            year=report_card.year
        )
        
        story.append(Paragraph("Behavior Assessment", heading_style))
        
        behavior_data = [
            ['Punctuality', behavior_record.get_punctuality_display()],
            ['Discipline', behavior_record.get_discipline_display()],
            ['Cooperation', behavior_record.get_cooperation_display()],
            ['Homework', behavior_record.get_homework_display()],
            ['Overall Behavior', behavior_record.get_overall_behavior_display()],
        ]
        
        behavior_table = Table(behavior_data, colWidths=[2*inch, 4*inch])
        behavior_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(behavior_table)
        story.append(Spacer(1, 0.2*inch))
        
        # Teacher Comments
        if behavior_record.teacher_comments:
            comments_style = ParagraphStyle(
                'CommentsStyle',
                parent=styles['Normal'],
                fontSize=10,
                backColor=colors.lightgrey,
                borderPadding=10,
                spaceAfter=12,
            )
            comments = Paragraph(f"<b>Teacher Comments:</b> {behavior_record.teacher_comments}", comments_style)
            story.append(comments)
    
    except BehaviorRecord.DoesNotExist:
        pass
    
    # Footer
    story.append(Spacer(1, 0.5*inch))
    generated_by = Paragraph(f"Generated by: {report_card.generated_by.username if report_card.generated_by else 'System'}", styles['Normal'])
    generated_at = Paragraph(f"Generated on: {report_card.generated_at.strftime('%Y-%m-%d %H:%M')}", styles['Normal'])
    story.append(generated_by)
    story.append(generated_at)
    
    # Build PDF
    doc.build(story)
    
    # Get PDF value from buffer
    pdf = buffer.getvalue()
    buffer.close()
    
    return pdf