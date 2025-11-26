"""
Script 2: AI-Powered Product Enricher for Supabase
Uses Claude API to enrich product data with structured information
Optimized for Supabase database structure
"""
import sys
import json
import time
import re
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any
import pandas as pd
from tqdm import tqdm
from anthropic import Anthropic

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent))

from config import (
    INPUT_CSV, SCRAPED_DATA_DIR, ENRICHED_DATA_DIR,
    ANTHROPIC_API_KEY, CLAUDE_MODEL, CLAUDE_MAX_TOKENS,
    CLAUDE_TEMPERATURE, LOG_FILE
)
from utils import (
    setup_logger, save_json, load_json,
    extract_numeric_value, generate_badges,
    build_meta_data_json
)

# Setup logger
logger = setup_logger("ai_enricher_supabase", LOG_FILE)


class SupabaseProductEnricher:
    """Enrich product data using Claude AI for Supabase structure"""

    def __init__(self):
        if not ANTHROPIC_API_KEY:
            raise ValueError("ANTHROPIC_API_KEY not found. Please set it in .env file")

        self.client = Anthropic(api_key=ANTHROPIC_API_KEY)
        self.enriched_count = 0
        self.failed_count = 0

    def create_enrichment_prompt(
        self,
        product: Dict[str, Any],
        scraped_content: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Create enrichment prompt for Claude optimized for Supabase structure

        Args:
            product: Product data from CSV
            scraped_content: Scraped web content

        Returns:
            Formatted prompt string
        """
        category = product.get('category', 'N/A')

        prompt = f"""Eres un experto en productos financieros mexicanos trabajando para Raisket.

Tu tarea es analizar y enriquecer la información del siguiente producto financiero con datos precisos.

INFORMACIÓN ACTUAL DEL PRODUCTO:
- Nombre: {product.get('name', 'N/A')}
- Institución: {product.get('institution', 'N/A')}
- Categoría: {category}
- Descripción actual: {product.get('description', 'N/A')}
- URL de información: {product.get('info_url', 'N/A')}
"""

        if scraped_content and scraped_content.get('extracted_content'):
            content = scraped_content['extracted_content']

            prompt += f"""
CONTENIDO EXTRAÍDO DEL SITIO WEB:

Título: {content.get('title', 'N/A')}
Meta descripción: {content.get('meta_description', 'N/A')}

Contenido principal:
{content.get('main_text', 'N/A')[:3000]}
"""

            # Add lists (benefits, requirements)
            if content.get('lists'):
                prompt += "\n\nListas encontradas:\n"
                for i, lst in enumerate(content['lists'][:3], 1):
                    prompt += f"\nLista {i}:\n"
                    prompt += "\n".join(f"- {item}" for item in lst[:10])

            # Add tables (rates, fees)
            if content.get('tables'):
                prompt += "\n\nTablas encontradas:\n"
                for i, table in enumerate(content['tables'][:2], 1):
                    prompt += f"\nTabla {i}:\n"
                    for row in table[:5]:
                        prompt += " | ".join(str(cell) for cell in row) + "\n"

        # Customize based on category
        if category == 'credit_card':
            rate_label_examples = '"CAT Promedio", "Tasa de Interés", "CAT sin IVA"'
        elif category == 'personal_loan':
            rate_label_examples = '"Tasa de Interés", "CAT Promedio", "Tasa Anual"'
        elif category == 'investment':
            rate_label_examples = '"GAT Real", "GAT Nominal", "Rendimiento"'
        else:
            rate_label_examples = '"Tasa Principal", "CAT", "Rendimiento"'

        prompt += f"""

CAMPOS A ENRIQUECER (formato JSON):

1. main_rate_label: Etiqueta de la tasa principal (ejemplos: {rate_label_examples})
2. main_rate_value: Valor de la tasa como texto (ej: "23.75% sin IVA", "Variable desde 18%", "11.25%")
3. main_rate_numeric: Valor numérico de la tasa (ej: 23.75, 18.0, 11.25)

4. benefits: Array de strings con 3-8 beneficios principales
   Ejemplo: ["Cashback 6% en farmacias", "Sin anualidad", "CVV dinámico"]

5. annual_fee: Anualidad (ej: "$0", "$500", "Gratis primer año")
6. cashback_percentage: Porcentaje de cashback (ej: "1.5%", "Hasta 6%", "No aplica")
7. min_income: Ingreso mínimo (ej: "$8,000 MXN", "No especificado")
8. credit_limit_max: Límite máximo (ej: "$100,000 MXN", "Según análisis")
9. gat_real: GAT real para inversiones (ej: "11.25%", null si no aplica)
10. gat_nominal: GAT nominal (ej: "11.50%", null si no aplica)
11. min_amount: Monto mínimo de inversión o crédito (ej: "$100 MXN", null)
12. interest_rate: Tasa de interés detallada (ej: "23.75% sin IVA mensual")
13. rewards_program: Programa de recompensas (descripción breve)
14. eligibility_requirements: Array de requisitos de elegibilidad
15. application_process: Descripción del proceso de aplicación
16. approval_time: Tiempo de aprobación (ej: "24-48 horas", "Inmediato")
17. hidden_fees: Array de comisiones adicionales
18. promotions: Promociones actuales (descripción)
19. terms_url: URL de términos y condiciones

IMPORTANTE:
- Sé preciso con números y porcentajes
- Si no encuentras un dato, usa "No especificado" o null
- Para main_rate_numeric usa solo el número (sin símbolos)
- Para arrays, proporciona entre 3-8 elementos
- Usa formato de moneda mexicano (MXN)

RESPONDE ÚNICAMENTE CON UN OBJETO JSON VÁLIDO (sin markdown, sin explicaciones):

{{
  "main_rate_label": "...",
  "main_rate_value": "...",
  "main_rate_numeric": 0.0,
  "benefits": ["...", "..."],
  "annual_fee": "...",
  "cashback_percentage": "...",
  "min_income": "...",
  "credit_limit_max": "...",
  "gat_real": "...",
  "gat_nominal": "...",
  "min_amount": "...",
  "interest_rate": "...",
  "rewards_program": "...",
  "eligibility_requirements": ["...", "..."],
  "application_process": "...",
  "approval_time": "...",
  "hidden_fees": ["...", "..."],
  "promotions": "...",
  "terms_url": "..."
}}
"""

        return prompt

    def enrich_product(
        self,
        product: Dict[str, Any],
        scraped_content: Optional[Dict[str, Any]] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Enrich a single product using Claude AI

        Args:
            product: Product data
            scraped_content: Scraped web content

        Returns:
            Enriched product data or None if failed
        """
        try:
            logger.info(f"Enriching: {product.get('name')} (ID: {product.get('id')})")

            # Create prompt
            prompt = self.create_enrichment_prompt(product, scraped_content)

            # Call Claude API
            message = self.client.messages.create(
                model=CLAUDE_MODEL,
                max_tokens=CLAUDE_MAX_TOKENS,
                temperature=CLAUDE_TEMPERATURE,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            response_text = message.content[0].text.strip()

            # MOCK RESPONSE for testing (commented out - using real API)
            # response_text = self._generate_mock_response(product)

            # Parse JSON response
            if response_text.startswith('```'):
                response_text = response_text.split('```')[1]
                if response_text.startswith('json'):
                    response_text = response_text[4:]
                response_text = response_text.strip()

            enriched_data = json.loads(response_text)

            # Map to Supabase structure
            enriched_product = self._map_to_supabase_structure(product, enriched_data)

            logger.info(f"Successfully enriched: {product.get('name')}")
            self.enriched_count += 1

            return enriched_product

        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing error for {product.get('name')}: {str(e)}")
            self.failed_count += 1
            return None

        except Exception as e:
            logger.error(f"Error enriching {product.get('name')}: {str(e)}")
            self.failed_count += 1
            return None

    def _generate_mock_response(self, product: Dict[str, Any]) -> str:
        """Generate mock response for testing (remove when using real API)"""
        category = product.get('category', 'credit_card')

        mock = {
            "main_rate_label": "CAT Promedio" if category == 'credit_card' else "GAT Real",
            "main_rate_value": "25.5% sin IVA",
            "main_rate_numeric": 25.5,
            "benefits": [
                "Sin anualidad el primer año",
                "Cashback de hasta 3%",
                "Seguro de viaje incluido"
            ],
            "annual_fee": "$0 primer año, después $500",
            "cashback_percentage": "Hasta 3%",
            "min_income": "$15,000 MXN",
            "credit_limit_max": "$100,000 MXN",
            "gat_real": None,
            "gat_nominal": None,
            "min_amount": "$5,000 MXN",
            "interest_rate": "25.5% sin IVA mensual",
            "rewards_program": "Programa de puntos canjeables por productos",
            "eligibility_requirements": [
                "Ser mayor de 18 años",
                "Tener un ingreso comprobable",
                "Contar con un buen historial crediticio"
            ],
            "application_process": "Solicitud en línea con respuesta en 48 horas",
            "approval_time": "24-48 horas",
            "hidden_fees": [
                "Comisión por disposición de efectivo: $50",
                "Comisión por pago tardío: $300"
            ],
            "promotions": "3 meses sin intereses en compras mayores a $5,000",
            "terms_url": product.get('info_url', '')
        }

        return json.dumps(mock, ensure_ascii=False)

    def _map_to_supabase_structure(
        self,
        original_product: Dict[str, Any],
        enriched_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Map enriched data to Supabase structure

        Args:
            original_product: Original product from CSV
            enriched_data: Data from Claude API

        Returns:
            Product in Supabase format
        """
        # Start with original product (preserves all existing fields)
        product = original_product.copy()

        # Map main rate fields
        product['main_rate_label'] = enriched_data.get('main_rate_label', '')
        product['main_rate_value'] = enriched_data.get('main_rate_value', '')
        product['main_rate_numeric'] = enriched_data.get('main_rate_numeric', 0.0)

        # Map benefits (convert to JSON array)
        benefits = enriched_data.get('benefits', [])
        if isinstance(benefits, list):
            product['benefits'] = json.dumps(benefits, ensure_ascii=False)
        else:
            product['benefits'] = '[]'

        # Generate badges automatically
        badges = generate_badges(enriched_data, original_product.get('category'))
        product['badges'] = json.dumps(badges, ensure_ascii=False)

        # Build meta_data JSON
        meta_data = build_meta_data_json(enriched_data)
        product['meta_data'] = json.dumps(meta_data, ensure_ascii=False)

        # Update description if empty
        if not product.get('description') or product['description'] == 'N/A':
            if enriched_data.get('rewards_program'):
                product['description'] = enriched_data['rewards_program']

        return product

    def process_products(
        self,
        products_df: pd.DataFrame,
        scraped_data: Optional[List[Dict[str, Any]]] = None
    ) -> List[Dict[str, Any]]:
        """
        Process all products and enrich them

        Args:
            products_df: DataFrame with product data
            scraped_data: List of scraped content dictionaries

        Returns:
            List of enriched products
        """
        # Create lookup dictionary for scraped data
        scraped_lookup = {}
        if scraped_data:
            for item in scraped_data:
                scraped_lookup[item['product_id']] = item

        enriched_products = []

        logger.info(f"Processing {len(products_df)} products for enrichment")

        for idx, row in tqdm(products_df.iterrows(),
                            total=len(products_df),
                            desc="Enriching products"):

            product = row.to_dict()
            product_id = product['id']

            # Get scraped content if available
            scraped_content = scraped_lookup.get(product_id)

            # Enrich product
            enriched = self.enrich_product(product, scraped_content)

            if enriched:
                enriched_products.append(enriched)
            else:
                # Keep original if enrichment failed
                product['enrichment_failed'] = True
                enriched_products.append(product)

            # Rate limiting - Claude has rate limits
            time.sleep(1)  # Wait 1 second between requests

            # Save checkpoint every 5 products
            if len(enriched_products) % 5 == 0:
                checkpoint_file = ENRICHED_DATA_DIR / f"checkpoint_{len(enriched_products)}.json"
                save_json(enriched_products, checkpoint_file)
                logger.info(f"Checkpoint saved: {len(enriched_products)} products enriched")

        return enriched_products

    def save_results(self, enriched_products: List[Dict[str, Any]]) -> str:
        """
        Save enriched products in Supabase-ready format

        Args:
            enriched_products: List of enriched products

        Returns:
            Path to saved file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Save as JSON
        json_file = ENRICHED_DATA_DIR / f"enriched_supabase_{timestamp}.json"
        save_json(enriched_products, json_file)
        logger.info(f"JSON saved to: {json_file}")

        # Save as CSV for Supabase import
        csv_file = ENRICHED_DATA_DIR / f"enriched_supabase_{timestamp}.csv"
        df = pd.DataFrame(enriched_products)

        # Ensure all required columns exist
        required_columns = [
            'id', 'name', 'slug', 'institution', 'institution_logo',
            'category', 'main_rate_label', 'main_rate_value', 'main_rate_numeric',
            'description', 'benefits', 'apply_url', 'info_url', 'meta_data',
            'badges', 'is_featured', 'is_promoted', 'rating', 'review_count',
            'is_active', 'sort_order', 'created_at', 'updated_at', 'target_audience'
        ]

        for col in required_columns:
            if col not in df.columns:
                df[col] = None

        # Reorder columns to match Supabase
        df = df[required_columns]

        df.to_csv(csv_file, index=False, encoding='utf-8-sig')
        logger.info(f"CSV saved to: {csv_file}")

        return str(csv_file)


def main():
    """Main execution function"""
    logger.info("=" * 80)
    logger.info("Starting Supabase AI Enrichment Process")
    logger.info("=" * 80)

    # Load products CSV
    logger.info(f"Loading products from: {INPUT_CSV}")
    try:
        df = pd.read_csv(INPUT_CSV)
        logger.info(f"Loaded {len(df)} products")
    except Exception as e:
        logger.error(f"Error loading CSV: {str(e)}")
        return

    # Load scraped data if available
    scraped_data = None
    scraped_files = list(SCRAPED_DATA_DIR.glob("scraped_data_*.json"))
    if scraped_files:
        latest_scraped = max(scraped_files, key=lambda p: p.stat().st_mtime)
        logger.info(f"Loading scraped data from: {latest_scraped}")
        scraped_data = load_json(latest_scraped)
        logger.info(f"Loaded scraped data for {len(scraped_data)} products")
    else:
        logger.warning("No scraped data found. Will enrich based on CSV data only.")

    # Initialize enricher
    enricher = SupabaseProductEnricher()

    # Process products
    start_time = time.time()
    enriched_products = enricher.process_products(df, scraped_data)
    elapsed_time = time.time() - start_time

    # Save results
    output_file = enricher.save_results(enriched_products)

    # Print summary
    logger.info("=" * 80)
    logger.info("Enrichment Complete!")
    logger.info(f"Total products processed: {len(enriched_products)}")
    logger.info(f"Successfully enriched: {enricher.enriched_count}")
    logger.info(f"Failed enrichments: {enricher.failed_count}")
    logger.info(f"Time elapsed: {elapsed_time:.2f} seconds")
    logger.info(f"Output saved to: {output_file}")
    logger.info("=" * 80)


if __name__ == "__main__":
    main()
