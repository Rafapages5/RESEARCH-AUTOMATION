"""
Script simple para probar la conexión con Claude API
"""
import os
from dotenv import load_dotenv

# Cargar variables de entorno (override=True para forzar la recarga)
load_dotenv(override=True)

api_key = os.getenv('ANTHROPIC_API_KEY')

print("=" * 60)
print("PRUEBA DE CONEXION CON CLAUDE API")
print("=" * 60)
print()

# Verificar que existe la API key
print(f"DEBUG: API key leida: '{api_key}'")
print(f"DEBUG: Tipo: {type(api_key)}")
print(f"DEBUG: Es None: {api_key is None}")
if api_key:
    print(f"DEBUG: Primeros 20 chars: '{api_key[:20]}'")
    print(f"DEBUG: Comienza con sk-ant: {api_key.startswith('sk-ant') if api_key else 'N/A'}")
print()

if not api_key:
    print("ERROR: No se encontro ANTHROPIC_API_KEY en .env")
    exit(1)

if api_key == 'your_claude_api_key_here':
    print("ERROR: La API key no ha sido configurada")
    print("Edita el archivo .env y agrega tu API key real")
    exit(1)

print(f"API Key encontrada: {api_key[:20]}... (largo: {len(api_key)} caracteres)")
print()

# Intentar conectar
try:
    from anthropic import Anthropic

    print("Creando cliente de Anthropic...")
    client = Anthropic(api_key=api_key)

    # Intentar con diferentes modelos
    models_to_try = [
        "claude-3-5-sonnet-20241022",  # Modelo actual
        "claude-3-5-sonnet-20240620",  # Versión anterior
        "claude-3-opus-20240229",      # Opus
        "claude-3-sonnet-20240229",    # Sonnet 3
        "claude-3-haiku-20240307"      # Haiku
    ]

    message = None
    working_model = None

    for model in models_to_try:
        try:
            print(f"Probando modelo: {model}...")
            message = client.messages.create(
                model=model,
                max_tokens=50,
                messages=[
                    {"role": "user", "content": "Responde solo: OK"}
                ]
            )
            working_model = model
            print(f"  -> Funciona!")
            break
        except Exception as e:
            print(f"  -> Error: {type(e).__name__}")
            continue

    if not message:
        raise Exception("Ningun modelo funciono. Verifica tu API key.")

    response = message.content[0].text
    print()
    print(f"EXITO! Respuesta de Claude: {response}")
    print(f"Modelo que funciona: {working_model}")
    print()
    print("=" * 60)
    print("La API key funciona correctamente!")
    print("=" * 60)

except Exception as e:
    print()
    print(f"ERROR al conectar con la API:")
    print(f"Tipo de error: {type(e).__name__}")
    print(f"Mensaje: {str(e)}")
    print()

    # Diagnóstico adicional
    if "404" in str(e):
        print("DIAGNOSTICO:")
        print("- Error 404 indica que la API key no es valida")
        print("- Verifica que copiaste la API key completa desde:")
        print("  https://console.anthropic.com/settings/keys")
        print("- La API key debe comenzar con: sk-ant-api03-")
        print(f"- Tu API key comienza con: {api_key[:15]}...")
        print(f"- Longitud esperada: ~100-110 caracteres")
        print(f"- Longitud actual: {len(api_key)} caracteres")
    elif "401" in str(e):
        print("DIAGNOSTICO:")
        print("- Error 401 indica autenticacion invalida")
        print("- La API key puede estar mal formateada")
    elif "429" in str(e):
        print("DIAGNOSTICO:")
        print("- Error 429 indica limite de rate excedido")
        print("- Espera unos minutos antes de reintentar")

    print()
    print("=" * 60)
    exit(1)
