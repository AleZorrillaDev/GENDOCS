from docxtpl import DocxTemplate
from docx2pdf import convert
import os
import uuid
import pythoncom  # Needed for COM threading in FastAPI
from datetime import datetime
import mammoth  # FAST PREVIEW
from backend.config import TEMP_DIR

# Base de datos simulada de textos legales
LEGAL_TEXTS = {
    "5211": "De conformidad con el Artículo 33 del Código Tributario, la deuda se actualizará con la TIM vigente...",
    "default": "Base legal genérica del procedimiento administrativo."
}

def get_month_name(month_idx):
    months = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
    return months[month_idx - 1]

def generate_docx_filled(template_path: str, data: dict):
    if not os.path.exists(template_path):
        raise FileNotFoundError("Plantilla no encontrada")

    # 1. Preparar Contexto (Igual que antes)
    context = data.copy()
    current_date = datetime.now()
    
    for key, val in data.items():
        if key.startswith("fecha") and val and isinstance(val, str) and "-" in val:
            try:
                dt = datetime.strptime(val, "%Y-%m-%d")
                long_date = f"{dt.day} de {get_month_name(dt.month)} de {dt.year}"
                context[key + "_larga"] = long_date
            except:
                pass

    for code, text in LEGAL_TEXTS.items():
        context[f"texto_legal_{code}"] = text

    # 2. Renderizar DOCX
    doc = DocxTemplate(template_path)
    doc.render(context)
    
    output_filename = f"gen_{uuid.uuid4().hex}"
    docx_path = os.path.join(TEMP_DIR, output_filename + ".docx")
    doc.save(docx_path)
    
    return docx_path

def generate_preview_html(template_path: str, data: dict):
    """
    Genera una vista previa HTML ultrarrápida usando Mammoth.
    """
    # 1. Generar DOCX temporal relleno
    docx_path = generate_docx_filled(template_path, data)
    
    # 2. Convertir a HTML optimizado
    with open(docx_path, "rb") as docx_file:
        result = mammoth.convert_to_html(docx_file)
        html = result.value
        
    return html

def generate_document_pdf(template_path: str, data: dict):
    """
    Genera el PDF final (Lento, alta fidelidad).
    """
    docx_path = generate_docx_filled(template_path, data)
    pdf_path = docx_path.replace(".docx", ".pdf")
    
    try:
        pythoncom.CoInitialize()
        convert(docx_path, pdf_path)
    except Exception as e:
        print(f"Error conversión PDF: {e}")
        raise e
        
    return pdf_path, docx_path

