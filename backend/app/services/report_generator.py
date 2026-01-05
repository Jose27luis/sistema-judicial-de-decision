"""
Servicio de generación de informes en PDF
"""
from typing import Optional, List
from datetime import datetime
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY

from app.models.family_case import FamilyCase
from app.models.psychological_evaluation import PsychologicalEvaluation
from app.models.document import Document


class ReportGenerator:
    """
    Generador de informes PDF para casos legales
    """

    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()

    def _setup_custom_styles(self):
        """
        Configurar estilos personalizados
        """
        # Título principal
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))

        # Subtítulo
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))

        # Texto normal
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['Normal'],
            fontSize=10,
            alignment=TA_JUSTIFY,
            spaceAfter=6
        ))

    def generate_case_report(
        self,
        case: FamilyCase,
        evaluations: Optional[List[PsychologicalEvaluation]] = None,
        documents: Optional[List[Document]] = None
    ) -> BytesIO:
        """
        Genera un informe completo de un caso
        """
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.75*inch, bottomMargin=0.75*inch)

        elements = []

        # Título
        elements.append(Paragraph(
            f"INFORME DE CASO N° {case.case_number}",
            self.styles['CustomTitle']
        ))
        elements.append(Spacer(1, 0.3*inch))

        # Información general del caso
        elements.append(Paragraph("1. INFORMACIÓN GENERAL", self.styles['CustomHeading']))

        case_info = [
            ["Tipo de Caso:", case.case_type.value.replace('_', ' ').title()],
            ["Estado:", case.status.value.replace('_', ' ').title()],
            ["Demandante:", case.plaintiff_name],
            ["Demandado:", case.defendant_name],
            ["Fecha de Presentación:", case.filing_date.strftime("%d/%m/%Y")],
        ]

        if case.resolution_date:
            case_info.append(["Fecha de Resolución:", case.resolution_date.strftime("%d/%m/%Y")])

        if case.judge:
            case_info.append(["Juez Asignado:", case.judge.full_name])

        case_table = Table(case_info, colWidths=[2*inch, 4.5*inch])
        case_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ]))
        elements.append(case_table)
        elements.append(Spacer(1, 0.2*inch))

        # Descripción del caso
        elements.append(Paragraph("2. DESCRIPCIÓN DEL CASO", self.styles['CustomHeading']))
        elements.append(Paragraph(case.description, self.styles['CustomBody']))
        elements.append(Spacer(1, 0.2*inch))

        # Variables del caso
        if case.case_variables:
            elements.append(Paragraph("3. VARIABLES DEL CASO", self.styles['CustomHeading']))

            vars_data = [["Variable", "Valor"]]
            for key, value in case.case_variables.items():
                var_name = key.replace('_', ' ').title()
                var_value = str(value)
                vars_data.append([var_name, var_value])

            vars_table = Table(vars_data, colWidths=[3*inch, 3.5*inch])
            vars_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('TOPPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
            ]))
            elements.append(vars_table)
            elements.append(Spacer(1, 0.2*inch))

        # Evaluaciones psicológicas
        if evaluations:
            elements.append(Paragraph("4. EVALUACIONES PSICOLÓGICAS", self.styles['CustomHeading']))

            for idx, evaluation in enumerate(evaluations, 1):
                elements.append(Paragraph(
                    f"4.{idx}. Evaluación por {evaluation.evaluator_name}",
                    self.styles['Heading3']
                ))
                elements.append(Paragraph(
                    f"Fecha: {evaluation.evaluation_date.strftime('%d/%m/%Y')}",
                    self.styles['CustomBody']
                ))

                eval_data = [
                    ["Aspecto", "Padre", "Madre"],
                    ["Estabilidad Emocional",
                     f"{evaluation.father_emotional_stability or 'N/A'}",
                     f"{evaluation.mother_emotional_stability or 'N/A'}"],
                    ["Habilidades Parentales",
                     f"{evaluation.father_parenting_skills or 'N/A'}",
                     f"{evaluation.mother_parenting_skills or 'N/A'}"],
                    ["Vínculo con Menores",
                     f"{evaluation.father_bond_with_children or 'N/A'}",
                     f"{evaluation.mother_bond_with_children or 'N/A'}"],
                ]

                eval_table = Table(eval_data, colWidths=[2.5*inch, 2*inch, 2*inch])
                eval_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2ecc71')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                    ('TOPPADDING', (0, 0), (-1, -1), 8),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
                ]))
                elements.append(eval_table)

                # Recomendación
                elements.append(Paragraph("<b>Recomendación:</b>", self.styles['CustomBody']))
                elements.append(Paragraph(evaluation.recommendation, self.styles['CustomBody']))

                if evaluation.custody_recommendation:
                    elements.append(Paragraph(
                        f"<b>Custodia Recomendada:</b> {evaluation.custody_recommendation.title()}",
                        self.styles['CustomBody']
                    ))

                elements.append(Spacer(1, 0.15*inch))

        # Documentos adjuntos
        if documents:
            elements.append(Paragraph("5. DOCUMENTOS ADJUNTOS", self.styles['CustomHeading']))

            docs_data = [["N°", "Tipo", "Título", "Fecha"]]
            for idx, doc in enumerate(documents, 1):
                docs_data.append([
                    str(idx),
                    doc.document_type.value.replace('_', ' ').title(),
                    doc.title[:40] + "..." if len(doc.title) > 40 else doc.title,
                    doc.upload_date.strftime("%d/%m/%Y")
                ])

            docs_table = Table(docs_data, colWidths=[0.5*inch, 1.5*inch, 3*inch, 1.5*inch])
            docs_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e67e22')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
            ]))
            elements.append(docs_table)
            elements.append(Spacer(1, 0.2*inch))

        # Sentencia (si existe)
        if case.verdict_custody or case.verdict_reasoning:
            elements.append(PageBreak())
            elements.append(Paragraph("6. SENTENCIA", self.styles['CustomHeading']))

            if case.verdict_custody:
                elements.append(Paragraph(
                    f"<b>Custodia Otorgada:</b> {case.verdict_custody.value.title()}",
                    self.styles['CustomBody']
                ))

            if case.verdict_alimony:
                elements.append(Paragraph(
                    f"<b>Pensión Alimenticia:</b> ${case.verdict_alimony:.2f} mensuales",
                    self.styles['CustomBody']
                ))

            if case.verdict_visitation:
                elements.append(Paragraph(
                    f"<b>Régimen de Visitas:</b> {case.verdict_visitation}",
                    self.styles['CustomBody']
                ))

            elements.append(Spacer(1, 0.15*inch))

            if case.verdict_reasoning:
                elements.append(Paragraph("<b>Razonamiento Legal:</b>", self.styles['CustomBody']))
                elements.append(Paragraph(case.verdict_reasoning, self.styles['CustomBody']))

            if case.verdict_confidence:
                elements.append(Spacer(1, 0.15*inch))
                elements.append(Paragraph(
                    f"<b>Nivel de Confianza:</b> {case.verdict_confidence * 100:.0f}%",
                    self.styles['CustomBody']
                ))

        # Pie de página
        elements.append(Spacer(1, 0.5*inch))
        elements.append(Paragraph(
            f"<i>Informe generado el {datetime.now().strftime('%d/%m/%Y a las %H:%M')}</i>",
            self.styles['Normal']
        ))

        # Construir PDF
        doc.build(elements)
        buffer.seek(0)

        return buffer

    def generate_statistics_report(self, statistics: dict) -> BytesIO:
        """
        Genera un informe de estadísticas generales
        """
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.75*inch, bottomMargin=0.75*inch)

        elements = []

        # Título
        elements.append(Paragraph(
            "INFORME DE ESTADÍSTICAS DEL SISTEMA",
            self.styles['CustomTitle']
        ))
        elements.append(Spacer(1, 0.3*inch))

        # Resumen general
        elements.append(Paragraph("1. RESUMEN GENERAL", self.styles['CustomHeading']))

        summary_data = [
            ["Total de Casos:", str(statistics.get('total_cases', 0))],
            ["Casos Pendientes:", str(statistics.get('pending_cases', 0))],
            ["Casos en Análisis:", str(statistics.get('in_analysis_cases', 0))],
            ["Casos Resueltos:", str(statistics.get('resolved_cases', 0))],
            ["Promedio Días Resolución:", f"{statistics.get('average_resolution_days', 0):.1f} días"],
            ["Promedio Pensión Alimenticia:", f"${statistics.get('average_alimony', 0):.2f}"],
        ]

        summary_table = Table(summary_data, colWidths=[3*inch, 3.5*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ]))
        elements.append(summary_table)
        elements.append(Spacer(1, 0.3*inch))

        # Casos por tipo
        if 'by_type' in statistics:
            elements.append(Paragraph("2. CASOS POR TIPO", self.styles['CustomHeading']))

            type_data = [["Tipo de Caso", "Cantidad"]]
            for case_type, count in statistics['by_type'].items():
                type_data.append([case_type.replace('_', ' ').title(), str(count)])

            type_table = Table(type_data, colWidths=[4*inch, 2.5*inch])
            type_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                ('ALIGN', (1, 0), (1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
                ('TOPPADDING', (0, 0), (-1, -1), 10),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
            ]))
            elements.append(type_table)
            elements.append(Spacer(1, 0.3*inch))

        # Custodia otorgada
        if 'by_verdict_custody' in statistics:
            elements.append(Paragraph("3. CUSTODIA OTORGADA", self.styles['CustomHeading']))

            custody_data = [["Tipo de Custodia", "Cantidad"]]
            for custody_type, count in statistics['by_verdict_custody'].items():
                custody_data.append([custody_type.title(), str(count)])

            custody_table = Table(custody_data, colWidths=[4*inch, 2.5*inch])
            custody_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2ecc71')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                ('ALIGN', (1, 0), (1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
                ('TOPPADDING', (0, 0), (-1, -1), 10),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
            ]))
            elements.append(custody_table)

        # Pie de página
        elements.append(Spacer(1, 0.5*inch))
        elements.append(Paragraph(
            f"<i>Informe generado el {datetime.now().strftime('%d/%m/%Y a las %H:%M')}</i>",
            self.styles['Normal']
        ))

        # Construir PDF
        doc.build(elements)
        buffer.seek(0)

        return buffer


def get_report_generator() -> ReportGenerator:
    """
    Función helper para obtener una instancia del generador de reportes
    """
    return ReportGenerator()
