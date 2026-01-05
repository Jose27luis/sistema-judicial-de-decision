from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.user import User
from app.models.family_case import FamilyCase, CaseStatus
from app.models.psychological_evaluation import PsychologicalEvaluation
from app.models.document import Document
from app.api.deps import get_current_user
from app.services.report_generator import get_report_generator
from app.api.v1.endpoints.family_cases import get_case_statistics

router = APIRouter()


@router.get("/case/{case_id}/pdf")
async def generate_case_report_pdf(
    case_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Generar informe PDF completo de un caso
    Solo abogados, jueces y admin pueden generar informes
    """
    if current_user.role not in ["abogado", "juez", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tiene permisos para generar informes"
        )

    # Obtener caso
    case = db.query(FamilyCase).filter(FamilyCase.id == case_id).first()

    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Caso no encontrado"
        )

    # Verificar permisos
    if current_user.role == "juez" and case.judge_id != current_user.id and not case.is_historical:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tiene permisos para generar el informe de este caso"
        )

    # Obtener evaluaciones psicológicas
    evaluations = db.query(PsychologicalEvaluation).filter(
        PsychologicalEvaluation.case_id == case_id
    ).all()

    # Obtener documentos
    documents = db.query(Document).filter(Document.case_id == case_id).all()

    # Generar PDF
    report_generator = get_report_generator()
    pdf_buffer = report_generator.generate_case_report(case, evaluations, documents)

    # Retornar como respuesta de streaming
    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=caso_{case.case_number}_informe.pdf"
        }
    )


@router.get("/statistics/pdf")
async def generate_statistics_report_pdf(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Generar informe PDF de estadísticas generales
    Solo admin y abogados pueden generar este informe
    """
    if current_user.role not in ["abogado", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tiene permisos para generar informes de estadísticas"
        )

    # Obtener estadísticas
    statistics = get_case_statistics(db=db, current_user=current_user)

    # Convertir a dict
    stats_dict = {
        "total_cases": statistics.total_cases,
        "pending_cases": statistics.pending_cases,
        "in_analysis_cases": statistics.in_analysis_cases,
        "resolved_cases": statistics.resolved_cases,
        "by_type": statistics.by_type,
        "by_verdict_custody": statistics.by_verdict_custody,
        "average_resolution_days": statistics.average_resolution_days,
        "average_alimony": statistics.average_alimony
    }

    # Generar PDF
    report_generator = get_report_generator()
    pdf_buffer = report_generator.generate_statistics_report(stats_dict)

    # Retornar como respuesta de streaming
    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition": "attachment; filename=estadisticas_sistema.pdf"
        }
    )


@router.get("/my-cases/pdf")
async def generate_my_cases_report_pdf(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Generar informe PDF de todos los casos del usuario actual
    Para jueces: sus casos asignados
    Para abogados: todos los casos (resumen)
    """
    if current_user.role not in ["abogado", "juez"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tiene permisos para generar este informe"
        )

    # Obtener casos según rol
    if current_user.role == "juez":
        cases = db.query(FamilyCase).filter(
            FamilyCase.judge_id == current_user.id,
            FamilyCase.is_historical == False
        ).all()
        title = f"Casos Asignados - Juez {current_user.full_name}"
    else:  # abogado
        cases = db.query(FamilyCase).filter(
            FamilyCase.is_historical == False
        ).all()
        title = "Todos los Casos del Sistema"

    if not cases:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No hay casos para generar el informe"
        )

    # Para este endpoint, generamos un resumen simple
    # (Puedes extender esto para hacer un informe más completo)
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib import colors
    from io import BytesIO

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.75*inch, bottomMargin=0.75*inch)

    report_generator = get_report_generator()
    elements = []

    # Título
    elements.append(Paragraph(title, report_generator.styles['CustomTitle']))
    elements.append(Spacer(1, 0.3*inch))

    # Tabla de casos
    table_data = [["N° Caso", "Tipo", "Estado", "Demandante", "Demandado", "Fecha"]]

    for case in cases:
        table_data.append([
            case.case_number,
            case.case_type.value.replace('_', ' ')[:15],
            case.status.value,
            case.plaintiff_name[:20],
            case.defendant_name[:20],
            case.filing_date.strftime("%d/%m/%Y")
        ])

    table = Table(table_data, colWidths=[1*inch, 1.2*inch, 1*inch, 1.5*inch, 1.5*inch, 0.8*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
    ]))
    elements.append(table)

    # Resumen
    elements.append(Spacer(1, 0.3*inch))
    elements.append(Paragraph(f"<b>Total de casos: {len(cases)}</b>", report_generator.styles['CustomBody']))

    from datetime import datetime
    elements.append(Spacer(1, 0.2*inch))
    elements.append(Paragraph(
        f"<i>Informe generado el {datetime.now().strftime('%d/%m/%Y a las %H:%M')}</i>",
        report_generator.styles['Normal']
    ))

    doc.build(elements)
    buffer.seek(0)

    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=mis_casos_{current_user.role}.pdf"
        }
    )
