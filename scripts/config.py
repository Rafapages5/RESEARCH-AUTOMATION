"""
Configuration management for Raisket Financial Products Automation
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables (override=True to force reload)
load_dotenv(override=True)

# Project paths
PROJECT_ROOT = Path(__file__).parent.parent
INPUT_DIR = PROJECT_ROOT / "input"
OUTPUT_DIR = PROJECT_ROOT / "output"
LOGS_DIR = PROJECT_ROOT / "logs"
SCRAPED_DATA_DIR = OUTPUT_DIR / "scraped_data"
ENRICHED_DATA_DIR = OUTPUT_DIR / "enriched_data"
VALIDATION_QUEUE_DIR = OUTPUT_DIR / "validation_queue"

# Ensure directories exist
for directory in [INPUT_DIR, OUTPUT_DIR, LOGS_DIR, SCRAPED_DATA_DIR,
                  ENRICHED_DATA_DIR, VALIDATION_QUEUE_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# API Configuration
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
if not ANTHROPIC_API_KEY:
    print("WARNING: ANTHROPIC_API_KEY not found. Please set it in .env file")

# Google Sheets Configuration
GOOGLE_SHEETS_ENABLED = os.getenv("GOOGLE_SHEETS_ENABLED", "false").lower() == "true"
GOOGLE_CREDENTIALS_FILE = os.getenv("GOOGLE_CREDENTIALS_FILE", "credentials.json")
GOOGLE_SPREADSHEET_ID = os.getenv("GOOGLE_SPREADSHEET_ID")

# Web Scraping Configuration
REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "30"))
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
RATE_LIMIT_DELAY = int(os.getenv("RATE_LIMIT_DELAY", "2"))

# Processing Configuration
BATCH_SIZE = int(os.getenv("BATCH_SIZE", "10"))
MAX_CONCURRENT_REQUESTS = int(os.getenv("MAX_CONCURRENT_REQUESTS", "5"))

# Logging Configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = LOGS_DIR / "automation.log"

# Output Configuration
OUTPUT_FORMAT = os.getenv("OUTPUT_FORMAT", "csv")

# Input file
INPUT_CSV = INPUT_DIR / "financial_products_rows.csv"

# Headers for web requests
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'es-MX,es;q=0.9,en;q=0.8',
    'Accept-Encoding': 'gzip, deflate, br',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1'
}

# Claude API Configuration
# Using Claude Haiku 4.5 - latest Haiku model
CLAUDE_MODEL = "claude-haiku-4-5-20251001"
CLAUDE_MAX_TOKENS = 4096
CLAUDE_TEMPERATURE = 0

# Supabase Configuration
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
SUPABASE_TABLE = os.getenv("SUPABASE_TABLE", "financial_products")
SUPABASE_VERIFY_SSL = os.getenv("SUPABASE_VERIFY_SSL", "true").lower() == "true"

# Product categories mapping
PRODUCT_CATEGORIES = {
    'credit_card': 'Tarjeta de Crédito',
    'personal_loan': 'Préstamo Personal',
    'investment': 'Inversión',
    'debit_card': 'Tarjeta de Débito',
    'savings_account': 'Cuenta de Ahorro',
    'checking_account': 'Cuenta de Cheques'
}

# Fields to extract and enrich (Supabase structure)
SUPABASE_ENRICHMENT_FIELDS = [
    # Main rate fields
    'main_rate_label',
    'main_rate_value',
    'main_rate_numeric',

    # Benefits and badges
    'benefits',  # Array
    'badges',    # Array (auto-generated)

    # Meta data fields
    'annual_fee',
    'interest_rate',
    'min_income',
    'credit_limit_max',
    'cashback_percentage',
    'rewards_program',
    'eligibility_requirements',
    'application_process',
    'approval_time',
    'hidden_fees',
    'promotions',
    'terms_url',

    # Investment-specific
    'gat_real',
    'gat_nominal',
    'min_amount',
]

# Legacy fields (for backward compatibility)
ENRICHMENT_FIELDS = [
    'annual_fee',
    'interest_rate',
    'min_income',
    'max_credit_limit',
    'cashback_percentage',
    'rewards_program',
    'eligibility_requirements',
    'application_process',
    'approval_time',
    'key_benefits',
    'hidden_fees',
    'promotions',
    'terms_and_conditions_url'
]

def validate_config():
    """Validate that all required configuration is present"""
    errors = []

    if not ANTHROPIC_API_KEY:
        errors.append("ANTHROPIC_API_KEY is required")

    if not INPUT_CSV.exists():
        errors.append(f"Input CSV not found at {INPUT_CSV}")

    if GOOGLE_SHEETS_ENABLED and not GOOGLE_SPREADSHEET_ID:
        errors.append("GOOGLE_SPREADSHEET_ID required when Google Sheets is enabled")

    return errors

if __name__ == "__main__":
    errors = validate_config()
    if errors:
        print("Configuration errors:")
        for error in errors:
            print(f"  - {error}")
    else:
        print("Configuration is valid!")
        print(f"Project root: {PROJECT_ROOT}")
        print(f"Input CSV: {INPUT_CSV}")
        print(f"Claude Model: {CLAUDE_MODEL}")
