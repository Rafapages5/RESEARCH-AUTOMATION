# 🚀 EMPIEZA AQUÍ - Raisket Research Automation

¡Bienvenido! Este es tu punto de partida para usar el sistema de enriquecimiento de productos financieros.

---

## 📍 ¿Dónde estás ahora?

✅ **El sistema está COMPLETO e instalado** en:
```
D:\Users\rafael.rivas\research-automation\
```

✅ **El CSV con 143 productos** está listo en:
```
input/financial_products_rows.csv
```

---

## 🎯 Próximos 3 Pasos (10 minutos)

### 1️⃣ Instalar Dependencias (3 minutos)

Abre una terminal en el directorio del proyecto y ejecuta:

```bash
# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt
```

### 2️⃣ Configurar API Key (2 minutos)

1. **Obtener API Key de Claude:**
   - Ve a https://console.anthropic.com/
   - Crea cuenta o inicia sesión
   - Ve a "API Keys" → "Create Key"
   - Copia tu key (empieza con `sk-ant-...`)

2. **Agregar al proyecto:**
   - Abre el archivo `.env` (ya está creado)
   - Busca la línea: `ANTHROPIC_API_KEY=your_claude_api_key_here`
   - Reemplaza con tu key real: `ANTHROPIC_API_KEY=sk-ant-tu-key-aqui`
   - Guarda el archivo

📖 **¿Necesitas ayuda?** Lee: [SETUP_API_KEY.md](SETUP_API_KEY.md)

### 3️⃣ Verificar Setup (2 minutos)

```bash
python verify_setup.py
```

Si todo está ✅, ¡estás listo!

---

## 🧪 Prueba Rápida (Recomendado - 10 minutos)

Antes de procesar los 143 productos, prueba con una muestra pequeña:

```bash
# 1. Crear muestra de 3 productos
python test_sample.py 3

# 2. Ejecutar pipeline con la muestra
python run_pipeline.py

# 3. Revisar resultados en output/

# 4. Si funciona, restaurar CSV completo
python test_sample.py --restore
```

---

## 🚀 Ejecución Completa (30-60 minutos)

Cuando estés listo para procesar todos los productos:

```bash
python run_pipeline.py
```

El script ejecutará automáticamente los 3 pasos:
1. **Extracción de URLs** (15-30 min)
2. **Enriquecimiento con AI** (20-40 min)
3. **Generación de CSVs** (1-2 min)

---

## 📊 Ver Resultados

Los resultados estarán en:

```
output/
├── scraped_data/              # Datos extraídos
├── enriched_data/             # Datos enriquecidos con AI
└── validation_queue/          # CSVs para validación
    ├── validation_queue_*.csv     ← ABRIR ESTE
    ├── validation_summary_*.txt
    └── priority_list_*.csv
```

**Abre el CSV de validación en Excel o Google Sheets para revisar.**

---

## 📚 Documentación Disponible

| Archivo | Propósito | Cuándo Leer |
|---------|-----------|-------------|
| **[START_HERE.md](START_HERE.md)** | Punto de inicio | 👈 Estás aquí |
| [QUICKSTART.md](QUICKSTART.md) | Guía rápida de 5 minutos | Antes de empezar |
| [SETUP_API_KEY.md](SETUP_API_KEY.md) | Configurar Claude API | Si tienes dudas con la API key |
| [README.md](README.md) | Documentación completa | Para entender todo el sistema |
| [CHECKLIST.md](CHECKLIST.md) | Lista de verificación | Durante la ejecución |
| [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) | Resumen técnico | Para referencia rápida |
| [GOOGLE_SHEETS_SETUP.md](GOOGLE_SHEETS_SETUP.md) | Integración con Sheets | Si quieres usar Google Sheets |

---

## 🆘 ¿Problemas?

### "Command not found: python"
**Solución:** Usa `python3` en lugar de `python`

### "ANTHROPIC_API_KEY not found"
**Solución:** Lee [SETUP_API_KEY.md](SETUP_API_KEY.md)

### "ModuleNotFoundError"
**Solución:** Activa el entorno virtual y reinstala:
```bash
venv\Scripts\activate
pip install -r requirements.txt
```

### Otros problemas
**Solución:**
1. Ejecuta `python verify_setup.py` para diagnóstico
2. Lee la sección "Troubleshooting" en [README.md](README.md)
3. Revisa los logs en `logs/automation.log`

---

## 💡 Tips Importantes

1. **Ejecuta primero la prueba** con 3 productos antes del pipeline completo
2. **No interrumpas** el proceso (usa Ctrl+C solo si es necesario)
3. **Revisa los logs** en `logs/automation.log` si algo falla
4. **Guarda checkpoints** - el sistema guarda progreso automáticamente
5. **Valida manualmente** - la AI no es 100% precisa

---

## 💰 Costos

- **Para 143 productos:** ~$1.50 - $4.50 USD
- **Para 3 productos (prueba):** ~$0.10 USD
- Asegúrate de tener créditos en tu cuenta de Anthropic

---

## ⏱️ Tiempo Estimado

### Setup + Prueba (Primera vez)
- ⏱️ **15-20 minutos total**
  - Setup: 5-10 min
  - Prueba con 3 productos: 5-10 min

### Ejecución Completa
- ⏱️ **30-60 minutos**
  - Extracción: 15-30 min
  - Enriquecimiento: 20-40 min
  - Validación CSV: 1-2 min

### Validación Manual
- ⏱️ **Variable** (depende de cuántos productos necesiten revisión)
  - ~2-3 minutos por producto
  - Productos prioritarios: ~30-50

---

## ✅ Checklist de Inicio Rápido

- [ ] Terminal abierta en el directorio del proyecto
- [ ] Entorno virtual creado y activado
- [ ] Dependencias instaladas (`pip install -r requirements.txt`)
- [ ] API Key de Claude obtenida
- [ ] API Key agregada al archivo `.env`
- [ ] `python verify_setup.py` ejecutado exitosamente ✅
- [ ] Prueba con 3 productos completada (opcional pero recomendado)
- [ ] Listo para ejecutar `python run_pipeline.py`

---

## 🎯 Tu Siguiente Paso

**Si aún NO has hecho el setup:**
```bash
# 1. Activar entorno virtual
venv\Scripts\activate

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Configurar .env con tu API key
# (editar manualmente el archivo)

# 4. Verificar
python verify_setup.py
```

**Si YA completaste el setup:**
```bash
# Opción 1: Prueba rápida primero (recomendado)
python test_sample.py 3
python run_pipeline.py

# Opción 2: Ir directo al pipeline completo
python run_pipeline.py
```

---

## 🎉 ¡Listo para Empezar!

Una vez que `python verify_setup.py` muestre **"SISTEMA LISTO PARA USAR"**, ejecuta:

```bash
python run_pipeline.py
```

**¡Buena suerte! 🚀**

---

**Creado por:** Claude Code
**Para:** Raisket - NerdWallet de México
**Fecha:** 2025-11-26
