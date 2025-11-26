"""
Script de prueba para procesar una muestra pequeña de productos
Útil para testing antes de ejecutar el pipeline completo
"""
import sys
import pandas as pd
from pathlib import Path

def create_sample(num_products=5):
    """
    Crea un CSV de muestra con N productos

    Args:
        num_products: Número de productos a incluir en la muestra
    """
    input_csv = Path('input/financial_products_rows.csv')
    backup_csv = Path('input/financial_products_rows_FULL_BACKUP.csv')
    sample_csv = Path('input/financial_products_sample.csv')

    if not input_csv.exists():
        print(f" Error: No se encuentra {input_csv}")
        return

    # Hacer backup del CSV completo
    print(f" Creando backup del CSV completo...")
    df_full = pd.read_csv(input_csv)
    df_full.to_csv(backup_csv, index=False)
    print(f" Backup guardado: {backup_csv} ({len(df_full)} productos)")

    # Crear muestra
    print(f"\n Creando muestra de {num_products} productos...")

    # Seleccionar productos diversos
    # Intentar obtener variedad de categorías
    categories = df_full['category'].unique()
    products_per_category = max(1, num_products // len(categories))

    sample_dfs = []
    for category in categories:
        cat_products = df_full[df_full['category'] == category]
        sample = cat_products.head(products_per_category)
        sample_dfs.append(sample)

    df_sample = pd.concat(sample_dfs).head(num_products)

    # Guardar muestra
    df_sample.to_csv(sample_csv, index=False)
    print(f" Muestra guardada: {sample_csv}")

    # Reemplazar CSV original con la muestra
    df_sample.to_csv(input_csv, index=False)
    print(f" CSV de entrada reemplazado con muestra")

    # Mostrar resumen
    print("\n Resumen de la muestra:")
    print(f"Total de productos: {len(df_sample)}")
    print("\nPor categoría:")
    print(df_sample['category'].value_counts().to_string())
    print("\nPor institución:")
    print(df_sample['institution'].value_counts().to_string())

    print("\n Productos seleccionados:")
    for idx, row in df_sample.iterrows():
        print(f"  - {row['name']} ({row['institution']})")

    print("\n" + "="*80)
    print(" LISTO PARA EJECUTAR PIPELINE DE PRUEBA")
    print("="*80)
    print("\nAhora puedes ejecutar:")
    print("  python run_pipeline.py")
    print("\nPara restaurar el CSV completo después:")
    print("  python test_sample.py --restore")
    print("="*80)


def restore_full():
    """Restaura el CSV completo desde el backup"""
    input_csv = Path('input/financial_products_rows.csv')
    backup_csv = Path('input/financial_products_rows_FULL_BACKUP.csv')

    if not backup_csv.exists():
        print(" Error: No se encuentra el backup")
        return

    print(" Restaurando CSV completo desde backup...")
    df_backup = pd.read_csv(backup_csv)
    df_backup.to_csv(input_csv, index=False)

    print(f" CSV restaurado: {len(df_backup)} productos")
    print(f" Archivo: {input_csv}")


def main():
    """Función principal"""
    print("\n" + "="*80)
    print("  RAISKET - SCRIPT DE PRUEBA CON MUESTRA")
    print("="*80 + "\n")

    if len(sys.argv) > 1:
        if sys.argv[1] == '--restore':
            restore_full()
            return
        elif sys.argv[1] == '--help':
            print("Uso:")
            print("  python test_sample.py [NUM_PRODUCTOS]  - Crear muestra (default: 5)")
            print("  python test_sample.py --restore        - Restaurar CSV completo")
            print("  python test_sample.py --help           - Mostrar ayuda")
            return
        else:
            try:
                num_products = int(sys.argv[1])
                create_sample(num_products)
            except ValueError:
                print(" Error: El número de productos debe ser un número entero")
    else:
        # Default: 5 productos
        create_sample(5)


if __name__ == "__main__":
    main()
