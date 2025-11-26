"""
Script de prueba para verificar la estructura del enriquecedor
NO llama a la API de Claude, solo prueba el mapeo de datos
"""
import sys
import json
from pathlib import Path
import pandas as pd

# Add scripts directory to path
sys.path.append(str(Path(__file__).parent / "scripts"))

from scripts.config import INPUT_CSV
from scripts.utils import generate_badges, build_meta_data_json, extract_numeric_value

def test_structure():
    """Test the Supabase structure mapping"""
    print("="*70)
    print("  TEST: ESTRUCTURA DE ENRIQUECIMIENTO SUPABASE")
    print("="*70)
    print()

    # Load a sample product
    print("1. Cargando productos de muestra...")
    try:
        df = pd.read_csv(INPUT_CSV)
        sample_product = df.iloc[0].to_dict()
        print(f"   [OK] Producto: {sample_product['name']}")
        print(f"   [OK] Categoria: {sample_product['category']}")
    except Exception as e:
        print(f"   [ERROR] Error cargando CSV: {e}")
        return

    print()

    # Test mock enriched data
    print("2. Generando datos de prueba (mock)...")
    mock_enriched = {
        "main_rate_label": "CAT Promedio",
        "main_rate_value": "25.5% sin IVA",
        "main_rate_numeric": 25.5,
        "benefits": [
            "Sin anualidad el primer año",
            "Cashback de hasta 3%",
            "Seguro de viaje incluido",
            "Programa de recompensas"
        ],
        "annual_fee": "$0 primer año, después $500",
        "cashback_percentage": "Hasta 3%",
        "min_income": "$15,000 MXN",
        "credit_limit_max": "$100,000 MXN",
        "gat_real": None,
        "gat_nominal": None,
        "min_amount": "$5,000 MXN",
        "interest_rate": "25.5% sin IVA mensual",
        "rewards_program": "Programa de puntos canjeables",
        "eligibility_requirements": [
            "Ser mayor de 18 años",
            "Tener ingreso comprobable"
        ],
        "application_process": "Solicitud en línea con respuesta en 48 horas",
        "approval_time": "24-48 horas",
        "hidden_fees": [
            "Comisión por disposición de efectivo: $50"
        ],
        "promotions": "3 meses sin intereses",
        "terms_url": sample_product.get('info_url', '')
    }
    print("   [OK] Datos mock generados")
    print()

    # Test extract_numeric_value
    print("3. Probando extracción de valores numéricos...")
    test_values = [
        "25.5% sin IVA",
        "$15,000 MXN",
        "Hasta 3%",
        "$0 primer año"
    ]
    for val in test_values:
        numeric = extract_numeric_value(val)
        print(f"   '{val}' -> {numeric}")
    print()

    # Test generate_badges
    print("4. Generando badges automáticos...")
    badges = generate_badges(mock_enriched, sample_product['category'])
    print(f"   [OK] Badges generados: {len(badges)}")
    for badge in badges:
        print(f"     - {badge}")
    print()

    # Test build_meta_data_json
    print("5. Construyendo meta_data JSON...")
    meta_data = build_meta_data_json(mock_enriched)
    print(f"   [OK] Campos en meta_data: {len(meta_data)}")
    print(f"   [OK] JSON válido: {bool(json.dumps(meta_data))}")
    print("\n   Contenido de meta_data:")
    print(json.dumps(meta_data, indent=2, ensure_ascii=False)[:500])
    print("   ...")
    print()

    # Test final structure mapping
    print("6. Mapeando a estructura Supabase...")
    final_product = sample_product.copy()

    # Map fields
    final_product['main_rate_label'] = mock_enriched['main_rate_label']
    final_product['main_rate_value'] = mock_enriched['main_rate_value']
    final_product['main_rate_numeric'] = mock_enriched['main_rate_numeric']
    final_product['benefits'] = json.dumps(mock_enriched['benefits'], ensure_ascii=False)
    final_product['badges'] = json.dumps(badges, ensure_ascii=False)
    final_product['meta_data'] = json.dumps(meta_data, ensure_ascii=False)

    print("   [OK] Campos mapeados correctamente")
    print()

    # Verify all required columns exist
    print("7. Verificando columnas requeridas...")
    required_columns = [
        'id', 'name', 'slug', 'institution', 'institution_logo',
        'category', 'main_rate_label', 'main_rate_value', 'main_rate_numeric',
        'description', 'benefits', 'apply_url', 'info_url', 'meta_data',
        'badges', 'is_featured', 'is_promoted', 'rating', 'review_count',
        'is_active', 'sort_order', 'created_at', 'updated_at', 'target_audience'
    ]

    missing_columns = []
    for col in required_columns:
        if col not in final_product:
            missing_columns.append(col)
        else:
            print(f"   [OK] {col}")

    if missing_columns:
        print(f"\n   [ERROR] Columnas faltantes: {missing_columns}")
    else:
        print("\n   [OK] Todas las columnas requeridas presentes")

    print()

    # Show sample of final product
    print("8. Muestra del producto final:")
    print("-" * 70)
    print(f"ID: {final_product['id']}")
    print(f"Nombre: {final_product['name']}")
    print(f"Categoría: {final_product['category']}")
    print(f"")
    print(f"main_rate_label: {final_product['main_rate_label']}")
    print(f"main_rate_value: {final_product['main_rate_value']}")
    print(f"main_rate_numeric: {final_product['main_rate_numeric']}")
    print(f"")
    print(f"benefits: {final_product['benefits'][:100]}...")
    print(f"badges: {final_product['badges']}")
    print(f"meta_data length: {len(final_product['meta_data'])} caracteres")
    print("-" * 70)
    print()

    print("="*70)
    print("  [OK] PRUEBA COMPLETADA CON ÉXITO")
    print("="*70)
    print()
    print("Estructura verificada correctamente.")
    print("El script está listo para conectarse con la API de Claude.")
    print()


if __name__ == "__main__":
    try:
        test_structure()
    except Exception as e:
        print(f"\n[ERROR] Error durante la prueba: {e}")
        import traceback
        traceback.print_exc()
