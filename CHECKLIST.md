# ✅ Checklist - Raisket Product Enrichment

## 🎯 Setup Inicial

### Instalación
- [ ] Python 3.9+ instalado
- [ ] Repositorio clonado/descargado
- [ ] Entorno virtual creado (`python -m venv venv`)
- [ ] Entorno virtual activado (`venv\Scripts\activate`)
- [ ] Dependencias instaladas (`pip install -r requirements.txt`)

### Configuración
- [ ] Cuenta de Anthropic creada
- [ ] API Key de Claude obtenida
- [ ] Archivo `.env` creado (copiar de `.env.example`)
- [ ] API Key agregada a `.env`
- [ ] CSV de entrada copiado a `input/financial_products_rows.csv`

### Verificación
- [ ] Ejecutar `python scripts/config.py` sin errores
- [ ] Verificar que todas las carpetas existen

---

## 🧪 Prueba con Muestra (Recomendado)

Antes de procesar todos los productos, prueba con una muestra pequeña:

- [ ] Ejecutar `python test_sample.py 3` (3 productos de prueba)
- [ ] Ejecutar `python run_pipeline.py` con la muestra
- [ ] Verificar outputs en `output/`
- [ ] Revisar logs en `logs/automation.log`
- [ ] Si todo funciona, restaurar: `python test_sample.py --restore`

---

## 🚀 Ejecución Completa

### Antes de Ejecutar
- [ ] Conexión a internet estable
- [ ] Suficiente espacio en disco (~500 MB)
- [ ] Tiempo disponible (30-60 minutos)
- [ ] API Key de Claude válida
- [ ] Backup del CSV original creado

### Ejecución
- [ ] Ejecutar `python run_pipeline.py`
- [ ] Confirmar ejecución cuando se solicite
- [ ] Monitorear progreso (barras de progreso + logs)
- [ ] No interrumpir (Ctrl+C) salvo emergencia

### Paso 1: URL Extraction
- [ ] Script completado sin errores críticos
- [ ] Archivo `scraped_data_YYYYMMDD_HHMMSS.json` creado
- [ ] Archivo `extraction_summary_YYYYMMDD_HHMMSS.csv` creado
- [ ] Revisar `failed_urls_YYYYMMDD_HHMMSS.txt` (si existe)

### Paso 2: AI Enrichment
- [ ] Script completado sin errores críticos
- [ ] Archivo `enriched_products_YYYYMMDD_HHMMSS.json` creado
- [ ] Archivo `enriched_products_YYYYMMDD_HHMMSS.csv` creado
- [ ] Revisar contador de productos enriquecidos

### Paso 3: Validation CSV
- [ ] Archivo `validation_queue_YYYYMMDD_HHMMSS.csv` creado
- [ ] Archivo `validation_summary_YYYYMMDD_HHMMSS.txt` creado
- [ ] Archivo `priority_list_YYYYMMDD_HHMMSS.csv` creado

---

## 📊 Validación Manual

### Preparación
- [ ] Abrir `validation_queue_YYYYMMDD_HHMMSS.csv` en Excel/Sheets
- [ ] Leer `validation_summary_YYYYMMDD_HHMMSS.txt` para contexto
- [ ] Revisar `priority_list_YYYYMMDD_HHMMSS.csv` para prioridades

### Proceso de Validación

Para cada producto en `priority_list`:

- [ ] Abrir URL del producto (`info_url`)
- [ ] Verificar datos enriquecidos:
  - [ ] `annual_fee` - Anualidad correcta
  - [ ] `interest_rate` - Tasa de interés precisa
  - [ ] `min_income` - Ingreso mínimo requerido
  - [ ] `max_credit_limit` - Límite de crédito
  - [ ] `cashback_percentage` - Cashback correcto
  - [ ] `rewards_program` - Programa de recompensas
  - [ ] `key_benefits` - Beneficios principales
  - [ ] `eligibility_requirements` - Requisitos correctos
  - [ ] `application_process` - Proceso de aplicación
  - [ ] `approval_time` - Tiempo de aprobación
  - [ ] `hidden_fees` - Comisiones ocultas
  - [ ] `promotions` - Promociones actuales

- [ ] Corregir información incorrecta
- [ ] Agregar notas en `validation_notes`
- [ ] Marcar `validated = TRUE`

### Categorías de Productos

**Tarjetas de Crédito:**
- [ ] Validadas
- [ ] Revisadas por segundo validador

**Préstamos Personales:**
- [ ] Validados
- [ ] Revisados por segundo validador

**Inversiones:**
- [ ] Validadas
- [ ] Revisadas por segundo validador

### Control de Calidad
- [ ] Al menos 80% de productos validados
- [ ] Productos con `completeness_score < 50%` revisados
- [ ] Campos críticos completos para productos destacados
- [ ] Doble validación en productos `is_featured = TRUE`

---

## 📤 Entrega de Resultados

### Archivos Finales
- [ ] CSV validado guardado
- [ ] Backup del CSV validado creado
- [ ] Resumen de cambios documentado
- [ ] Productos pendientes identificados

### Documentación
- [ ] Notas de validación completadas
- [ ] Problemas encontrados documentados
- [ ] Sugerencias de mejora registradas

---

## 🔄 Post-Procesamiento

### Carga a Base de Datos
- [ ] CSV validado revisado
- [ ] Script de importación preparado
- [ ] Base de datos respaldada
- [ ] Importación de prueba ejecutada
- [ ] Importación completa ejecutada
- [ ] Verificación post-importación

### Verificación Final
- [ ] Productos en base de datos = productos en CSV
- [ ] Spot-check de 10 productos aleatorios
- [ ] URLs funcionando correctamente
- [ ] Imágenes cargadas (si aplica)

---

## 📈 Métricas de Éxito

### Objetivos
- [ ] Al menos 90% de productos extraídos exitosamente
- [ ] Al menos 85% de productos enriquecidos con AI
- [ ] Al menos 80% de productos validados manualmente
- [ ] Completeness score promedio > 70%

### Calidad
- [ ] 0 errores críticos en validación
- [ ] < 5% de productos con datos incorrectos
- [ ] Todos los productos destacados 100% completos

---

## 🧹 Limpieza (Opcional)

### Archivos Temporales
- [ ] Checkpoints antiguos eliminados
- [ ] Logs antiguos archivados
- [ ] Backups consolidados

### Optimización
- [ ] Código optimizado (si se encontraron mejoras)
- [ ] Documentación actualizada
- [ ] `.gitignore` actualizado

---

## 📝 Notas

### Problemas Encontrados
```
[Listar problemas encontrados durante la ejecución]
```

### Mejoras Sugeridas
```
[Listar ideas para mejorar el proceso]
```

### Tiempo Total
- Setup: _____ minutos
- Ejecución: _____ minutos
- Validación: _____ minutos
- **Total: _____ minutos**

### Costo
- API Calls: _____
- Costo estimado: $_____ USD

---

**Fecha de ejecución:** __________
**Ejecutado por:** __________
**Validado por:** __________
**Aprobado por:** __________
