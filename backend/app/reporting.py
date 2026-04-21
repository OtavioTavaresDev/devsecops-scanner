import io
from typing import Dict, Any
from datetime import datetime
import json

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
import openpyxl
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

def generate_pdf_report(scan_data: Dict[str, Any]) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            leftMargin=2*cm, rightMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle('Title', parent=styles['Heading1'], fontSize=18, spaceAfter=12)
    heading2_style = ParagraphStyle('Heading2', parent=styles['Heading2'], fontSize=14, spaceAfter=8)
    normal_style = styles['Normal']
    
    story = []
    story.append(Paragraph("Relatório de Segurança - DevSecOps Scanner", title_style))
    story.append(Spacer(1, 0.5*cm))
    story.append(Paragraph(f"Repositório: {scan_data['repo_url']}", heading2_style))
    story.append(Paragraph(f"Data da análise: {scan_data.get('updated_at', scan_data['created_at'])}", normal_style))
    story.append(Spacer(1, 0.3*cm))
    
    result = scan_data.get('result') or {}
    summary = result.get('summary', {})
    vulnerabilities = result.get('vulnerabilities', [])
    
    story.append(Paragraph("Resumo Executivo", heading2_style))
    total_vulns = len(vulnerabilities)
    if total_vulns == 0:
        story.append(Paragraph("Nenhuma vulnerabilidade conhecida foi encontrada nas dependências analisadas.", normal_style))
    else:
        crit = summary.get('critical', 0)
        high = summary.get('high', 0)
        medium = summary.get('medium', 0)
        low = summary.get('low', 0)
        story.append(Paragraph(f"Foram identificadas {total_vulns} vulnerabilidades:", normal_style))
        story.append(Paragraph(f"• Críticas: {crit}  • Altas: {high}  • Médias: {medium}  • Baixas: {low}", normal_style))
        story.append(Paragraph("Recomenda-se a atualização imediata dos pacotes com severidade Crítica e Alta.", normal_style))
    story.append(Spacer(1, 0.5*cm))
    
    if vulnerabilities:
        story.append(Paragraph("Detalhamento Técnico", heading2_style))
        data = [["Pacote", "Severidade", "ID", "Recomendação"]]
        for v in vulnerabilities:
            data.append([
                v.get('package', 'N/A'),
                v.get('severity', 'low').upper(),
                v.get('id', 'N/A'),
                (v.get('fix_recommendation', '') or 'Atualizar para versão mais recente')[:50] + "..."
            ])
        table = Table(data, colWidths=[4*cm, 2*cm, 3*cm, 7*cm])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.grey),
            ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
            ('ALIGN', (0,0), (-1,-1), 'LEFT'),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,0), 10),
            ('BOTTOMPADDING', (0,0), (-1,0), 12),
            ('BACKGROUND', (0,1), (-1,-1), colors.beige),
            ('GRID', (0,0), (-1,-1), 1, colors.black),
        ]))
        story.append(table)
    
    story.append(Spacer(1, 0.5*cm))
    story.append(Paragraph("Recomendações Gerais", heading2_style))
    rec_text = """
    • Mantenha todas as dependências atualizadas regularmente.
    • Para Node.js: execute `npm audit fix`.
    • Para Python: utilize `safety check` e atualize os pacotes listados.
    """
    for line in rec_text.strip().split('\n'):
        if line.strip():
            story.append(Paragraph(line.strip(), normal_style))
    
    doc.build(story)
    buffer.seek(0)
    return buffer.read()

def generate_excel_report(scan_data: Dict[str, Any]) -> bytes:
    wb = openpyxl.Workbook()
    ws_summary = wb.active
    ws_summary.title = "Resumo"
    ws_summary['A1'] = "Relatório de Segurança - DevSecOps Scanner"
    ws_summary['A1'].font = Font(size=16, bold=True)
    ws_summary.merge_cells('A1:D1')
    ws_summary['A3'] = "Repositório:"
    ws_summary['B3'] = scan_data['repo_url']
    ws_summary['A4'] = "Data da Análise:"
    ws_summary['B4'] = scan_data.get('updated_at', scan_data['created_at'])
    
    result = scan_data.get('result') or {}
    summary = result.get('summary', {})
    ws_summary['A6'] = "Total de Vulnerabilidades:"
    ws_summary['B6'] = len(result.get('vulnerabilities', []))
    ws_summary['A7'] = "Críticas:"; ws_summary['B7'] = summary.get('critical', 0)
    ws_summary['A8'] = "Altas:"; ws_summary['B8'] = summary.get('high', 0)
    ws_summary['A9'] = "Médias:"; ws_summary['B9'] = summary.get('medium', 0)
    ws_summary['A10'] = "Baixas:"; ws_summary['B10'] = summary.get('low', 0)
    
    ws_vuln = wb.create_sheet("Vulnerabilidades")
    headers = ["Pacote", "Severidade", "ID", "Descrição", "Recomendação"]
    ws_vuln.append(headers)
    for cell in ws_vuln[1]:
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color="DDDDDD", end_color="DDDDDD", fill_type="solid")
    for v in result.get('vulnerabilities', []):
        ws_vuln.append([
            v.get('package', ''),
            v.get('severity', '').upper(),
            v.get('id', ''),
            v.get('description', '')[:255],
            v.get('fix_recommendation', '')
        ])
    for col in range(1, 6):
        ws_vuln.column_dimensions[get_column_letter(col)].width = 25
    
    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer.read()

def generate_sql_dump(scan_data: Dict[str, Any]) -> str:
    sql_lines = []
    sql_lines.append("-- DevSecOps Scanner - SQL Dump para Scan ID {}".format(scan_data['id']))
    sql_lines.append("-- Gerado em {}".format(datetime.utcnow().isoformat()))
    sql_lines.append("")
    result_json = json.dumps(scan_data.get('result'))
    error_msg = (scan_data.get('error_message') or '').replace("'", "''")
    sql_lines.append(f"INSERT INTO scans (id, repo_url, status, created_at, updated_at, result, error_message) VALUES (")
    sql_lines.append(f"  {scan_data['id']}, '{scan_data['repo_url']}', '{scan_data['status']}',")
    sql_lines.append(f"  '{scan_data['created_at']}', '{scan_data.get('updated_at', '')}',")
    sql_lines.append(f"  '{result_json}'::jsonb, '{error_msg}')")
    sql_lines.append("ON CONFLICT (id) DO UPDATE SET")
    sql_lines.append("  status = EXCLUDED.status,")
    sql_lines.append("  updated_at = EXCLUDED.updated_at,")
    sql_lines.append("  result = EXCLUDED.result,")
    sql_lines.append("  error_message = EXCLUDED.error_message;")
    return "\n".join(sql_lines)
