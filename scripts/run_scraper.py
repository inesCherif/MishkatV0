import os
import sys
import yaml
import logging
import logging.config

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from scraper.collection_scraper import scrape_collection

def setup_logging(log_dir):
    os.makedirs(log_dir, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(os.path.join(log_dir, 'scraper.log')),
            logging.StreamHandler()
        ]
    )

def main():
    # Load config
    config_path = os.path.join(os.path.dirname(__file__), '..', 'configs', 'sunnah_scraper.yaml')
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)

    setup_logging(os.path.join(os.path.dirname(__file__), '..', 'logs'))
    logger = logging.getLogger(__name__)
    
    logger.info("Starting Scraper...")
    
    collections = config['collections']
    
    for collection in collections:
        scrape_collection(collection, config)
        
    logger.info("Scraping completed.")

if __name__ == "__main__":
    main()
