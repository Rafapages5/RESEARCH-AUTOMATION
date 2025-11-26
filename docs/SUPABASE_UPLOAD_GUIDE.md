# Guía de Subida a Supabase sin Duplicados

Esta guía te explica cómo validar y subir tus datos enriquecidos a Supabase sin duplicar información.

## 📋 Requisitos Previos

### 1. Instalar la dependencia de Supabase

```bash
pip install supabase
```

O reinstalar todas las dependencias:

```bash
pip install -r requirements.txt
```

### 2. Obtener las credenciales de Supabase

1. Ve a tu proyecto en [Supabase Dashboard](https://supabase.com/dashboard)
2. En el menú lateral, ve a **Settings** → **API**
3. Copia los siguientes valores:
   - **Project URL** (ejemplo: `https://xyzcompany.supabase.co`)
   - **anon/public key** (la llave pública que empieza con `eyJ...`)

### 3. Configurar las variables de entorno

Edita el archivo [.env](../.env) y actualiza estas líneas:

```env
# Supabase Configuration
SUPABASE_URL=https://tu-proyecto.supabase.co
SUPABASE_KEY=tu_clave_anonima_aqui
SUPABASE_TABLE=financial_products
```

**Importante:**
- Reemplaza `https://tu-proyecto.supabase.co` con tu Project URL real
- Reemplaza `tu_clave_anonima_aqui` con tu anon/public key
- El nombre de la tabla debe coincidir con el que creaste en Supabase

## 🗄️ Estructura de la Tabla en Supabase

Asegúrate de que tu tabla `financial_products` tenga las siguientes columnas:

```sql
-- Campos principales
id UUID PRIMARY KEY
name TEXT NOT NULL
slug TEXT
institution TEXT NOT NULL
institution_logo TEXT
category TEXT NOT NULL

-- Campos de tasa/rate
main_rate_label TEXT
main_rate_value TEXT
main_rate_numeric NUMERIC

-- Descripción y contenido
description TEXT
benefits JSONB  -- Array de beneficios
badges JSONB    -- Array de badges

-- URLs
apply_url TEXT
info_url TEXT

-- Metadata
meta_data JSONB  -- Objeto JSON con datos adicionales

-- Flags
is_featured BOOLEAN DEFAULT false
is_promoted BOOLEAN DEFAULT false
is_active BOOLEAN DEFAULT true

-- Ratings
rating NUMERIC DEFAULT 0
review_count INTEGER DEFAULT 0

-- Organización
sort_order INTEGER DEFAULT 0
target_audience TEXT

-- Timestamps
created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
```

### Crear la tabla (SQL)

Si aún no has creado la tabla, ejecuta este SQL en el Editor SQL de Supabase:

```sql
CREATE TABLE financial_products (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name TEXT NOT NULL,
  slug TEXT,
  institution TEXT NOT NULL,
  institution_logo TEXT,
  category TEXT NOT NULL,
  main_rate_label TEXT,
  main_rate_value TEXT,
  main_rate_numeric NUMERIC,
  description TEXT,
  benefits JSONB DEFAULT '[]'::jsonb,
  badges JSONB DEFAULT '[]'::jsonb,
  apply_url TEXT,
  info_url TEXT,
  meta_data JSONB DEFAULT '{}'::jsonb,
  is_featured BOOLEAN DEFAULT false,
  is_promoted BOOLEAN DEFAULT false,
  is_active BOOLEAN DEFAULT true,
  rating NUMERIC DEFAULT 0,
  review_count INTEGER DEFAULT 0,
  sort_order INTEGER DEFAULT 0,
  target_audience TEXT,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Índices para mejorar el rendimiento
CREATE INDEX idx_products_category ON financial_products(category);
CREATE INDEX idx_products_institution ON financial_products(institution);
CREATE INDEX idx_products_active ON financial_products(is_active);
CREATE INDEX idx_products_featured ON financial_products(is_featured);
```

## 🚀 Uso del Script de Subida

### Comando básico

```bash
python scripts/03_upload_to_supabase.py
```

### ¿Qué hace el script?

1. **Carga automática:** Busca el archivo enriquecido más reciente en `output/enriched_data/`
2. **Validación:** Verifica que todos los productos tengan los campos requeridos (id, name, institution, category)
3. **Comparación inteligente:**
   - Descarga todos los productos existentes en Supabase
   - Compara cada producto nuevo con el existente
   - Detecta qué campos han cambiado
4. **Subida sin duplicados:**
   - **INSERT:** Si el producto no existe (basado en el `id`)
   - **UPDATE:** Si el producto existe pero hay cambios en los datos
   - **SKIP:** Si el producto existe y no hay cambios
5. **Reporte detallado:** Genera un reporte con estadísticas completas

## 📊 Entendiendo el Reporte

Después de ejecutar el script, verás un reporte como este:

```
================================================================================
SUPABASE UPLOAD REPORT
================================================================================
Table: financial_products
Time: 2025-11-26 17:30:45
Duration: 23.45 seconds

STATISTICS:
  Total products processed: 50
  ✓ Inserted (new):         15
  ✓ Updated (changed):      12
  - Skipped (no changes):   20
  ✗ Failed (errors):        3

VALIDATION ERRORS:
  - Product #5 (Tarjeta X): Missing required field: institution
  - Product #12 (Préstamo Y): Invalid ID format: abc123

Success Rate: 54.0%
================================================================================
```

### Interpretación:

- **Inserted:** Productos nuevos que no existían en la base de datos
- **Updated:** Productos que ya existían pero tenían cambios en sus datos
- **Skipped:** Productos que ya existían y no tenían cambios (evita escrituras innecesarias)
- **Failed:** Productos que tuvieron errores al subir (revisa los logs)

## 🔍 Validaciones que Realiza

El script valida automáticamente:

1. **Campos requeridos:** id, name, institution, category
2. **Formato de ID:** Debe ser un UUID válido (36 caracteres)
3. **Campos JSON:** Convierte automáticamente arrays y objetos a formato JSON
4. **Timestamps:** Establece `created_at` y `updated_at` correctamente
5. **Valores por defecto:** Asigna valores predeterminados a campos booleanos y numéricos

## 🔄 Cómo Funciona la Detección de Duplicados

El script usa una estrategia de **UPSERT basado en ID**:

1. **Clave única:** El campo `id` (UUID) es la clave primaria
2. **Comparación por campos:** Compara estos campos para detectar cambios:
   - name, institution, category, description
   - main_rate_label, main_rate_value, main_rate_numeric
   - benefits, badges, meta_data
   - apply_url, info_url
   - is_featured, is_promoted, rating, is_active

3. **Detección de cambios:**
   ```python
   # Ejemplo: Si el producto existe
   existing_product = {
       "id": "abc-123",
       "name": "Tarjeta X",
       "main_rate_value": "23.5%"
   }

   new_product = {
       "id": "abc-123",
       "name": "Tarjeta X",
       "main_rate_value": "24.0%"  # ← CAMBIÓ
   }

   # Resultado: UPDATE (se actualiza solo main_rate_value y updated_at)
   ```

## ⚠️ Casos Especiales

### Productos con el mismo nombre pero diferentes IDs

Si tienes dos productos con el mismo nombre pero IDs diferentes, ambos se insertarán porque son considerados productos distintos:

```python
Producto A: id="abc-123", name="Tarjeta Gold"
Producto B: id="xyz-789", name="Tarjeta Gold"
# Resultado: Ambos se insertan (son productos diferentes)
```

### Productos con datos enriquecidos vs datos básicos

Si primero subiste un producto con datos básicos y luego lo enriqueciste:

```python
# Primera vez (datos básicos)
{
  "id": "abc-123",
  "name": "Tarjeta X",
  "benefits": "[]"
}

# Segunda vez (datos enriquecidos)
{
  "id": "abc-123",
  "name": "Tarjeta X",
  "benefits": "[\"Cashback 5%\", \"Sin anualidad\"]"
}

# Resultado: UPDATE (se actualizan los benefits)
```

## 🛠️ Troubleshooting

### Error: "SUPABASE_URL and SUPABASE_KEY must be set"

**Solución:** Verifica que hayas configurado correctamente el archivo `.env` con tus credenciales de Supabase.

### Error: "No enriched data files found"

**Solución:** Primero ejecuta el script de enriquecimiento:
```bash
python scripts/02_ai_enricher_supabase.py
```

### Error: "relation 'financial_products' does not exist"

**Solución:** Crea la tabla en Supabase usando el SQL proporcionado en la sección "Estructura de la Tabla".

### Advertencia: "Found X validation errors"

**Solución:** Revisa el reporte para ver qué productos tienen errores. Generalmente son:
- Productos sin ID
- Productos sin campos requeridos
- IDs con formato inválido

### Algunos productos se marcaron como "Failed"

**Solución:** Revisa el archivo de logs en `logs/automation.log` para ver los errores específicos. Puede ser:
- Problemas de permisos en Supabase
- Datos que exceden límites de columna
- Violaciones de constraints

## 📝 Logs y Reportes

El script genera dos tipos de salida:

1. **Log detallado:** `logs/automation.log`
   - Cada operación individual
   - Campos que cambiaron en cada update
   - Errores específicos

2. **Reporte de resumen:** `output/enriched_data/upload_report_YYYYMMDD_HHMMSS.txt`
   - Estadísticas generales
   - Errores de validación
   - Tasa de éxito

## 🔄 Flujo Completo Recomendado

```bash
# 1. Ejecutar el scraper (opcional, si tienes nuevos productos)
python scripts/01_url_extractor.py

# 2. Enriquecer los datos con IA
python scripts/02_ai_enricher_supabase.py

# 3. Validar y subir a Supabase (sin duplicados)
python scripts/03_upload_to_supabase.py
```

## 🎯 Mejores Prácticas

1. **Ejecuta primero en un proyecto de prueba:** Crea un proyecto de Supabase de prueba para validar antes de subir a producción

2. **Revisa el reporte antes de producción:** El script te muestra exactamente qué se va a insertar/actualizar

3. **Mantén backups:** Antes de ejecutar actualizaciones masivas, exporta tu tabla desde Supabase

4. **Usa el mismo archivo CSV:** El campo `id` debe ser consistente entre ejecuciones para que la detección de duplicados funcione

5. **Monitorea los logs:** Si hay muchos "Failed", investiga antes de continuar

## 💡 Tips Adicionales

- **Rate limiting:** El script tiene un delay de 0.1 segundos entre productos para evitar sobrecargar Supabase
- **Campos JSON:** Los campos `benefits`, `badges` y `meta_data` se convierten automáticamente a formato JSON
- **Timestamps:** `created_at` solo se establece en productos nuevos; `updated_at` siempre se actualiza
- **Valores NULL:** Los valores vacíos se convierten en NULL o en valores por defecto según el campo

## 🤝 Soporte

Si tienes problemas:

1. Revisa los logs en `logs/automation.log`
2. Verifica que tus credenciales de Supabase sean correctas
3. Confirma que la tabla existe y tiene la estructura correcta
4. Revisa que el archivo enriquecido tenga datos válidos

---

**¿Listo para subir tus datos?** 🚀

```bash
python scripts/03_upload_to_supabase.py
```
