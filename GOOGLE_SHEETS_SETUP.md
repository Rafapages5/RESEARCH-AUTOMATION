# 📊 Configuración de Google Sheets (Opcional)

Esta guía te muestra cómo integrar el sistema con Google Sheets para validación en línea y colaboración en equipo.

## ¿Por qué usar Google Sheets?

**Ventajas:**
- ✅ Colaboración en tiempo real
- ✅ Acceso desde cualquier dispositivo
- ✅ Historial de cambios automático
- ✅ Comentarios y asignaciones de tareas
- ✅ No requiere Excel

**Desventajas:**
- ❌ Configuración más compleja
- ❌ Límites de API de Google
- ❌ Requiere cuenta de Google Cloud

## 🔧 Configuración (15-20 minutos)

### Paso 1: Crear Proyecto en Google Cloud

1. Ir a [Google Cloud Console](https://console.cloud.google.com/)
2. Crear nuevo proyecto: "Raisket Product Enrichment"
3. Esperar a que se cree el proyecto

### Paso 2: Habilitar APIs

1. En el menú lateral, ir a "APIs & Services" > "Library"
2. Buscar y habilitar:
   - **Google Sheets API**
   - **Google Drive API**

### Paso 3: Crear Credenciales de Servicio

1. Ir a "APIs & Services" > "Credentials"
2. Click en "Create Credentials" > "Service Account"
3. Configurar:
   - **Service account name:** `raisket-automation`
   - **Service account ID:** `raisket-automation`
   - Click "Create and Continue"
4. Rol: Seleccionar "Editor"
5. Click "Done"

### Paso 4: Generar Clave JSON

1. En la lista de Service Accounts, click en el que creaste
2. Ir a la pestaña "Keys"
3. Click "Add Key" > "Create new key"
4. Seleccionar "JSON"
5. Click "Create"
6. Se descargará un archivo JSON

### Paso 5: Configurar Credenciales

1. Renombrar el archivo descargado a `credentials.json`
2. Mover `credentials.json` al directorio raíz del proyecto:
   ```
   research-automation/
   ├── credentials.json  ← Aquí
   ├── scripts/
   └── ...
   ```

### Paso 6: Crear Google Spreadsheet

1. Ir a [Google Sheets](https://sheets.google.com)
2. Crear nueva hoja de cálculo
3. Nombrarla: "Raisket Products - Validation Queue"
4. Copiar el ID de la hoja (está en la URL):
   ```
   https://docs.google.com/spreadsheets/d/[SPREADSHEET_ID]/edit
                                          ^^^^^^^^^^^^^^^^^^^
   ```

### Paso 7: Compartir Sheet con Service Account

1. En el archivo `credentials.json`, buscar el campo `client_email`
   ```json
   {
     "client_email": "raisket-automation@xxxxx.iam.gserviceaccount.com",
     ...
   }
   ```
2. En Google Sheets, click "Share"
3. Pegar el email del service account
4. Darle permisos de "Editor"
5. Click "Send"

### Paso 8: Configurar Variables de Entorno

Editar `.env`:

```env
# Google Sheets Configuration
GOOGLE_SHEETS_ENABLED=true
GOOGLE_CREDENTIALS_FILE=credentials.json
GOOGLE_SPREADSHEET_ID=tu_spreadsheet_id_aqui
```

## 📝 Crear Script de Exportación a Sheets

Crear `scripts/04_export_to_sheets.py`:

```python
"""
Script 4: Export to Google Sheets
Exports validation data to Google Sheets
"""
import sys
from pathlib import Path
import pandas as pd
import gspread
from oauth2client.service_account import ServiceAccountCredentials

sys.path.append(str(Path(__file__).parent))

from config import (
    GOOGLE_CREDENTIALS_FILE, GOOGLE_SPREADSHEET_ID,
    VALIDATION_QUEUE_DIR, LOG_FILE
)
from utils import setup_logger, load_json

logger = setup_logger("sheets_export", LOG_FILE)


def export_to_sheets():
    """Export validation data to Google Sheets"""

    # Setup credentials
    scope = [
        'https://spreadsheets.google.com/feeds',
        'https://www.googleapis.com/auth/drive'
    ]

    creds = ServiceAccountCredentials.from_json_keyfile_name(
        GOOGLE_CREDENTIALS_FILE,
        scope
    )
    client = gspread.authorize(creds)

    # Open spreadsheet
    logger.info(f"Opening spreadsheet: {GOOGLE_SPREADSHEET_ID}")
    spreadsheet = client.open_by_key(GOOGLE_SPREADSHEET_ID)

    # Load latest validation CSV
    csv_files = list(VALIDATION_QUEUE_DIR.glob("validation_queue_*.csv"))
    if not csv_files:
        logger.error("No validation CSV found")
        return

    latest_csv = max(csv_files, key=lambda p: p.stat().st_mtime)
    logger.info(f"Loading: {latest_csv}")

    df = pd.read_csv(latest_csv)

    # Create or update worksheet
    try:
        worksheet = spreadsheet.worksheet("Validation Queue")
        worksheet.clear()
    except:
        worksheet = spreadsheet.add_worksheet(
            title="Validation Queue",
            rows=len(df) + 1,
            cols=len(df.columns)
        )

    # Update data
    logger.info("Uploading to Google Sheets...")
    worksheet.update([df.columns.values.tolist()] + df.values.tolist())

    # Format headers
    worksheet.format('1', {
        'backgroundColor': {'red': 0.2, 'green': 0.6, 'blue': 0.8},
        'textFormat': {'bold': True, 'foregroundColor': {'red': 1, 'green': 1, 'blue': 1}}
    })

    # Freeze header row
    worksheet.freeze(rows=1)

    logger.info("✅ Export complete!")
    print(f"\n🎉 Data exported to Google Sheets!")
    print(f"📊 View at: https://docs.google.com/spreadsheets/d/{GOOGLE_SPREADSHEET_ID}")


if __name__ == "__main__":
    export_to_sheets()
```

## 🚀 Uso

### Exportar a Google Sheets

Después de ejecutar el pipeline completo:

```bash
python scripts/04_export_to_sheets.py
```

### Workflow Completo con Sheets

```bash
# 1. Ejecutar pipeline
python run_pipeline.py

# 2. Exportar a Google Sheets
python scripts/04_export_to_sheets.py

# 3. Validar en Google Sheets (en navegador)
# 4. Descargar CSV validado cuando termines
```

## 🔒 Seguridad

### ⚠️ IMPORTANTE

1. **NUNCA** commitear `credentials.json` a git
2. **NUNCA** compartir `credentials.json` públicamente
3. Agregar a `.gitignore`:
   ```
   credentials.json
   token.json
   ```

### Rotar Credenciales

Si las credenciales se comprometen:

1. Ir a Google Cloud Console
2. Ir a "Service Accounts"
3. Eliminar la clave comprometida
4. Crear nueva clave
5. Actualizar `credentials.json`

## 📊 Tips de Validación en Sheets

### Filtros Útiles

1. **Productos que necesitan revisión:**
   - Filtrar columna `needs_review` = TRUE

2. **Por completitud:**
   - Ordenar por `completeness_score` ascendente

3. **Por categoría:**
   - Filtrar columna `category`

### Formato Condicional

Aplicar formato condicional para facilitar validación:

1. **Completeness Score:**
   - Verde: > 75%
   - Amarillo: 50-75%
   - Rojo: < 50%

2. **Needs Review:**
   - Rojo: TRUE
   - Verde: FALSE

### Colaboración en Equipo

1. Asignar categorías a diferentes personas:
   - Persona A: Tarjetas de crédito
   - Persona B: Préstamos personales
   - Persona C: Inversiones

2. Usar comentarios para preguntas

3. Usar checkboxes para `validated` column

## 🐛 Troubleshooting

### Error: "Insufficient Permission"

**Solución:** Verificar que el service account tiene permisos de Editor en la hoja.

### Error: "File not found: credentials.json"

**Solución:** Verificar ruta del archivo en `.env`:
```env
GOOGLE_CREDENTIALS_FILE=credentials.json
```

### Error: "Quota exceeded"

**Solución:** Google Sheets tiene límites de API. Esperar un momento y reintentar.

### Error: "Worksheet not found"

**Solución:** El script creará automáticamente la worksheet si no existe.

## 💰 Costos

**Google Cloud / Sheets:**
- ✅ **GRATIS** para uso normal
- Límites generosos de API
- Sin cargos para este volumen de datos

## 📚 Recursos

- [Google Sheets API Docs](https://developers.google.com/sheets/api)
- [gspread Documentation](https://gspread.readthedocs.io/)
- [Service Account Guide](https://cloud.google.com/iam/docs/service-accounts)

---

**¿Prefieres CSV simple?** La funcionalidad de Google Sheets es completamente opcional. El sistema funciona perfectamente con CSVs locales.
