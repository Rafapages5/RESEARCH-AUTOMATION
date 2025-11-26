# 🚀 Guía de Inicio Rápido - Raisket Research Automation

Esta guía te ayudará a ejecutar el sistema de enriquecimiento en **menos de 10 minutos**.

## ✅ Pre-requisitos (5 minutos)

### 1. Instalar Python 3.9+

Verificar instalación:
```bash
python --version
```

Si no está instalado, descargar de: https://www.python.org/downloads/

### 2. Obtener API Key de Claude

1. Ir a: https://console.anthropic.com/
2. Crear cuenta o iniciar sesión
3. Ir a "API Keys"
4. Crear nueva API key
5. Copiar la key (empieza con `sk-ant-...`)

## 🔧 Configuración (3 minutos)

### 1. Instalar dependencias

Abrir terminal en el directorio del proyecto:

```bash
# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
# En Windows:
venv\Scripts\activate

# En Linux/Mac:
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```

### 2. Configurar API Key

Editar el archivo `.env` y agregar tu API key:

```env
ANTHROPIC_API_KEY=sk-ant-tu_key_aqui
```

## 🎯 Ejecución (2 minutos para iniciar)

### Opción 1: Pipeline Completo (Recomendado)

Ejecutar todo el proceso de una vez:

```bash
python run_pipeline.py
```

El script te pedirá confirmación antes de iniciar.

### Opción 2: Paso a Paso

Si prefieres ejecutar cada paso manualmente:

```bash
# Paso 1: Extracción de URLs (15-30 min)
python scripts/01_url_extractor.py

# Paso 2: Enriquecimiento con AI (20-40 min)
python scripts/02_ai_enricher.py

# Paso 3: Crear CSV de validación (1-2 min)
python scripts/03_create_validation_csv.py
```

## 📊 Ver Resultados

Una vez completado, los resultados estarán en:

```
output/
├── scraped_data/          # Datos extraídos de sitios web
├── enriched_data/         # Datos enriquecidos con AI
└── validation_queue/      # CSVs listos para validación
```

Abrir el archivo más reciente en `validation_queue/`:
- `validation_queue_YYYYMMDD_HHMMSS.csv` - CSV completo
- `priority_list_YYYYMMDD_HHMMSS.csv` - Solo productos que necesitan revisión

## ⚡ Ejecución Rápida de Prueba (3 productos)

Para probar el sistema con solo 3 productos:

1. Crear archivo `scripts/test_pipeline.py`:

```python
import pandas as pd
from pathlib import Path

# Leer CSV original
df = pd.read_csv('../input/financial_products_rows.csv')

# Tomar solo 3 productos
df_test = df.head(3)

# Guardar en archivo temporal
df_test.to_csv('../input/financial_products_rows_backup.csv', index=False)
df_test.to_csv('../input/financial_products_rows.csv', index=False)

print("CSV de prueba creado con 3 productos")
```

2. Ejecutar:
```bash
python scripts/test_pipeline.py
python run_pipeline.py
```

3. Restaurar CSV original cuando termines de probar:
```bash
cp input/financial_products_rows_backup.csv input/financial_products_rows.csv
```

## 🐛 Problemas Comunes

### Error: "ANTHROPIC_API_KEY not found"

**Solución:** Verificar que el archivo `.env` existe y tiene la API key correcta.

### Error: "ModuleNotFoundError"

**Solución:** Activar el entorno virtual y reinstalar:
```bash
venv\Scripts\activate
pip install -r requirements.txt
```

### El script se detiene o da timeout

**Solución:** Aumentar timeout en `.env`:
```env
REQUEST_TIMEOUT=60
RATE_LIMIT_DELAY=3
```

### Errores 429 (Rate Limit) de Claude

**Solución:** Reducir velocidad en `.env`:
```env
RATE_LIMIT_DELAY=5
```

## 💡 Tips

1. **Ejecutar de noche:** El proceso completo toma 30-60 minutos. Considera ejecutarlo cuando no necesites la computadora.

2. **Checkpoints automáticos:** Si el script se interrumpe, revisa las carpetas `output/` - hay checkpoints cada 5-10 productos.

3. **Monitorear progreso:** Los scripts muestran barras de progreso y logs en tiempo real.

4. **Logs detallados:** Revisa `logs/automation.log` para ver detalles de ejecución.

## 📞 Siguiente Paso

Una vez que tengas los CSVs de validación:

1. Abrir `validation_queue_YYYYMMDD_HHMMSS.csv`
2. Comenzar validación manual
3. Ver `README.md` para detalles de validación

---

**¿Listo?** Ejecuta:
```bash
python run_pipeline.py
```

¡Buena suerte! 🎉
