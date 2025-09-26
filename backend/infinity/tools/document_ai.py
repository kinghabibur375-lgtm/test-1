from .registry import tool
import pdfplumber, os
from docx import Document
import openpyxl

@tool(name="doc.read_pdf", description="Read text from a PDF file (best-effort).")
def read_pdf(args: dict):
    path = args.get("path")
    if not path or not os.path.exists(path):
        return {"error":"path required"}
    texts = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            texts.append(page.extract_text() or "")
    return {"text": "\n".join(texts)[:20000]}

@tool(name="doc.read_docx", description="Read text from a Word .docx file.")
def read_docx(args: dict):
    path = args.get("path")
    if not path or not os.path.exists(path):
        return {"error":"path required"}
    d = Document(path)
    text = "\n".join(p.text for p in d.paragraphs)
    return {"text": text[:20000]}

@tool(name="doc.read_xlsx", description="Read values from an Excel .xlsx file (first sheet).")
def read_xlsx(args: dict):
    path = args.get("path")
    if not path or not os.path.exists(path):
        return {"error":"path required"}
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb.active
    rows = []
    for row in ws.iter_rows(values_only=True):
        rows.append([str(c) if c is not None else "" for c in row])
    return {"rows": rows[:200]}
