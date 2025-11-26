# Migración a Estructura Supabase

## 📋 Resumen de Cambios

Se ha reestructurado completamente el pipeline de enriquecimiento para alinearse con la estructura exacta de la base de datos Supabase.

## ✅ Archivos Modificados

### 1. **Nuevo Script Principal**
- ✅ `scripts/02_ai_enricher_supabase.py` (NUEVO)
  - Reemplaza al script anterior `02_ai_enricher.py`
  - Mapea datos correctamente a la estructura de Supabase
  - Incluye modo de prueba con datos mock (API comentada)

### 2. **Funciones de Utilidad Agregadas**
- ✅ `scripts/utils.py` (MODIFICADO)
  - `generate_badges()` - Genera badges automáticos basados en características del producto
  - `build_meta_data_json()` - Construye el objeto JSON meta_data
  - `extract_numeric_value()` - Mejorado para extraer valores numéricos de texto

### 3. **Configuración Actualizada**
- ✅ `scripts/config.py` (MODIFICADO)
  - Agregados `SUPABASE_ENRICHMENT_FIELDS` con todos los campos de Supabase
  - Mantiene `ENRICHMENT_FIELDS` legacy por compatibilidad

### 4. **Pipeline Actualizado**
- ✅ `run_pipeline.py` (MODIFICADO)
  - Ahora usa `02_ai_enricher_supabase.py` en lugar del script antiguo

### 5. **Script de Prueba**
- ✅ `test_enricher_structure.py` (NUEVO)
  - Verifica la estructura sin llamar a la API
  - Prueba el mapeo de datos
  - Valida columnas requeridas

## 🗂️ Mapeo de Campos

### Campos que se LLENARÁN automáticamente:

| Columna Supabase | Origen | Tipo | Ejemplo |
|------------------|--------|------|---------|
| `main_rate_label` | Claude API | String | "CAT Promedio", "GAT Real" |
| `main_rate_value` | Claude API | String | "25.5% sin IVA" |
| `main_rate_numeric` | Claude API | Float | 25.5 |
| `benefits` | Claude API | JSON Array | ["Sin anualidad", "Cashback 3%"] |
| `badges` | Auto-generado | JSON Array | ["Sin Anualidad", "Cashback Alto"] |
| `meta_data` | Consolidado | JSON Object | Ver estructura abajo |

### Estructura de `meta_data`:

```json
{
  "gat_real": "11.25%",
  "gat_nominal": "11.50%",
  "min_amount": "$100 MXN",
  "min_income": "$15,000 MXN",
  "credit_limit_max": "$100,000 MXN",
  "annual_fee": "$0 primer año",
  "interest_rate": "25.5% sin IVA",
  "cashback_percentage": "Hasta 3%",
  "rewards_program": "Programa de puntos",
  "eligibility_requirements": ["Mayor de 18 años"],
  "application_process": "Solicitud en línea",
  "approval_time": "24-48 horas",
  "hidden_fees": ["Comisión por retiro: $50"],
  "promotions": "3 meses sin intereses",
  "terms_url": "https://..."
}
```

### Badges Auto-generados:

Los badges se generan automáticamente basándose en:
- **"Sin Anualidad"** - Si annual_fee es $0 o gratis
- **"Cashback Alto"** - Si cashback >= 3%
- **"Con Cashback"** - Si tiene cashback
- **"Aprobación Rápida"** - Si approval_time es inmediato o en minutos
- **"Programa de Recompensas"** - Si tiene rewards_program
- **"Promoción Especial"** - Si tiene promociones activas
- **"Alto Rendimiento"** - Si GAT Real >= 10% (inversiones)
- **"Respaldo Gubernamental"** - Si es respaldado por el gobierno

## 🚀 Cómo Usar

### 1. Prueba sin API (Recomendado primero)

```bash
python test_enricher_structure.py
```

Este script:
- ✅ Lee el CSV original
- ✅ Genera datos mock de prueba
- ✅ Prueba todas las funciones de mapeo
- ✅ Verifica que todas las columnas existan
- ✅ NO consume créditos de API

### 2. Ejecutar con una muestra pequeña

```bash
# Crear muestra de 3 productos
python test_sample.py 3

# Ejecutar pipeline (con mock, sin API)
python run_pipeline.py
```

### 3. Activar la API de Claude

Cuando estés listo para usar la API real:

1. Abre `scripts/02_ai_enricher_supabase.py`
2. Busca la sección con comentario `# TODO: Call Claude API here`
3. Descomenta el bloque de código de la API:

```python
# Descomentar estas líneas:
message = self.client.messages.create(
    model=CLAUDE_MODEL,
    max_tokens=CLAUDE_MAX_TOKENS,
    temperature=CLAUDE_TEMPERATURE,
    messages=[
        {"role": "user", "content": prompt}
    ]
)
response_text = message.content[0].text.strip()

# Comentar o eliminar esta línea:
# response_text = self._generate_mock_response(product)
```

4. Ejecutar el pipeline completo:

```bash
python run_pipeline.py
```

## 📊 Output Generado

El script genera archivos en formato Supabase-ready:

### `output/enriched_data/enriched_supabase_YYYYMMDD_HHMMSS.csv`
- CSV listo para importar directamente a Supabase
- Todas las columnas en el orden correcto
- Formato UTF-8 con BOM para Excel

### `output/enriched_data/enriched_supabase_YYYYMMDD_HHMMSS.json`
- Versión JSON de los datos enriquecidos
- Útil para debugging y análisis

## ⚠️ Importante

### Antes de Ejecutar con la API:
1. ✅ Ejecuta `test_enricher_structure.py` para verificar la estructura
2. ✅ Prueba con una muestra pequeña (3-5 productos)
3. ✅ Revisa los resultados del mock
4. ✅ Solo entonces activa la API real

### Estimación de Costos:
- Modelo: Claude Haiku 4.5
- Costo por producto: ~$0.005-0.01 USD
- Para 142 productos: ~$0.70-1.40 USD (muy económico)

## 📝 Próximos Pasos

1. **Probar estructura** (hecho ✅)
   ```bash
   python test_enricher_structure.py
   ```

2. **Probar con muestra**
   ```bash
   python test_sample.py 3
   python run_pipeline.py
   ```

3. **Revisar resultados del mock**
   - Verificar que el mapeo sea correcto
   - Validar badges y meta_data

4. **Activar API de Claude**
   - Descomentar código de API
   - Ejecutar pipeline completo

5. **Importar a Supabase**
   - Usar el CSV generado
   - Importar directamente a tu tabla

## 🔧 Troubleshooting

### Error: "No module named 'anthropic'"
```bash
pip install anthropic
```

### Error: Columnas faltantes en el CSV
El script automáticamente crea todas las columnas requeridas. Si faltan, verifica que uses el script nuevo (`02_ai_enricher_supabase.py`).

### Badges vacíos
Los badges se generan automáticamente basados en las características del producto. Si están vacíos, verifica que los datos enriquecidos contengan información sobre annual_fee, cashback, etc.

### meta_data vacío
El meta_data se construye solo con los campos que tienen datos. Si está vacío, significa que Claude no extrajo información financiera.

## 📚 Referencias

- Estructura de Supabase: `input/financial_products_rows.csv`
- Script principal: `scripts/02_ai_enricher_supabase.py`
- Utilidades: `scripts/utils.py`
- Test: `test_enricher_structure.py`

---

**Versión:** 2.0
**Fecha:** 2025-11-26
**Estado:** ✅ Listo para pruebas con mock
