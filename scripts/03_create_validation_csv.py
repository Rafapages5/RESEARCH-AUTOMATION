"""
Script 3: Create Validation CSV
Prepares enriched data for manual validation
"""
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any
import pandas as pd

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent))

from config import (
    ENRICHED_DATA_DIR, VALIDATION_QUEUE_DIR, LOG_FILE
)
from utils import (
    setup_logger, load_json, calculate_completeness_score
)

# Setup logger
logger = setup_logger("validation_csv", LOG_FILE)


class ValidationCSVCreator:
    """Create validation CSV from enriched data"""

    def __init__(self):
        self.validation_fields = [
            # Identification
            'id',
            'name',
            'institution',
            'category',
            'slug',

            # Validation status
            'completeness_score',
            'needs_review',
            'validated',
            'validation_notes',

            # URLs
            'info_url',
            'apply_url',

            # Core information
            'description',
            'main_rate_label',
            'main_rate_value',
            'main_rate_numeric',

            # Enriched financial details
            'annual_fee',
            'interest_rate',
            'min_income',
            'max_credit_limit',
            'cashback_percentage',
            'rewards_program',

            # Process details
            'approval_time',
            'application_process',

            # Benefits and requirements
            'key_benefits',
            'benefits',
            'eligibility_requirements',
            'hidden_fees',
            'promotions',

            # Metadata
            'target_audience',
            'is_featured',
            'is_promoted',
            'rating',
            'review_count',

            # Reference URLs
            'terms_and_conditions_url',

            # Enrichment metadata
            'enriched_at',
            'enrichment_failed'
        ]

    def load_latest_enriched_data(self) -> List[Dict[str, Any]]:
        """
        Load the most recent enriched data file

        Returns:
            List of enriched products
        """
        json_files = list(ENRICHED_DATA_DIR.glob("enriched_products_*.json"))

        if not json_files:
            raise FileNotFoundError("No enriched data files found. Run 02_ai_enricher.py first.")

        latest_file = max(json_files, key=lambda p: p.stat().st_mtime)
        logger.info(f"Loading enriched data from: {latest_file}")

        data = load_json(latest_file)
        logger.info(f"Loaded {len(data)} enriched products")

        return data

    def prepare_validation_data(
        self,
        enriched_products: List[Dict[str, Any]]
    ) -> pd.DataFrame:
        """
        Prepare data for validation

        Args:
            enriched_products: List of enriched product dictionaries

        Returns:
            DataFrame ready for validation
        """
        # Convert to DataFrame
        df = pd.DataFrame(enriched_products)

        # Calculate completeness score
        df['completeness_score'] = df.apply(
            lambda row: calculate_completeness_score(row.to_dict()),
            axis=1
        )

        # Determine which products need review
        df['needs_review'] = (
            (df['completeness_score'] < 70) |
            (df.get('enrichment_failed', False) == True) |
            (df['description'].isna()) |
            (df['info_url'].isna())
        )

        # Add validation columns
        df['validated'] = False
        df['validation_notes'] = ''

        # Convert list fields to strings for CSV compatibility
        list_fields = ['key_benefits', 'benefits', 'eligibility_requirements', 'hidden_fees']
        for field in list_fields:
            if field in df.columns:
                df[field] = df[field].apply(
                    lambda x: ' | '.join(x) if isinstance(x, list) else str(x) if pd.notna(x) else ''
                )

        # Ensure all validation fields exist
        for field in self.validation_fields:
            if field not in df.columns:
                df[field] = ''

        # Reorder columns
        available_fields = [f for f in self.validation_fields if f in df.columns]
        df = df[available_fields]

        # Sort by needs_review (True first) and then by completeness_score
        df = df.sort_values(
            by=['needs_review', 'completeness_score'],
            ascending=[False, True]
        )

        return df

    def create_validation_csv(
        self,
        validation_df: pd.DataFrame
    ) -> str:
        """
        Create validation CSV file

        Args:
            validation_df: DataFrame with validation data

        Returns:
            Path to created CSV file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = VALIDATION_QUEUE_DIR / f"validation_queue_{timestamp}.csv"

        # Save CSV with UTF-8 BOM for Excel compatibility
        validation_df.to_csv(
            output_file,
            index=False,
            encoding='utf-8-sig'
        )

        logger.info(f"Validation CSV created: {output_file}")
        return str(output_file)

    def create_validation_summary(
        self,
        validation_df: pd.DataFrame
    ) -> str:
        """
        Create a summary report of validation queue

        Args:
            validation_df: DataFrame with validation data

        Returns:
            Path to summary file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        summary_file = VALIDATION_QUEUE_DIR / f"validation_summary_{timestamp}.txt"

        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("VALIDATION QUEUE SUMMARY\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 80 + "\n\n")

            # Overall statistics
            f.write("OVERALL STATISTICS:\n")
            f.write(f"Total products: {len(validation_df)}\n")
            f.write(f"Products needing review: {validation_df['needs_review'].sum()}\n")
            f.write(f"Products validated: {validation_df['validated'].sum()}\n")
            f.write(f"Average completeness: {validation_df['completeness_score'].mean():.2f}%\n\n")

            # By category
            f.write("BY CATEGORY:\n")
            category_stats = validation_df.groupby('category').agg({
                'id': 'count',
                'needs_review': 'sum',
                'completeness_score': 'mean'
            }).round(2)
            category_stats.columns = ['Count', 'Needs Review', 'Avg Completeness']
            f.write(category_stats.to_string())
            f.write("\n\n")

            # By institution
            f.write("BY INSTITUTION (Top 10):\n")
            institution_stats = validation_df.groupby('institution').agg({
                'id': 'count',
                'needs_review': 'sum',
                'completeness_score': 'mean'
            }).round(2).sort_values('id', ascending=False).head(10)
            institution_stats.columns = ['Count', 'Needs Review', 'Avg Completeness']
            f.write(institution_stats.to_string())
            f.write("\n\n")

            # Completeness distribution
            f.write("COMPLETENESS DISTRIBUTION:\n")
            f.write(f"0-25%:   {len(validation_df[validation_df['completeness_score'] <= 25])} products\n")
            f.write(f"26-50%:  {len(validation_df[(validation_df['completeness_score'] > 25) & (validation_df['completeness_score'] <= 50)])} products\n")
            f.write(f"51-75%:  {len(validation_df[(validation_df['completeness_score'] > 50) & (validation_df['completeness_score'] <= 75)])} products\n")
            f.write(f"76-100%: {len(validation_df[validation_df['completeness_score'] > 75])} products\n\n")

            # Products with missing URLs
            missing_urls = validation_df[
                (validation_df['info_url'].isna()) |
                (validation_df['info_url'] == '')
            ]
            f.write(f"Products missing info URL: {len(missing_urls)}\n")

            # Enrichment failures
            if 'enrichment_failed' in validation_df.columns:
                failed = validation_df[validation_df['enrichment_failed'] == True]
                f.write(f"Enrichment failures: {len(failed)}\n")

            f.write("\n" + "=" * 80 + "\n")

        logger.info(f"Summary report created: {summary_file}")
        return str(summary_file)

    def create_priority_list(
        self,
        validation_df: pd.DataFrame
    ) -> str:
        """
        Create a priority list for validation

        Args:
            validation_df: DataFrame with validation data

        Returns:
            Path to priority list file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        priority_file = VALIDATION_QUEUE_DIR / f"priority_list_{timestamp}.csv"

        # Filter for products that need review
        priority_df = validation_df[validation_df['needs_review'] == True].copy()

        # Select key fields for quick review
        priority_fields = [
            'id', 'name', 'institution', 'category',
            'completeness_score', 'info_url', 'validation_notes'
        ]

        priority_df = priority_df[priority_fields]

        # Save
        priority_df.to_csv(
            priority_file,
            index=False,
            encoding='utf-8-sig'
        )

        logger.info(f"Priority list created: {priority_file}")
        logger.info(f"Products requiring attention: {len(priority_df)}")

        return str(priority_file)


def main():
    """Main execution function"""
    logger.info("=" * 80)
    logger.info("Creating Validation CSV")
    logger.info("=" * 80)

    # Initialize creator
    creator = ValidationCSVCreator()

    # Load enriched data
    try:
        enriched_products = creator.load_latest_enriched_data()
    except FileNotFoundError as e:
        logger.error(str(e))
        return

    # Prepare validation data
    logger.info("Preparing validation data...")
    validation_df = creator.prepare_validation_data(enriched_products)

    # Create validation CSV
    validation_csv = creator.create_validation_csv(validation_df)

    # Create summary report
    summary_file = creator.create_validation_summary(validation_df)

    # Create priority list
    priority_file = creator.create_priority_list(validation_df)

    # Print summary
    logger.info("=" * 80)
    logger.info("Validation Files Created!")
    logger.info(f"Validation CSV: {validation_csv}")
    logger.info(f"Summary Report: {summary_file}")
    logger.info(f"Priority List: {priority_file}")
    logger.info("=" * 80)
    logger.info(f"\nTotal products: {len(validation_df)}")
    logger.info(f"Products needing review: {validation_df['needs_review'].sum()}")
    logger.info(f"Average completeness: {validation_df['completeness_score'].mean():.2f}%")
    logger.info("=" * 80)


if __name__ == "__main__":
    main()
