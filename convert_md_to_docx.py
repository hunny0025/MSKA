"""
Convert AutoCare Master Documentation Markdown artifact to formatted DOCX for Maruti Suzuki Submission
"""

import sys
import re
from pathlib import Path
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

MD_PATH = Path(r"C:\Users\HP\.gemini\antigravity-ide\brain\6d16cd1e-a96c-419b-9fb9-6a472f635f11\AutoCare_Master_Functional_and_System_Documentation.md")
DOCX_PATH = Path(r"C:\Users\HP\.gemini\antigravity-ide\scratch\AutoCare\docs\AutoCare_Master_Functional_and_System_Documentation.docx")
ARTIFACT_DOCX_PATH = Path(r"C:\Users\HP\.gemini\antigravity-ide\brain\6d16cd1e-a96c-419b-9fb9-6a472f635f11\AutoCare_Master_Functional_and_System_Documentation.docx")

def set_cell_background(cell, hex_color):
    tcPr = cell._element.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._element.get_or_add_tcPr()
    tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
    tcPr.append(tcMar)

def set_table_borders(table, color="D3D3D3"):
    tblPr = table._element.xpath('w:tblPr')
    if tblPr:
        borders = parse_xml(f'<w:tblBorders {nsdecls("w")}><w:top w:val="single" w:sz="4" w:space="0" w:color="{color}"/><w:bottom w:val="single" w:sz="4" w:space="0" w:color="{color}"/><w:left w:val="none"/><w:right w:val="none"/><w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/><w:insideV w:val="none"/></w:tblBorders>')
        tblPr[0].append(borders)

def build_docx():
    doc = Document()
    
    # Page Setup
    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)
        
    # Styles
    styles = doc.styles
    normal_style = styles['Normal']
    normal_style.font.name = 'Calibri'
    normal_style.font.size = Pt(11)
    normal_style.font.color.rgb = RGBColor(0x22, 0x22, 0x22)
    
    lines = MD_PATH.read_text(encoding="utf-8").splitlines()
    
    in_table = False
    table_rows = []
    
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        
        # Table Processing
        if line.startswith("|") and line.endswith("|"):
            table_rows.append(line)
            i += 1
            continue
        elif table_rows:
            # Render accumulated table
            valid_rows = [r for r in table_rows if not re.match(r'^\|[\s:-|]+\|$', r)]
            if valid_rows:
                matrix = []
                for r in valid_rows:
                    cells = [c.strip() for c in r.split("|")[1:-1]]
                    matrix.append(cells)
                
                if matrix:
                    cols = len(matrix[0])
                    tbl = doc.add_table(rows=len(matrix), cols=cols)
                    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
                    set_table_borders(tbl)
                    
                    for r_idx, row_data in enumerate(matrix):
                        row = tbl.rows[r_idx]
                        for c_idx, val in enumerate(row_data):
                            if c_idx < len(row.cells):
                                cell = row.cells[c_idx]
                                cell.text = val
                                set_cell_margins(cell, 120, 120, 150, 150)
                                if r_idx == 0:
                                    set_cell_background(cell, "1F4E78") # Deep Blue Header
                                    for p in cell.paragraphs:
                                        for run in p.runs:
                                            run.font.bold = True
                                            run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                                else:
                                    if r_idx % 2 == 1:
                                        set_cell_background(cell, "F2F4F8") # Alternating Row
                    doc.add_paragraph() # Spacing
            table_rows = []
            
        if not line:
            i += 1
            continue
            
        # Headings
        if line.startswith("# "):
            p = doc.add_paragraph()
            run = p.add_run(line[2:].strip())
            run.font.name = 'Calibri'
            run.font.size = Pt(24)
            run.font.bold = True
            run.font.color.rgb = RGBColor(0x1F, 0x4E, 0x78)
            p.paragraph_format.space_before = Pt(18)
            p.paragraph_format.space_after = Pt(8)
        elif line.startswith("## "):
            p = doc.add_paragraph()
            run = p.add_run(line[3:].strip())
            run.font.name = 'Calibri'
            run.font.size = Pt(18)
            run.font.bold = True
            run.font.color.rgb = RGBColor(0x2E, 0x75, 0xB6)
            p.paragraph_format.space_before = Pt(14)
            p.paragraph_format.space_after = Pt(6)
        elif line.startswith("### "):
            p = doc.add_paragraph()
            run = p.add_run(line[4:].strip())
            run.font.name = 'Calibri'
            run.font.size = Pt(14)
            run.font.bold = True
            run.font.color.rgb = RGBColor(0x1F, 0x4E, 0x78)
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(4)
        elif line.startswith("#### "):
            p = doc.add_paragraph()
            run = p.add_run(line[5:].strip())
            run.font.name = 'Calibri'
            run.font.size = Pt(12)
            run.font.bold = True
            run.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(2)
        elif line.startswith("> "):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.4)
            run = p.add_run(line[2:].strip())
            run.font.italic = True
            run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
        elif line.startswith("- ") or line.startswith("* "):
            p = doc.add_paragraph(style='List Bullet')
            text = line[2:].strip()
            # Basic bold formatting replacement
            parts = re.split(r'(\*\*.*?\*\*)', text)
            for part in parts:
                if part.startswith("**") and part.endswith("**"):
                    r = p.add_run(part[2:-2])
                    r.font.bold = True
                else:
                    p.add_run(part)
        else:
            p = doc.add_paragraph()
            text = line.strip()
            parts = re.split(r'(\*\*.*?\*\*)', text)
            for part in parts:
                if part.startswith("**") and part.endswith("**"):
                    r = p.add_run(part[2:-2])
                    r.font.bold = True
                else:
                    p.add_run(part)
            p.paragraph_format.space_after = Pt(4)
            
        i += 1
        
    DOCX_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(DOCX_PATH))
    doc.save(str(ARTIFACT_DOCX_PATH))
    print(f"[SUCCESS] Generated DOCX at {DOCX_PATH}")

if __name__ == "__main__":
    build_docx()
