from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import os
import shutil

from backend.config import TEMPLATES_DIR, TEMP_DIR
from backend.logic_parser import analyze_template
from backend.logic_generator import generate_document_pdf

app = FastAPI(title="Generador de Documentos Institucionales")

# Configurar CORS para permitir peticiones desde index.html local
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/templates")
def list_templates():
    """Lista los archivos .docx disponibles."""
    if not os.path.exists(TEMPLATES_DIR):
        return []
    files = [f for f in os.listdir(TEMPLATES_DIR) if f.endswith(".docx") and not f.startswith("~$")]
    return [{"name": f, "path": f} for f in files]

@app.get("/templates/{filename}/schema")
def get_template_schema(filename: str):
    """Devuelve los campos detectados en el documento."""
    path = os.path.join(TEMPLATES_DIR, filename)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Plantilla no encontrada")
    
    schema = analyze_template(path)
    return {"filename": filename, "fields": schema}

@app.post("/preview-docx")
def preview_docx(payload: dict = Body(...)):
    """Genera el DOCX relleno y lo devuelve para renderizado cliente (rápido)."""
    filename = payload.get("filename")
    data = payload.get("data", {})
    path = os.path.join(TEMPLATES_DIR, filename)

    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Plantilla no encontrada")
    
    try:
        # Usamos la función que YA existía para rellenar DOCX
        # generate_docx_filled está en logic_generator imports? Revisar imports.
        from backend.logic_generator import generate_docx_filled
        docx_path = generate_docx_filled(path, data)
        return FileResponse(docx_path, media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document", filename="preview.docx")
    except Exception as e:
        print(e)
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate")
def generate_pdf_endpoint(payload: dict = Body(...)):
    """Genera PDF Final para descargar/imprimir."""
    filename = payload.get("filename")
    data = payload.get("data", {})
    path = os.path.join(TEMPLATES_DIR, filename)

    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Plantilla no encontrada")
        
    try:
        pdf_path, docx_path = generate_document_pdf(path, data)
        return FileResponse(pdf_path, media_type="application/pdf", filename="documento.pdf")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
