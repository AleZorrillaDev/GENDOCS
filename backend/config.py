# Configuración de Rutas
import os

# Ruta real solicitada por el usuario
TEMPLATES_DIR = r"D:\PLANTILLAS"

# Asegurar que exista (si es local) o usar fallback si falla (aunque backend local debería tener acceso)
if not os.path.exists(TEMPLATES_DIR):
    # Fallback para desarrollo si no existe el D:
    print(f"ADVERTENCIA: No se encontró {TEMPLATES_DIR}, usando carpeta local 'plantillas'")
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    TEMPLATES_DIR = os.path.join(BASE_DIR, "plantillas") 

if not os.path.exists(TEMPLATES_DIR):
    os.makedirs(TEMPLATES_DIR)

print(f"Usando directorio de plantillas: {TEMPLATES_DIR}")

import tempfile

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Usar carpeta temporal del sistema para evitar que Live Server recargue la página al detectar cambios
TEMP_DIR = os.path.join(tempfile.gettempdir(), "app_esquelas_temp")
if not os.path.exists(TEMP_DIR):
    os.makedirs(TEMP_DIR)


