# 🔑 Configurar API Key de Claude

## Paso 1: Obtener API Key

1. Ve a [Anthropic Console](https://console.anthropic.com/)
2. Crea una cuenta o inicia sesión
3. Navega a "API Keys" en el menú lateral
4. Click en "Create Key"
5. Copia la key (comienza con `sk-ant-...`)

⚠️ **IMPORTANTE:** Guarda la key en un lugar seguro. Solo se muestra una vez.

## Paso 2: Agregar API Key al Proyecto

### Opción A: Editar archivo .env

1. Abre el archivo `.env` (está en la raíz del proyecto)

2. Localiza la línea:
   ```env
   ANTHROPIC_API_KEY=your_claude_api_key_here
   ```

3. Reemplaza `your_claude_api_key_here` con tu API key real:
   ```env
   ANTHROPIC_API_KEY=sk-ant-api03-tu-key-real-aqui
   ```

4. Guarda el archivo

### Opción B: Crear .env desde cero

Si el archivo `.env` no existe:

```bash
# Windows
copy .env.example .env

# Linux/Mac
cp .env.example .env
```

Luego edita `.env` y agrega tu API key.

## Paso 3: Verificar Configuración

Ejecuta este comando para verificar que todo está configurado correctamente:

```bash
python scripts/config.py
```

**Salida esperada:**
```
Configuration is valid!
Project root: D:\Users\rafael.rivas\research-automation
Input CSV: D:\Users\rafael.rivas\research-automation\input\financial_products_rows.csv
Claude Model: claude-3-5-sonnet-20241022
```

**Si ves errores:**
- Verifica que el archivo `.env` existe
- Verifica que la API key está correctamente escrita
- No debe haber espacios antes/después del signo `=`

## Estructura Correcta del .env

```env
# Claude API Configuration
ANTHROPIC_API_KEY=sk-ant-api03-xxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# Google Sheets Configuration (Optional)
GOOGLE_SHEETS_ENABLED=false
GOOGLE_CREDENTIALS_FILE=credentials.json
GOOGLE_SPREADSHEET_ID=

# Web Scraping Configuration
REQUEST_TIMEOUT=30
MAX_RETRIES=3
RATE_LIMIT_DELAY=2

# Processing Configuration
BATCH_SIZE=10
MAX_CONCURRENT_REQUESTS=5

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/automation.log

# Output Configuration
OUTPUT_FORMAT=csv
VALIDATION_OUTPUT_PATH=output/validation_queue/
ENRICHED_OUTPUT_PATH=output/enriched_data/
SCRAPED_OUTPUT_PATH=output/scraped_data/
```

## 🔒 Seguridad

### ✅ DO (Hacer)
- ✅ Mantener la API key en el archivo `.env`
- ✅ Agregar `.env` a `.gitignore` (ya está incluido)
- ✅ No compartir tu API key
- ✅ Usar variables de entorno
- ✅ Rotar la key si se compromete

### ❌ DON'T (No Hacer)
- ❌ NUNCA commitear `.env` a git
- ❌ NUNCA hardcodear la API key en scripts
- ❌ NUNCA compartir capturas con la API key visible
- ❌ NUNCA enviar `.env` por email/Slack
- ❌ NUNCA subir `.env` a repositorios públicos

## 💰 Verificar Créditos

Para verificar tu balance de créditos:

1. Ve a [Anthropic Console](https://console.anthropic.com/)
2. Click en "Usage" o "Billing"
3. Verifica tu balance actual

**Recomendado:** Tener al menos $5 USD para procesar 143 productos.

## 🧪 Probar la Conexión

Crea un archivo `test_api.py`:

```python
import os
from dotenv import load_dotenv
from anthropic import Anthropic

# Load environment
load_dotenv()

# Get API key
api_key = os.getenv('ANTHROPIC_API_KEY')

if not api_key:
    print("❌ Error: API key not found")
    exit(1)

print(f"✅ API key found: {api_key[:20]}...")

# Test connection
try:
    client = Anthropic(api_key=api_key)
    message = client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=100,
        messages=[
            {"role": "user", "content": "Responde solo: 'Conexión exitosa'"}
        ]
    )
    print(f"✅ Claude responde: {message.content[0].text}")
    print("🎉 Configuración correcta!")

except Exception as e:
    print(f"❌ Error al conectar con Claude: {str(e)}")
```

Ejecuta:
```bash
python test_api.py
```

## 🔄 Rotar API Key

Si necesitas cambiar tu API key:

1. Ve a [Anthropic Console](https://console.anthropic.com/)
2. Elimina la key antigua (si está comprometida)
3. Crea nueva key
4. Actualiza `.env` con la nueva key
5. Ejecuta `python scripts/config.py` para verificar

## 📋 Checklist de Configuración

- [ ] Cuenta de Anthropic creada
- [ ] API key generada
- [ ] Archivo `.env` existe
- [ ] API key agregada a `.env`
- [ ] Sin espacios extras en `.env`
- [ ] Ejecutado `python scripts/config.py` exitosamente
- [ ] (Opcional) Probado con `test_api.py`
- [ ] Balance de créditos verificado ($5+ recomendado)

---

**¿Todo listo?** Ahora puedes ejecutar:
```bash
python run_pipeline.py
```
