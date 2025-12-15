from docxtpl import DocxTemplate
import os
import re

def analyze_template(file_path: str):
    """
    Lee un archivo .docx y detecta las variables {{...}}
    Clasifica las variables según su prefijo.
    """
    if not os.path.exists(file_path):
        return None

    try:
        doc = DocxTemplate(file_path)
        # docxtpl extrae las variables Jinja2 {{ var }}
        vars_found = doc.get_undeclared_template_variables()
        
        schema = []
        
        # Ordenar variables para que aparezcan en orden consistente (opcional)
        # O intentar mantener orden de aparición (más difícil con docxtpl puro)
        sorted_vars = sorted(list(vars_found))

        for var in sorted_vars:
            label = var.replace("_", " ").title()
            field_type = "text"
            options = []
            
            if var.startswith("fecha_"):
                field_type = "date"
                label = var.replace("fecha_", "").replace("_", " ").title()
                
            elif var.startswith("firmante_"):
                field_type = "select"
                label = "Firmante"
                # Opciones hardcodeadas o configurables. 
                # El usuario dijo: "Juan Pérez – Jefe de Área"
                options = [
                    "Juan Pérez - Jefe de Área",
                    "María López - Analista Legal",
                    "Carlos Ruiz - Supervisor"
                ]
            
            elif var.startswith("tabla_"):
                field_type = "table"
                label = "Detalle (" + var.replace("tabla_", "") + ")"
                
            elif var.startswith("texto_legal_"):
                # Estos campos son automáticos, el usuario NO los edita
                field_type = "readonly"
                label = "Texto Legal (" + var.split('_')[-1] + ")"
            
            schema.append({
                "key": var,
                "label": label,
                "type": field_type,
                "options": options
            })
            
        return schema

    except Exception as e:
        print(f"Error parseando {file_path}: {e}")
        return []
