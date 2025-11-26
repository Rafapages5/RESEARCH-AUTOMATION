# Raisket Financial Products Research Automation

Sistema de semi-automatización para investigación y enriquecimiento de productos financieros usando web scraping y AI (Claude).

## 📋 Descripción

Este sistema automatiza el proceso de enriquecimiento de datos de productos financieros para Raisket, extrayendo información de sitios web oficiales y utilizando Claude AI para estructurar y validar la información.

## 🏗️ Estructura del Proyecto

```
research-automation/
├── input/                          # Datos de entrada
│   └── financial_products_rows.csv # CSV con productos
├── output/                         # Datos de salida
│   ├── scraped_data/              # Contenido extraído de URLs
│   ├── enriched_data/             # Datos enriquecidos con AI
│   └── validation_queue/          # CSVs para validación manual
├── scripts/                        # Scripts principales
│   ├── config.py                  # Configuración general
│   ├── utils.py                   # Funciones auxiliares
│   ├── 01_url_extractor.py        # Web scraping
│   ├── 02_ai_enricher.py          # Enriquecimiento con Claude
│   └── 03_create_validation_csv.py # Generación de CSVs
├── logs/                          # Logs de ejecución
├── requirements.txt               # Dependencias Python
├── .env.example                   # Ejemplo de configuración
└── README.md                      # Este archivo
```

## 🚀 Instalación

### 1. Requisitos Previos

- Python 3.9 o superior
- pip (gestor de paquetes de Python)
- Cuenta de Anthropic con API key

### 2. Instalación de Dependencias

```bash
# Crear entorno virtual (recomendado)
python -m venv venv

# Activar entorno virtual
# En Windows:
venv\Scripts\activate
# En Linux/Mac:
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```

### 3. Configuración

1. Copiar el archivo de ejemplo de configuración:
```bash
copy .env.example .env
```

2. Editar el archivo `.env` y agregar tu API key de Claude:
```env
ANTHROPIC_API_KEY=tu_api_key_aqui
```

3. Verificar que el archivo CSV de entrada existe en:
```
input/financial_products_rows.csv
```

## 📖 Uso del Sistema

### Flujo Completo de Trabajo

El sistema funciona en 3 pasos secuenciales:

#### **Paso 1: Extracción de URLs** (`01_url_extractor.py`)

Extrae contenido de los sitios web oficiales de los productos.

```bash
cd scripts
python 01_url_extractor.py
```

**¿Qué hace?**
- Lee el CSV de productos
- Extrae contenido de cada URL (`info_url`)
- Parsea HTML para obtener:
  - Título y meta descripción
  - Contenido principal de texto
  - Tablas (tasas, comisiones)
  - Listas (beneficios, requisitos)
  - Enlaces relevantes
- Guarda resultados en `output/scraped_data/`

**Output:**
- `scraped_data_YYYYMMDD_HHMMSS.json` - Datos completos extraídos
- `extraction_summary_YYYYMMDD_HHMMSS.csv` - Resumen de extracción
- `failed_urls_YYYYMMDD_HHMMSS.txt` - URLs que fallaron

#### **Paso 2: Enriquecimiento con AI** (`02_ai_enricher.py`)

Usa Claude AI para estructurar y enriquecer la información.

```bash
python 02_ai_enricher.py
```

**¿Qué hace?**
- Lee el CSV original y los datos extraídos
- Para cada producto:
  - Crea un prompt especializado
  - Envía a Claude API
  - Extrae información estructurada:
    - Anualidad
    - Tasas de interés
    - Requisitos de ingreso
    - Límites de crédito
    - Cashback/recompensas
    - Beneficios clave
    - Proceso de aplicación
    - Comisiones ocultas
    - Promociones
- Guarda productos enriquecidos

**Output:**
- `enriched_products_YYYYMMDD_HHMMSS.json` - Datos enriquecidos (JSON)
- `enriched_products_YYYYMMDD_HHMMSS.csv` - Datos enriquecidos (CSV)

**Nota:** Este paso consume créditos de API de Claude. Estima ~$0.01-0.03 USD por producto.

#### **Paso 3: Creación de CSV de Validación** (`03_create_validation_csv.py`)

Genera CSVs listos para validación manual.

```bash
python 03_create_validation_csv.py
```

**¿Qué hace?**
- Lee los datos enriquecidos
- Calcula score de completitud (0-100%)
- Identifica productos que necesitan revisión
- Genera múltiples archivos de validación

**Output:**
- `validation_queue_YYYYMMDD_HHMMSS.csv` - CSV completo para validación
- `validation_summary_YYYYMMDD_HHMMSS.txt` - Reporte estadístico
- `priority_list_YYYYMMDD_HHMMSS.csv` - Lista de prioridades

### Ejecución Individual de Scripts

Puedes ejecutar cualquier script individualmente si necesitas repetir un paso:

```bash
# Solo extracción de URLs
python scripts/01_url_extractor.py

# Solo enriquecimiento (requiere datos extraídos)
python scripts/02_ai_enricher.py

# Solo validación (requiere datos enriquecidos)
python scripts/03_create_validation_csv.py
```

## 📊 Validación Manual

### Proceso de Validación

1. Abrir `validation_queue_YYYYMMDD_HHMMSS.csv` en Excel o Google Sheets

2. Los productos están ordenados por prioridad:
   - Primero: productos que necesitan revisión (`needs_review = TRUE`)
   - Ordenados por `completeness_score` (menor a mayor)

3. Para cada producto:
   - Revisar la información enriquecida
   - Verificar contra el sitio web oficial (`info_url`)
   - Corregir datos incorrectos
   - Agregar notas en `validation_notes`
   - Marcar `validated = TRUE` cuando esté completo

4. Usar `priority_list_YYYYMMDD_HHMMSS.csv` para enfocarse en productos críticos

### Campos Importantes a Validar

- ✅ **annual_fee**: Anualidad correcta
- ✅ **interest_rate**: Tasa de interés precisa
- ✅ **min_income**: Ingreso mínimo requerido
- ✅ **key_benefits**: Beneficios principales (máx 8)
- ✅ **eligibility_requirements**: Requisitos de elegibilidad
- ✅ **cashback_percentage**: Porcentaje de cashback
- ✅ **hidden_fees**: Comisiones adicionales

## 🔧 Configuración Avanzada

### Variables de Entorno (.env)

```env
# Claude API
ANTHROPIC_API_KEY=sk-ant-xxxxx

# Google Sheets (Opcional)
GOOGLE_SHEETS_ENABLED=false
GOOGLE_CREDENTIALS_FILE=credentials.json
GOOGLE_SPREADSHEET_ID=your_id_here

# Web Scraping
REQUEST_TIMEOUT=30
MAX_RETRIES=3
RATE_LIMIT_DELAY=2

# Procesamiento
BATCH_SIZE=10
MAX_CONCURRENT_REQUESTS=5

# Logging
LOG_LEVEL=INFO
```

### Integración con Google Sheets (Opcional)

Para habilitar Google Sheets:

1. Crear proyecto en Google Cloud Console
2. Habilitar Google Sheets API
3. Crear credenciales de servicio
4. Descargar `credentials.json` al directorio raíz
5. Configurar en `.env`:
   ```env
   GOOGLE_SHEETS_ENABLED=true
   GOOGLE_SPREADSHEET_ID=tu_spreadsheet_id
   ```

## 📈 Métricas y Reportes

### Completeness Score

Cada producto recibe un score de completitud (0-100%) basado en:
- Presencia de campos importantes
- Calidad de la descripción
- URLs válidas
- Información financiera completa

### Interpretación del Score

- **76-100%**: Producto bien enriquecido, revisión rápida
- **51-75%**: Requiere validación moderada
- **26-50%**: Necesita enriquecimiento adicional
- **0-25%**: Requiere investigación manual completa

## 🔍 Troubleshooting

### Error: "ANTHROPIC_API_KEY not found"

**Solución:** Verificar que el archivo `.env` existe y contiene la API key:
```env
ANTHROPIC_API_KEY=sk-ant-tu_key_aqui
```

### Error: "No enriched data files found"

**Solución:** Ejecutar primero `02_ai_enricher.py` antes de `03_create_validation_csv.py`

### URLs que fallan en extracción

**Causas comunes:**
- Sitio requiere JavaScript (usar Selenium en lugar de requests)
- Rate limiting del sitio
- URL inválida o no accesible

**Solución:** Revisar `failed_urls_YYYYMMDD_HHMMSS.txt` y procesar manualmente

### Rate Limits de Claude API

**Síntoma:** Errores 429 (Too Many Requests)

**Solución:** Aumentar `RATE_LIMIT_DELAY` en `.env`:
```env
RATE_LIMIT_DELAY=5  # Esperar 5 segundos entre llamadas
```

## 💰 Estimación de Costos

### Claude API (Sonnet 3.5)

- **Entrada:** ~$3 / 1M tokens
- **Salida:** ~$15 / 1M tokens

**Estimación por producto:**
- Tokens de entrada: ~2,000 tokens
- Tokens de salida: ~500 tokens
- Costo por producto: ~$0.01-0.03 USD

**Para 143 productos:**
- Costo estimado: **$1.50 - $4.50 USD**

## 🛠️ Mantenimiento

### Actualizar Dependencias

```bash
pip install --upgrade -r requirements.txt
```

### Limpiar Archivos Temporales

```bash
# Windows
rmdir /s /q output\scraped_data
rmdir /s /q output\enriched_data
rmdir /s /q logs

# Linux/Mac
rm -rf output/scraped_data/*
rm -rf output/enriched_data/*
rm -rf logs/*
```

### Backup de Datos

Hacer backup regular de:
- `input/financial_products_rows.csv`
- `output/enriched_data/` (archivos más recientes)
- `output/validation_queue/` (CSVs validados)

## 📝 Notas Importantes

1. **Rate Limiting:** Respetar los límites de las APIs y sitios web
2. **Validación Manual:** La AI no es 100% precisa, siempre validar manualmente
3. **Actualizaciones:** Los datos financieros cambian, re-ejecutar periódicamente
4. **Privacidad:** No compartir API keys ni credentials

## 🤝 Contribuir

Este es un proyecto interno de Raisket. Para mejoras o bugs:

1. Documentar el problema en los logs
2. Proponer solución
3. Actualizar documentación si es necesario

## 📧 Soporte

Para preguntas o problemas, contactar al equipo de ingeniería de Raisket.

---

**Versión:** 1.0.0
**Última actualización:** 2025-11-26
**Autor:** Equipo de Ingeniería Raisket
