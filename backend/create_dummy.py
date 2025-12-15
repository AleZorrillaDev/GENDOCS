from docx import Document

def create_dummy():
    doc = Document()
    doc.add_heading('ESQUELA N° {{numero_esquela}}', 0)
    
    p = doc.add_paragraph('Lima, {{fecha_larga}}')
    p = doc.add_paragraph('Señor(a): {{nombre}}')
    p = doc.add_paragraph('RUC: {{ruc}}')
    p = doc.add_paragraph('Domicilio: {{domicilio}}')
    
    doc.add_heading('ASUNTO: {{asunto}}', level=1)
    
    doc.add_paragraph('Estimado contribuyente, se le notifica que...')
    
    doc.add_paragraph('{{texto_legal_5211}}')
    
    doc.add_paragraph('Atentamente,')
    doc.add_paragraph('{{firmante_nombre}}')
    
    doc.save('plantillas/Esquela_Ejemplo_5211.docx')
    print("Dummy creado.")

if __name__ == "__main__":
    create_dummy()
