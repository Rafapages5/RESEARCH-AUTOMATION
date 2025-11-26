"""
Script 1: URL Extractor and Web Scraper
Extracts content from product URLs for enrichment
"""
import sys
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any
import pandas as pd
import requests
from bs4 import BeautifulSoup
from tqdm import tqdm

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent))

from config import (
    INPUT_CSV, SCRAPED_DATA_DIR, HEADERS, REQUEST_TIMEOUT,
    MAX_RETRIES, RATE_LIMIT_DELAY, LOG_FILE
)
from utils import (
    setup_logger, save_json, clean_text, validate_url,
    rate_limit, create_progress_checkpoint
)

# Setup logger
logger = setup_logger("url_extractor", LOG_FILE)


class URLExtractor:
    """Extract and scrape content from product URLs"""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(HEADERS)
        self.failed_urls = []
        self.successful_extractions = 0

    @rate_limit(RATE_LIMIT_DELAY)
    def fetch_url_content(self, url: str) -> Optional[Dict[str, Any]]:
        """
        Fetch content from a URL

        Args:
            url: URL to fetch

        Returns:
            Dictionary with extracted content or None if failed
        """
        if not validate_url(url):
            logger.warning(f"Invalid URL: {url}")
            return None

        for attempt in range(MAX_RETRIES):
            try:
                logger.info(f"Fetching: {url} (attempt {attempt + 1}/{MAX_RETRIES})")
                response = self.session.get(
                    url,
                    timeout=REQUEST_TIMEOUT,
                    allow_redirects=True
                )
                response.raise_for_status()

                # Parse HTML
                soup = BeautifulSoup(response.content, 'lxml')

                # Extract content
                content = self.extract_page_content(soup, url)
                content['url'] = url
                content['fetch_timestamp'] = datetime.now().isoformat()
                content['status_code'] = response.status_code

                logger.info(f"Successfully fetched: {url}")
                self.successful_extractions += 1
                return content

            except requests.exceptions.Timeout:
                logger.warning(f"Timeout for {url} (attempt {attempt + 1})")
                if attempt < MAX_RETRIES - 1:
                    time.sleep(RATE_LIMIT_DELAY * (attempt + 1))

            except requests.exceptions.RequestException as e:
                logger.error(f"Error fetching {url}: {str(e)}")
                if attempt < MAX_RETRIES - 1:
                    time.sleep(RATE_LIMIT_DELAY * (attempt + 1))

            except Exception as e:
                logger.error(f"Unexpected error for {url}: {str(e)}")
                break

        self.failed_urls.append(url)
        return None

    def extract_page_content(self, soup: BeautifulSoup, url: str) -> Dict[str, Any]:
        """
        Extract relevant content from parsed HTML

        Args:
            soup: BeautifulSoup object
            url: Source URL

        Returns:
            Dictionary with extracted content
        """
        content = {
            'title': '',
            'meta_description': '',
            'main_text': '',
            'tables': [],
            'lists': [],
            'links': []
        }

        try:
            # Extract title
            if soup.title:
                content['title'] = clean_text(soup.title.string)

            # Extract meta description
            meta_desc = soup.find('meta', {'name': 'description'})
            if meta_desc and meta_desc.get('content'):
                content['meta_description'] = clean_text(meta_desc['content'])

            # Remove script and style elements
            for script in soup(['script', 'style', 'nav', 'footer', 'header']):
                script.decompose()

            # Extract main text content
            main_content = soup.find('main') or soup.find('article') or soup.body
            if main_content:
                # Get all paragraph text
                paragraphs = main_content.find_all(['p', 'div', 'span'], limit=100)
                text_content = []
                for p in paragraphs:
                    text = clean_text(p.get_text())
                    if len(text) > 20:  # Only substantial text
                        text_content.append(text)

                content['main_text'] = '\n\n'.join(text_content[:50])

            # Extract tables (useful for rates, fees, etc.)
            tables = soup.find_all('table', limit=10)
            for table in tables:
                table_data = []
                rows = table.find_all('tr')
                for row in rows[:20]:  # Limit rows
                    cells = [clean_text(cell.get_text()) for cell in row.find_all(['td', 'th'])]
                    if cells:
                        table_data.append(cells)
                if table_data:
                    content['tables'].append(table_data)

            # Extract lists (useful for benefits, requirements)
            lists = soup.find_all(['ul', 'ol'], limit=15)
            for lst in lists:
                items = [clean_text(li.get_text()) for li in lst.find_all('li', limit=20)]
                items = [item for item in items if len(item) > 10]
                if items:
                    content['lists'].append(items)

            # Extract relevant links
            links = soup.find_all('a', href=True, limit=30)
            for link in links:
                href = link['href']
                text = clean_text(link.get_text())
                if text and len(text) > 5:
                    if any(keyword in text.lower() for keyword in
                           ['solicita', 'aplica', 'términos', 'condiciones',
                            'requisitos', 'beneficios', 'tasa', 'anualidad']):
                        content['links'].append({
                            'text': text,
                            'href': href
                        })

        except Exception as e:
            logger.error(f"Error extracting content from {url}: {str(e)}")

        return content

    def process_products(self, products_df: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Process all products and extract URL content

        Args:
            products_df: DataFrame with product data

        Returns:
            List of extracted content dictionaries
        """
        results = []

        # Get products with URLs
        products_with_urls = products_df[
            products_df['info_url'].notna() &
            (products_df['info_url'] != '')
        ].copy()

        logger.info(f"Processing {len(products_with_urls)} products with URLs")

        for idx, row in tqdm(products_with_urls.iterrows(),
                            total=len(products_with_urls),
                            desc="Extracting URL content"):
            product_id = row['id']
            product_name = row['name']
            info_url = row['info_url']

            logger.info(f"Processing: {product_name} (ID: {product_id})")

            # Extract content from info_url
            content = self.fetch_url_content(info_url)

            if content:
                result = {
                    'product_id': product_id,
                    'product_name': product_name,
                    'institution': row.get('institution', ''),
                    'category': row.get('category', ''),
                    'info_url': info_url,
                    'apply_url': row.get('apply_url', ''),
                    'extracted_content': content,
                    'extraction_success': True
                }
            else:
                result = {
                    'product_id': product_id,
                    'product_name': product_name,
                    'institution': row.get('institution', ''),
                    'category': row.get('category', ''),
                    'info_url': info_url,
                    'apply_url': row.get('apply_url', ''),
                    'extracted_content': None,
                    'extraction_success': False,
                    'error': 'Failed to extract content'
                }

            results.append(result)

            # Save checkpoint every 10 products
            if len(results) % 10 == 0:
                checkpoint_file = SCRAPED_DATA_DIR / f"checkpoint_{len(results)}.json"
                save_json(results, checkpoint_file)
                logger.info(f"Checkpoint saved: {len(results)} products processed")

        return results

    def save_results(self, results: List[Dict[str, Any]]) -> None:
        """
        Save extraction results

        Args:
            results: List of extraction results
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Save complete results as JSON
        output_file = SCRAPED_DATA_DIR / f"scraped_data_{timestamp}.json"
        save_json(results, output_file)
        logger.info(f"Results saved to: {output_file}")

        # Save summary CSV
        summary_data = []
        for result in results:
            summary_data.append({
                'product_id': result['product_id'],
                'product_name': result['product_name'],
                'institution': result['institution'],
                'category': result['category'],
                'extraction_success': result['extraction_success'],
                'info_url': result['info_url'],
                'content_length': len(str(result.get('extracted_content', '')))
            })

        summary_df = pd.DataFrame(summary_data)
        summary_file = SCRAPED_DATA_DIR / f"extraction_summary_{timestamp}.csv"
        summary_df.to_csv(summary_file, index=False, encoding='utf-8-sig')
        logger.info(f"Summary saved to: {summary_file}")

        # Save failed URLs
        if self.failed_urls:
            failed_file = SCRAPED_DATA_DIR / f"failed_urls_{timestamp}.txt"
            with open(failed_file, 'w', encoding='utf-8') as f:
                f.write('\n'.join(self.failed_urls))
            logger.info(f"Failed URLs saved to: {failed_file}")


def main():
    """Main execution function"""
    logger.info("=" * 80)
    logger.info("Starting URL Extraction Process")
    logger.info("=" * 80)

    # Load products CSV
    logger.info(f"Loading products from: {INPUT_CSV}")
    try:
        df = pd.read_csv(INPUT_CSV)
        logger.info(f"Loaded {len(df)} products")
    except Exception as e:
        logger.error(f"Error loading CSV: {str(e)}")
        return

    # Initialize extractor
    extractor = URLExtractor()

    # Process products
    start_time = time.time()
    results = extractor.process_products(df)
    elapsed_time = time.time() - start_time

    # Save results
    extractor.save_results(results)

    # Print summary
    logger.info("=" * 80)
    logger.info("Extraction Complete!")
    logger.info(f"Total products processed: {len(results)}")
    logger.info(f"Successful extractions: {extractor.successful_extractions}")
    logger.info(f"Failed extractions: {len(extractor.failed_urls)}")
    logger.info(f"Time elapsed: {elapsed_time:.2f} seconds")
    logger.info("=" * 80)


if __name__ == "__main__":
    main()
