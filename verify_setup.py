"""
Script de verificación del sistema
Verifica que todo está configurado correctamente antes de ejecutar el pipeline
"""
import sys
import os
from pathlib import Path

def print_status(check_name, passed, message=""):
    """Print check status with color"""
    status = "[SYMBOL]" if passed else "[SYMBOL]"
    print(f"{status} {check_name}")
    if message:
        print(f"   {message}")


def verify_python_version():
    """Verify Python version"""
    version = sys.version_info
    required = (3, 9)
    passed = version >= required

    msg = f"Python {version.major}.{version.minor}.{version.micro}"
    if not passed:
        msg += f" (Requiere 3.9+)"

    print_status("Python 3.9+", passed, msg)
    return passed


def verify_dependencies():
    """Verify required packages are installed"""
    required_packages = [
        'pandas', 'requests', 'bs4', 'anthropic',
        'dotenv', 'tqdm', 'colorlog'
    ]

    all_installed = True
    missing = []

    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            all_installed = False
            missing.append(package)

    msg = "Todas instaladas"
    if not all_installed:
        msg = f"Faltantes: {', '.join(missing)}"

    print_status("Dependencias", all_installed, msg)
    return all_installed


def verify_directory_structure():
    """Verify project directory structure"""
    required_dirs = [
        'input',
        'output',
        'output/scraped_data',
        'output/enriched_data',
        'output/validation_queue',
        'logs',
        'scripts'
    ]

    all_exist = True
    for dir_path in required_dirs:
        path = Path(dir_path)
        if not path.exists():
            all_exist = False
            print(f"   [ICON]️  Falta: {dir_path}")

    print_status("Estructura de directorios", all_exist)
    return all_exist


def verify_input_csv():
    """Verify input CSV exists"""
    csv_path = Path('input/financial_products_rows.csv')
    exists = csv_path.exists()

    msg = str(csv_path)
    if exists:
        # Count rows
        try:
            import pandas as pd
            df = pd.read_csv(csv_path)
            msg += f" ({len(df)} productos)"
        except:
            pass

    print_status("CSV de entrada", exists, msg)
    return exists


def verify_env_file():
    """Verify .env file exists"""
    env_path = Path('.env')
    exists = env_path.exists()

    msg = str(env_path)
    if not exists:
        msg += " (Copiar de .env.example)"

    print_status("Archivo .env", exists, msg)
    return exists


def verify_api_key():
    """Verify API key is configured"""
    from dotenv import load_dotenv
    load_dotenv(override=True)

    api_key = os.getenv('ANTHROPIC_API_KEY')
    configured = bool(api_key and api_key != 'your_claude_api_key_here')

    msg = "Configurada"
    if not configured:
        msg = "No configurada - editar .env"
    elif api_key:
        msg = f"{api_key[:20]}..."

    print_status("API Key de Claude", configured, msg)
    return configured


def verify_scripts():
    """Verify all required scripts exist"""
    required_scripts = [
        'scripts/config.py',
        'scripts/utils.py',
        'scripts/01_url_extractor.py',
        'scripts/02_ai_enricher_supabase.py',  # Actualizado a versión Supabase
        'scripts/03_create_validation_csv.py'
    ]

    all_exist = True
    for script in required_scripts:
        if not Path(script).exists():
            all_exist = False
            print(f"   [ICON]️  Falta: {script}")

    print_status("Scripts del pipeline", all_exist)
    return all_exist


def test_imports():
    """Test that all scripts can be imported"""
    sys.path.insert(0, str(Path('scripts')))

    try:
        import config
        import utils
        passed = True
        msg = "Scripts importables correctamente"
    except Exception as e:
        passed = False
        msg = f"Error: {str(e)}"

    print_status("Importación de módulos", passed, msg)
    return passed


def test_api_connection():
    """Test connection to Claude API"""
    from dotenv import load_dotenv
    load_dotenv(override=True)

    api_key = os.getenv('ANTHROPIC_API_KEY')

    if not api_key or api_key == 'your_claude_api_key_here':
        print_status("Conexión con Claude API", False, "API key no configurada")
        return False

    try:
        from anthropic import Anthropic
        client = Anthropic(api_key=api_key)

        # Try with Claude Haiku 4.5
        message = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=50,
            messages=[
                {"role": "user", "content": "Responde solo: OK"}
            ]
        )

        response = message.content[0].text
        passed = True
        msg = f"Respuesta: {response}"

    except Exception as e:
        passed = False
        msg = f"Error: {str(e)[:50]}..."

    print_status("Conexión con Claude API", passed, msg)
    return passed


def main():
    """Run all verification checks"""
    print("\n" + "="*80)
    print("  VERIFICACIÓN DEL SISTEMA - Raisket Research Automation")
    print("="*80 + "\n")

    checks = [
        ("Python Version", verify_python_version),
        ("Dependencias", verify_dependencies),
        ("Estructura de directorios", verify_directory_structure),
        ("CSV de entrada", verify_input_csv),
        ("Archivo .env", verify_env_file),
        ("API Key", verify_api_key),
        ("Scripts", verify_scripts),
        ("Importación", test_imports),
    ]

    results = {}
    for check_name, check_func in checks:
        try:
            results[check_name] = check_func()
        except Exception as e:
            print_status(check_name, False, f"Error: {str(e)}")
            results[check_name] = False

    # Optional API test (only if API key configured)
    if results.get("API Key", False):
        print("\n[WAIT] Probando conexión con Claude API (puede tomar unos segundos)...\n")
        results["API Connection"] = test_api_connection()

    # Summary
    print("\n" + "="*80)
    print("  RESUMEN")
    print("="*80 + "\n")

    passed = sum(1 for v in results.values() if v)
    total = len(results)

    print(f"Verificaciones pasadas: {passed}/{total}\n")

    if all(results.values()):
        print("[CHECK] ¡SISTEMA LISTO PARA USAR!\n")
        print("Puedes ejecutar el pipeline con:")
        print("  python run_pipeline.py\n")
        print("O probar con una muestra pequeña:")
        print("  python test_sample.py 3")
        print("  python run_pipeline.py\n")
        return True
    else:
        print("[ICON]️  HAY PROBLEMAS QUE RESOLVER\n")
        print("Pasos sugeridos:\n")

        if not results.get("Dependencias", True):
            print("  1. Instalar dependencias:")
            print("     pip install -r requirements.txt\n")

        if not results.get("Archivo .env", True):
            print("  2. Crear archivo .env:")
            print("     copy .env.example .env  (Windows)")
            print("     cp .env.example .env    (Linux/Mac)\n")

        if not results.get("API Key", True):
            print("  3. Configurar API Key:")
            print("     - Editar .env")
            print("     - Agregar ANTHROPIC_API_KEY=tu_key_aqui")
            print("     - Ver SETUP_API_KEY.md para ayuda\n")

        if not results.get("CSV de entrada", True):
            print("  4. Verificar CSV de entrada:")
            print("     - Debe estar en: input/financial_products_rows.csv\n")

        print("Luego ejecuta de nuevo:")
        print("  python verify_setup.py\n")
        return False

    print("="*80 + "\n")


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n[ICON]️  Verificación cancelada por usuario")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n[SYMBOL] Error inesperado: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
