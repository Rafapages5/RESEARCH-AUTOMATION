"""
Script de verificacion simple sin emojis (compatible con Windows)
"""
import sys
import os
from pathlib import Path

def print_status(check_name, passed, message=""):
    """Print check status without emojis"""
    status = "[OK]" if passed else "[FAIL]"
    print(f"{status} {check_name}")
    if message:
        print(f"     {message}")

def test_api_connection():
    """Test connection to Claude API"""
    from dotenv import load_dotenv
    load_dotenv(override=True)

    api_key = os.getenv('ANTHROPIC_API_KEY')

    if not api_key or api_key == 'your_claude_api_key_here':
        print_status("Conexion con Claude API", False, "API key no configurada")
        return False

    try:
        from anthropic import Anthropic
        client = Anthropic(api_key=api_key)

        print("\nProbando conexion con Claude API...")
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
        msg = f"Error: {str(e)[:80]}..."

    print_status("Conexion con Claude API", passed, msg)
    return passed

def verify_dependencies():
    """Verify required packages"""
    print("\nVerificando dependencias...")
    required_packages = [
        'pandas', 'requests', 'bs4', 'anthropic',
        'dotenv', 'tqdm', 'colorlog'
    ]

    all_installed = True
    missing = []

    for package in required_packages:
        try:
            __import__(package)
            print(f"  [OK] {package}")
        except ImportError:
            all_installed = False
            missing.append(package)
            print(f"  [FAIL] {package}")

    return all_installed

def main():
    print("=" * 70)
    print("  VERIFICACION DEL SISTEMA - Raisket Research Automation")
    print("=" * 70)

    # Test dependencies
    deps_ok = verify_dependencies()

    if not deps_ok:
        print("\n[FAIL] Faltan dependencias. Ejecuta: pip install -r requirements.txt")
        return False

    # Test API connection
    api_ok = test_api_connection()

    print("\n" + "=" * 70)
    if api_ok:
        print("EXITO! El sistema esta listo para usar.")
        print("\nPuedes ejecutar:")
        print("  python run_pipeline.py")
        print("=" * 70)
        return True
    else:
        print("HAY PROBLEMAS CON LA API KEY")
        print("\nVerifica:")
        print("1. Que la API key este correctamente configurada en .env")
        print("2. Que tenga acceso al modelo claude-3-haiku-20240307")
        print("3. Consulta: https://console.anthropic.com/settings/keys")
        print("=" * 70)
        return False

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\nError inesperado: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
