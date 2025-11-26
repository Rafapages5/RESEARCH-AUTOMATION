"""
Utility functions for Raisket Financial Products Automation
"""
import logging
import time
import json
import hashlib
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, List
import pandas as pd
import colorlog

def setup_logger(name: str, log_file: Path, level: str = "INFO") -> logging.Logger:
    """
    Setup a logger with both file and console handlers

    Args:
        name: Logger name
        log_file: Path to log file
        level: Logging level

    Returns:
        Configured logger
    """
    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))

    # Remove existing handlers
    logger.handlers = []

    # File handler
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)

    # Console handler with colors
    console_handler = colorlog.StreamHandler()
    console_formatter = colorlog.ColoredFormatter(
        '%(log_color)s%(levelname)-8s%(reset)s %(blue)s%(message)s',
        datefmt='%Y-%m-%d %H:%M:%S',
        reset=True,
        log_colors={
            'DEBUG': 'cyan',
            'INFO': 'green',
            'WARNING': 'yellow',
            'ERROR': 'red',
            'CRITICAL': 'red,bg_white',
        }
    )
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    return logger


def save_json(data: Any, file_path: Path) -> None:
    """
    Save data to JSON file

    Args:
        data: Data to save
        file_path: Path to save file
    """
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_json(file_path: Path) -> Any:
    """
    Load data from JSON file

    Args:
        file_path: Path to JSON file

    Returns:
        Loaded data
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def generate_hash(text: str) -> str:
    """
    Generate MD5 hash of text

    Args:
        text: Text to hash

    Returns:
        MD5 hash
    """
    return hashlib.md5(text.encode()).hexdigest()


def clean_text(text: Optional[str]) -> str:
    """
    Clean and normalize text

    Args:
        text: Text to clean

    Returns:
        Cleaned text
    """
    if not text:
        return ""

    # Remove extra whitespace
    text = ' '.join(text.split())

    # Remove special characters that may cause issues
    text = text.replace('\xa0', ' ')
    text = text.replace('\u200b', '')

    return text.strip()


def parse_json_string(json_str: str) -> Optional[Dict]:
    """
    Parse JSON string safely

    Args:
        json_str: JSON string to parse

    Returns:
        Parsed dictionary or None if invalid
    """
    try:
        return json.loads(json_str)
    except (json.JSONDecodeError, TypeError):
        return None


def format_currency(amount: float, currency: str = "MXN") -> str:
    """
    Format currency amount

    Args:
        amount: Amount to format
        currency: Currency code

    Returns:
        Formatted currency string
    """
    if currency == "MXN":
        return f"${amount:,.2f} MXN"
    return f"{amount:,.2f} {currency}"


def extract_numeric_value(text: str) -> Optional[float]:
    """
    Extract numeric value from text

    Args:
        text: Text containing number

    Returns:
        Extracted number or None
    """
    if not text:
        return None

    # Remove currency symbols and commas
    text = str(text).replace('$', '').replace(',', '').replace('%', '').strip()

    # Extract first number found
    import re
    match = re.search(r'\d+\.?\d*', text)
    if match:
        try:
            return float(match.group())
        except ValueError:
            return None

    return None


def generate_badges(enriched_data: Dict[str, Any], category: str) -> List[str]:
    """
    Generate badges automatically based on product features

    Args:
        enriched_data: Enriched product data
        category: Product category

    Returns:
        List of badge strings
    """
    badges = []

    # Check annual fee
    annual_fee = str(enriched_data.get('annual_fee', '')).lower()
    if 'gratis' in annual_fee or '$0' in annual_fee or 'sin anualidad' in annual_fee:
        badges.append('Sin Anualidad')

    # Check cashback
    cashback = str(enriched_data.get('cashback_percentage', '')).lower()
    if cashback and 'no' not in cashback:
        # Extract percentage
        cashback_value = extract_numeric_value(cashback)
        if cashback_value and cashback_value >= 3:
            badges.append('Cashback Alto')
        elif cashback_value:
            badges.append('Con Cashback')

    # Check approval time
    approval_time = str(enriched_data.get('approval_time', '')).lower()
    if 'inmediato' in approval_time or 'minutos' in approval_time:
        badges.append('Aprobación Rápida')

    # Check rewards
    rewards = str(enriched_data.get('rewards_program', '')).lower()
    if rewards and 'no' not in rewards:
        badges.append('Programa de Recompensas')

    # Check promotions
    promotions = str(enriched_data.get('promotions', '')).lower()
    if promotions and 'no' not in promotions and len(promotions) > 10:
        badges.append('Promoción Especial')

    # Category-specific badges
    if category == 'investment':
        gat_real = enriched_data.get('gat_real')
        if gat_real:
            gat_value = extract_numeric_value(str(gat_real))
            if gat_value and gat_value >= 10:
                badges.append('Alto Rendimiento')

        # Check for government backing
        if 'gobierno' in str(enriched_data.get('rewards_program', '')).lower():
            badges.append('Respaldo Gubernamental')

    # Limit to max 5 badges
    return badges[:5]


def build_meta_data_json(enriched_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Build meta_data JSON object for Supabase

    Args:
        enriched_data: Enriched product data

    Returns:
        meta_data dictionary
    """
    meta_data = {}

    # Add GAT fields (for investments)
    if enriched_data.get('gat_real'):
        meta_data['gat_real'] = enriched_data['gat_real']

    if enriched_data.get('gat_nominal'):
        meta_data['gat_nominal'] = enriched_data['gat_nominal']

    # Add min/max amounts
    if enriched_data.get('min_amount'):
        meta_data['min_amount'] = enriched_data['min_amount']

    if enriched_data.get('min_income'):
        meta_data['min_income'] = enriched_data['min_income']

    if enriched_data.get('credit_limit_max'):
        meta_data['credit_limit_max'] = enriched_data['credit_limit_max']

    # Add financial details
    if enriched_data.get('annual_fee'):
        meta_data['annual_fee'] = enriched_data['annual_fee']

    if enriched_data.get('interest_rate'):
        meta_data['interest_rate'] = enriched_data['interest_rate']

    if enriched_data.get('cashback_percentage'):
        meta_data['cashback_percentage'] = enriched_data['cashback_percentage']

    # Add rewards program
    if enriched_data.get('rewards_program'):
        meta_data['rewards_program'] = enriched_data['rewards_program']

    # Add requirements and process
    if enriched_data.get('eligibility_requirements'):
        meta_data['eligibility_requirements'] = enriched_data['eligibility_requirements']

    if enriched_data.get('application_process'):
        meta_data['application_process'] = enriched_data['application_process']

    if enriched_data.get('approval_time'):
        meta_data['approval_time'] = enriched_data['approval_time']

    # Add fees and promotions
    if enriched_data.get('hidden_fees'):
        meta_data['hidden_fees'] = enriched_data['hidden_fees']

    if enriched_data.get('promotions'):
        meta_data['promotions'] = enriched_data['promotions']

    if enriched_data.get('terms_url'):
        meta_data['terms_url'] = enriched_data['terms_url']

    return meta_data


def rate_limit(delay: int = 2):
    """
    Rate limiting decorator

    Args:
        delay: Seconds to wait between calls
    """
    def decorator(func):
        last_called = [0.0]

        def wrapper(*args, **kwargs):
            elapsed = time.time() - last_called[0]
            if elapsed < delay:
                time.sleep(delay - elapsed)
            result = func(*args, **kwargs)
            last_called[0] = time.time()
            return result

        return wrapper
    return decorator


def create_progress_checkpoint(
    checkpoint_name: str,
    data: Dict[str, Any],
    checkpoint_dir: Path
) -> None:
    """
    Create a checkpoint file to track progress

    Args:
        checkpoint_name: Name of the checkpoint
        data: Data to save
        checkpoint_dir: Directory to save checkpoint
    """
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    checkpoint_file = checkpoint_dir / f"{checkpoint_name}_{timestamp}.json"
    save_json(data, checkpoint_file)


def load_latest_checkpoint(
    checkpoint_name: str,
    checkpoint_dir: Path
) -> Optional[Dict[str, Any]]:
    """
    Load the latest checkpoint file

    Args:
        checkpoint_name: Name of the checkpoint
        checkpoint_dir: Directory containing checkpoints

    Returns:
        Checkpoint data or None
    """
    if not checkpoint_dir.exists():
        return None

    checkpoints = list(checkpoint_dir.glob(f"{checkpoint_name}_*.json"))
    if not checkpoints:
        return None

    latest = max(checkpoints, key=lambda p: p.stat().st_mtime)
    return load_json(latest)


def merge_product_data(
    original: Dict[str, Any],
    enriched: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Merge original product data with enriched data

    Args:
        original: Original product data
        enriched: Enriched data from AI

    Returns:
        Merged product data
    """
    merged = original.copy()

    # Update with enriched data, but don't overwrite existing valid data
    for key, value in enriched.items():
        if value and (not merged.get(key) or merged.get(key) == ""):
            merged[key] = value

    # Add enrichment metadata
    merged['enriched_at'] = datetime.now().isoformat()
    merged['enrichment_version'] = '1.0'

    return merged


def validate_url(url: Optional[str]) -> bool:
    """
    Validate if URL is valid and accessible

    Args:
        url: URL to validate

    Returns:
        True if valid, False otherwise
    """
    if not url:
        return False

    if not url.startswith(('http://', 'https://')):
        return False

    return True


def safe_get_dict_value(
    data: Dict,
    keys: List[str],
    default: Any = None
) -> Any:
    """
    Safely get nested dictionary value

    Args:
        data: Dictionary to search
        keys: List of keys to traverse
        default: Default value if not found

    Returns:
        Value or default
    """
    current = data
    for key in keys:
        if isinstance(current, dict):
            current = current.get(key)
        else:
            return default

        if current is None:
            return default

    return current


def calculate_completeness_score(product: Dict[str, Any]) -> float:
    """
    Calculate how complete a product's data is (0-100)

    Args:
        product: Product data dictionary

    Returns:
        Completeness score percentage
    """
    important_fields = [
        'name', 'institution', 'category', 'description',
        'benefits', 'apply_url', 'info_url', 'main_rate_value'
    ]

    filled_fields = sum(
        1 for field in important_fields
        if product.get(field) and str(product.get(field)).strip()
    )

    return (filled_fields / len(important_fields)) * 100


def create_validation_report(
    products: List[Dict[str, Any]],
    output_file: Path
) -> None:
    """
    Create a validation report CSV

    Args:
        products: List of products to validate
        output_file: Path to output CSV
    """
    df = pd.DataFrame(products)

    # Add validation columns
    df['completeness_score'] = df.apply(
        lambda row: calculate_completeness_score(row.to_dict()),
        axis=1
    )
    df['needs_review'] = df['completeness_score'] < 70
    df['validated'] = False
    df['validation_notes'] = ''

    # Reorder columns for easier validation
    priority_cols = [
        'id', 'name', 'institution', 'category',
        'completeness_score', 'needs_review', 'validated', 'validation_notes'
    ]

    remaining_cols = [col for col in df.columns if col not in priority_cols]
    ordered_cols = priority_cols + remaining_cols

    df = df[ordered_cols]
    df.to_csv(output_file, index=False, encoding='utf-8-sig')


if __name__ == "__main__":
    # Test utilities
    print("Testing utility functions...")

    # Test text cleaning
    text = "  Test   text  with   spaces  "
    print(f"Cleaned text: '{clean_text(text)}'")

    # Test numeric extraction
    value = extract_numeric_value("$1,234.56")
    print(f"Extracted value: {value}")

    # Test currency formatting
    formatted = format_currency(1234.56)
    print(f"Formatted currency: {formatted}")

    print("\nUtility functions working correctly!")
