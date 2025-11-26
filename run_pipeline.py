"""
Master Pipeline Script
Ejecuta el pipeline completo de enriquecimiento de productos
"""
import sys
import time
from pathlib import Path
from datetime import datetime

# Add scripts directory to path
sys.path.append(str(Path(__file__).parent / "scripts"))

from scripts.config import LOG_FILE, validate_config
from scripts.utils import setup_logger

# Setup logger
logger = setup_logger("pipeline", LOG_FILE)


def print_banner(text: str):
    """Print formatted banner"""
    print("\n" + "=" * 80)
    print(f"  {text}")
    print("=" * 80 + "\n")


def run_step(step_number: int, step_name: str, script_path: Path) -> bool:
    """
    Run a pipeline step

    Args:
        step_number: Step number
        step_name: Step description
        script_path: Path to script

    Returns:
        True if successful, False otherwise
    """
    print_banner(f"PASO {step_number}: {step_name}")

    if not script_path.exists():
        logger.error(f"Script not found: {script_path}")
        return False

    # Import and run the script
    try:
        # Add script directory to path
        sys.path.insert(0, str(script_path.parent))

        # Import the module
        module_name = script_path.stem
        import importlib.util
        spec = importlib.util.spec_from_file_location(module_name, script_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        # Execute main function
        logger.info(f"Executing {step_name}...")
        start_time = time.time()

        module.main()

        elapsed = time.time() - start_time
        logger.info(f"Step completed in {elapsed:.2f} seconds")

        return True

    except Exception as e:
        logger.error(f"Error executing {step_name}: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return False


def main():
    """Execute complete pipeline"""
    print_banner("RAISKET FINANCIAL PRODUCTS ENRICHMENT PIPELINE")

    logger.info("Pipeline started")
    logger.info(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # Validate configuration
    print("\n[CHECK] Validating configuration...")
    config_errors = validate_config()

    if config_errors:
        print("\n[SYMBOL] Configuration errors found:")
        for error in config_errors:
            print(f"   - {error}")
        print("\nPlease fix configuration issues before running the pipeline.")
        print("Check your .env file and ensure all required fields are set.\n")
        return

    print("[SYMBOL] Configuration valid!\n")

    # Define pipeline steps
    scripts_dir = Path(__file__).parent / "scripts"
    steps = [
        {
            'number': 1,
            'name': 'URL Extraction & Web Scraping',
            'script': scripts_dir / '01_url_extractor.py',
            'description': 'Extracts content from product URLs'
        },
        {
            'number': 2,
            'name': 'AI-Powered Enrichment (Supabase)',
            'script': scripts_dir / '02_ai_enricher_supabase.py',
            'description': 'Enriches products using Claude API (Supabase format)'
        },
        {
            'number': 3,
            'name': 'Validation CSV Creation',
            'script': scripts_dir / '03_create_validation_csv.py',
            'description': 'Creates CSV files for manual validation'
        }
    ]

    # Confirm execution
    print("[CHECK] Pipeline Steps:")
    for step in steps:
        print(f"   {step['number']}. {step['name']}")
        print(f"      {step['description']}")

    print("\n[WARNING]:")
    print("   - Step 2 will consume Claude API credits (~$0.70-$1.40 for 142 products)")
    print("   - The complete pipeline may take 30-60 minutes depending on rate limits")
    print("   - Ensure stable internet connection")

    response = input("\nDesea continuar? (yes/no): ").strip().lower()

    if response not in ['yes', 'y', 'si']:
        print("\n[INFO] Pipeline cancelled by user")
        return

    # Execute pipeline
    pipeline_start = time.time()
    failed_steps = []

    for step in steps:
        success = run_step(
            step['number'],
            step['name'],
            step['script']
        )

        if not success:
            failed_steps.append(step['name'])
            print(f"\n[ICON]️  Step {step['number']} failed. Check logs for details.")

            response = input("Continue with next step? (yes/no): ").strip().lower()
            if response not in ['yes', 'y', 'si', 'sí']:
                print("\n[SYMBOL] Pipeline stopped by user")
                break

        # Small delay between steps
        time.sleep(2)

    # Pipeline summary
    pipeline_elapsed = time.time() - pipeline_start

    print_banner("PIPELINE SUMMARY")

    print(f"[TIME]  Total time: {pipeline_elapsed:.2f} seconds ({pipeline_elapsed/60:.2f} minutes)")
    print(f"[SYMBOL] Successful steps: {len(steps) - len(failed_steps)}/{len(steps)}")

    if failed_steps:
        print(f"[SYMBOL] Failed steps: {len(failed_steps)}")
        for step_name in failed_steps:
            print(f"   - {step_name}")
    else:
        print("\n[CHECK] All steps completed successfully!")

    print("\n[CHECK] Output files location:")
    print("   - Scraped data: output/scraped_data/")
    print("   - Enriched data: output/enriched_data/")
    print("   - Validation CSVs: output/validation_queue/")

    print("\n[CHECK] Next steps:")
    print("   1. Review validation CSV in output/validation_queue/")
    print("   2. Open with Excel or Google Sheets")
    print("   3. Validate and correct product information")
    print("   4. Mark validated = TRUE when complete")

    print("\n" + "=" * 80 + "\n")

    logger.info("Pipeline finished")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[ICON]️  Pipeline interrupted by user (Ctrl+C)")
        logger.warning("Pipeline interrupted by user")
    except Exception as e:
        print(f"\n\n[SYMBOL] Unexpected error: {str(e)}")
        logger.error(f"Unexpected error: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
