"""
Script 3: Upload Enriched Products to Supabase
Validates and uploads data without duplicating existing records
Uses UPSERT strategy based on product ID
"""
import sys
import json
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
import pandas as pd
from tqdm import tqdm

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent))

from config import (
    ENRICHED_DATA_DIR, LOG_FILE,
    SUPABASE_URL, SUPABASE_KEY, SUPABASE_TABLE, SUPABASE_VERIFY_SSL
)
from utils import setup_logger, load_json

# Import Supabase client
try:
    from supabase import create_client, Client
except ImportError:
    print("ERROR: supabase package not installed")
    print("Please run: pip install supabase")
    sys.exit(1)

# Setup logger
logger = setup_logger("supabase_uploader", LOG_FILE)


class SupabaseUploader:
    """Upload enriched products to Supabase with deduplication"""

    def __init__(self):
        """Initialize Supabase client"""
        if not SUPABASE_URL or not SUPABASE_KEY:
            raise ValueError(
                "SUPABASE_URL and SUPABASE_KEY must be set in .env file\n"
                "Get these from: https://supabase.com/dashboard/project/_/settings/api"
            )

        try:
            # Configure SSL verification
            if not SUPABASE_VERIFY_SSL:
                logger.warning("SSL verification is DISABLED - only use this in development!")
                import ssl
                import urllib3
                urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

                # Create client with SSL verification disabled
                import os
                os.environ['CURL_CA_BUNDLE'] = ''
                os.environ['REQUESTS_CA_BUNDLE'] = ''

            self.supabase: Client = create_client(
                SUPABASE_URL,
                SUPABASE_KEY,
                options={
                    'schema': 'public',
                    'headers': {},
                    'auto_refresh_token': True,
                    'persist_session': True,
                }
            )
            logger.info(f"Supabase client initialized successfully (SSL verify: {SUPABASE_VERIFY_SSL})")
        except Exception as e:
            logger.error(f"Failed to initialize Supabase client: {str(e)}")
            raise

        self.table_name = SUPABASE_TABLE
        self.inserted_count = 0
        self.updated_count = 0
        self.skipped_count = 0
        self.failed_count = 0

    def fetch_existing_products(self) -> Dict[str, Dict[str, Any]]:
        """
        Fetch all existing products from Supabase

        Returns:
            Dictionary mapping product IDs to their data
        """
        try:
            logger.info(f"Fetching existing products from '{self.table_name}' table...")

            # Fetch all products (paginated if needed)
            response = self.supabase.table(self.table_name).select("*").execute()

            if not response.data:
                logger.warning("No existing products found in database")
                return {}

            # Create lookup dictionary by ID
            existing_products = {
                product['id']: product
                for product in response.data
            }

            logger.info(f"Found {len(existing_products)} existing products")
            return existing_products

        except Exception as e:
            logger.error(f"Error fetching existing products: {str(e)}")
            # Return empty dict to allow upload to continue
            return {}

    def compare_products(
        self,
        new_product: Dict[str, Any],
        existing_product: Dict[str, Any]
    ) -> Tuple[bool, List[str]]:
        """
        Compare new product with existing to detect changes

        Args:
            new_product: Product from CSV/enrichment
            existing_product: Product from database

        Returns:
            Tuple of (has_changes, list_of_changed_fields)
        """
        changed_fields = []

        # Key fields to compare (ignore timestamps and metadata)
        compare_fields = [
            'name', 'institution', 'category', 'description',
            'main_rate_label', 'main_rate_value', 'main_rate_numeric',
            'benefits', 'badges', 'meta_data', 'apply_url', 'info_url',
            'is_featured', 'is_promoted', 'rating', 'is_active'
        ]

        for field in compare_fields:
            new_value = new_product.get(field)
            existing_value = existing_product.get(field)

            # Normalize None values
            if new_value is None:
                new_value = ""
            if existing_value is None:
                existing_value = ""

            # Handle JSON fields (benefits, badges, meta_data)
            if field in ['benefits', 'badges', 'meta_data']:
                # Convert strings to dict/list for comparison
                if isinstance(new_value, str):
                    try:
                        new_value = json.loads(new_value) if new_value else {}
                    except:
                        pass
                if isinstance(existing_value, str):
                    try:
                        existing_value = json.loads(existing_value) if existing_value else {}
                    except:
                        pass

            # Compare values
            if str(new_value) != str(existing_value):
                changed_fields.append(field)

        has_changes = len(changed_fields) > 0
        return has_changes, changed_fields

    def prepare_product_for_upload(
        self,
        product: Dict[str, Any],
        is_update: bool = False
    ) -> Dict[str, Any]:
        """
        Prepare product data for Supabase upload

        Args:
            product: Product dictionary
            is_update: Whether this is an update or insert

        Returns:
            Cleaned product data ready for upload
        """
        # Create a copy
        clean_product = product.copy()

        # Ensure JSON fields are properly formatted
        json_fields = ['benefits', 'badges', 'meta_data']
        for field in json_fields:
            if field in clean_product:
                value = clean_product[field]
                # If it's already a string (from CSV), keep it
                # If it's a dict/list, convert to JSON string
                if isinstance(value, (dict, list)):
                    clean_product[field] = json.dumps(value, ensure_ascii=False)
                elif value is None or value == '':
                    clean_product[field] = '[]' if field != 'meta_data' else '{}'

        # Set timestamps
        current_time = datetime.now().isoformat()
        if is_update:
            clean_product['updated_at'] = current_time
        else:
            # For new records, set both created_at and updated_at
            if 'created_at' not in clean_product or not clean_product['created_at']:
                clean_product['created_at'] = current_time
            clean_product['updated_at'] = current_time

        # Ensure required fields have defaults
        defaults = {
            'is_featured': False,
            'is_promoted': False,
            'is_active': True,
            'rating': 0.0,
            'review_count': 0,
            'sort_order': 0,
        }

        for field, default_value in defaults.items():
            if field not in clean_product or clean_product[field] is None:
                clean_product[field] = default_value

        # Remove any NaN values (pandas artifacts)
        clean_product = {
            k: (None if pd.isna(v) else v)
            for k, v in clean_product.items()
        }

        return clean_product

    def upload_product(
        self,
        product: Dict[str, Any],
        existing_product: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Upload or update a single product

        Args:
            product: Product data to upload
            existing_product: Existing product data (if any)

        Returns:
            True if successful, False otherwise
        """
        product_id = product.get('id')
        product_name = product.get('name', 'Unknown')

        try:
            if existing_product:
                # Check if there are changes
                has_changes, changed_fields = self.compare_products(
                    product, existing_product
                )

                if not has_changes:
                    logger.info(f"No changes for: {product_name} (ID: {product_id})")
                    self.skipped_count += 1
                    return True

                # Update existing product
                logger.info(
                    f"Updating: {product_name} (ID: {product_id}) - "
                    f"Changed fields: {', '.join(changed_fields)}"
                )

                clean_product = self.prepare_product_for_upload(product, is_update=True)

                response = self.supabase.table(self.table_name)\
                    .update(clean_product)\
                    .eq('id', product_id)\
                    .execute()

                logger.info(f"Successfully updated: {product_name}")
                self.updated_count += 1
                return True

            else:
                # Insert new product
                logger.info(f"Inserting new: {product_name} (ID: {product_id})")

                clean_product = self.prepare_product_for_upload(product, is_update=False)

                response = self.supabase.table(self.table_name)\
                    .insert(clean_product)\
                    .execute()

                logger.info(f"Successfully inserted: {product_name}")
                self.inserted_count += 1
                return True

        except Exception as e:
            logger.error(f"Error uploading {product_name}: {str(e)}")
            self.failed_count += 1
            return False

    def validate_products(
        self,
        products: List[Dict[str, Any]]
    ) -> Tuple[List[Dict[str, Any]], List[str]]:
        """
        Validate products before upload

        Args:
            products: List of product dictionaries

        Returns:
            Tuple of (valid_products, validation_errors)
        """
        valid_products = []
        errors = []

        required_fields = ['id', 'name', 'institution', 'category']

        for idx, product in enumerate(products):
            product_errors = []

            # Check required fields
            for field in required_fields:
                if field not in product or not product[field]:
                    product_errors.append(f"Missing required field: {field}")

            # Validate ID format (should be UUID)
            product_id = product.get('id', '')
            if product_id and len(product_id) != 36:
                product_errors.append(f"Invalid ID format: {product_id}")

            if product_errors:
                error_msg = f"Product #{idx + 1} ({product.get('name', 'Unknown')}): " + \
                           "; ".join(product_errors)
                errors.append(error_msg)
            else:
                valid_products.append(product)

        return valid_products, errors

    def upload_batch(
        self,
        products: List[Dict[str, Any]],
        existing_products: Dict[str, Dict[str, Any]]
    ) -> Dict[str, int]:
        """
        Upload a batch of products

        Args:
            products: List of products to upload
            existing_products: Dictionary of existing products

        Returns:
            Statistics dictionary
        """
        logger.info(f"Processing {len(products)} products...")

        for product in tqdm(products, desc="Uploading products"):
            product_id = product.get('id')
            existing = existing_products.get(product_id)

            self.upload_product(product, existing)

            # Small delay to avoid rate limiting
            time.sleep(0.1)

        return {
            'inserted': self.inserted_count,
            'updated': self.updated_count,
            'skipped': self.skipped_count,
            'failed': self.failed_count,
            'total': len(products)
        }

    def generate_report(
        self,
        stats: Dict[str, int],
        validation_errors: List[str],
        elapsed_time: float
    ) -> str:
        """
        Generate upload report

        Args:
            stats: Upload statistics
            validation_errors: List of validation errors
            elapsed_time: Time taken for upload

        Returns:
            Formatted report string
        """
        report = []
        report.append("=" * 80)
        report.append("SUPABASE UPLOAD REPORT")
        report.append("=" * 80)
        report.append(f"Table: {self.table_name}")
        report.append(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"Duration: {elapsed_time:.2f} seconds")
        report.append("")
        report.append("STATISTICS:")
        report.append(f"  Total products processed: {stats['total']}")
        report.append(f"  ✓ Inserted (new):         {stats['inserted']}")
        report.append(f"  ✓ Updated (changed):      {stats['updated']}")
        report.append(f"  - Skipped (no changes):   {stats['skipped']}")
        report.append(f"  ✗ Failed (errors):        {stats['failed']}")
        report.append("")

        if validation_errors:
            report.append("VALIDATION ERRORS:")
            for error in validation_errors:
                report.append(f"  - {error}")
            report.append("")

        success_rate = ((stats['inserted'] + stats['updated']) / stats['total'] * 100) \
                       if stats['total'] > 0 else 0
        report.append(f"Success Rate: {success_rate:.1f}%")
        report.append("=" * 80)

        return "\n".join(report)


def load_latest_enriched_file() -> Optional[Tuple[str, List[Dict[str, Any]]]]:
    """
    Load the most recent enriched data file

    Returns:
        Tuple of (file_path, products_list) or None if not found
    """
    # Look for JSON files first (they have all the data)
    json_files = list(ENRICHED_DATA_DIR.glob("enriched_supabase_*.json"))

    if json_files:
        latest_file = max(json_files, key=lambda p: p.stat().st_mtime)
        logger.info(f"Loading enriched data from: {latest_file}")
        products = load_json(latest_file)
        return str(latest_file), products

    # Fallback to CSV files
    csv_files = list(ENRICHED_DATA_DIR.glob("enriched_supabase_*.csv"))

    if csv_files:
        latest_file = max(csv_files, key=lambda p: p.stat().st_mtime)
        logger.info(f"Loading enriched data from: {latest_file}")
        df = pd.read_csv(latest_file)
        products = df.to_dict('records')
        return str(latest_file), products

    return None


def main():
    """Main execution function"""
    logger.info("=" * 80)
    logger.info("Starting Supabase Upload Process")
    logger.info("=" * 80)

    # Load enriched data
    result = load_latest_enriched_file()
    if not result:
        logger.error("No enriched data files found!")
        logger.error(f"Please run script 02 first to generate enriched data")
        return

    file_path, products = result
    logger.info(f"Loaded {len(products)} products from: {file_path}")

    # Initialize uploader
    try:
        uploader = SupabaseUploader()
    except Exception as e:
        logger.error(f"Failed to initialize uploader: {str(e)}")
        return

    # Validate products
    logger.info("Validating products...")
    valid_products, validation_errors = uploader.validate_products(products)

    if validation_errors:
        logger.warning(f"Found {len(validation_errors)} validation errors:")
        for error in validation_errors:
            logger.warning(f"  - {error}")

    if not valid_products:
        logger.error("No valid products to upload!")
        return

    logger.info(f"Validated {len(valid_products)} products for upload")

    # Fetch existing products from database
    existing_products = uploader.fetch_existing_products()

    # Upload products
    start_time = time.time()
    stats = uploader.upload_batch(valid_products, existing_products)
    elapsed_time = time.time() - start_time

    # Generate and print report
    report = uploader.generate_report(stats, validation_errors, elapsed_time)
    print("\n" + report)
    logger.info("Upload process completed")

    # Save report to file
    report_file = ENRICHED_DATA_DIR / f"upload_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(report)
    logger.info(f"Report saved to: {report_file}")


if __name__ == "__main__":
    main()
