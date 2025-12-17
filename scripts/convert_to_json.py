import os
import sys
import json
import glob
import logging
from concurrent.futures import ProcessPoolExecutor, as_completed
from multiprocessing import cpu_count

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from processor.json_builder import build_json_from_text

def setup_logging(log_dir):
    os.makedirs(log_dir, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(os.path.join(log_dir, 'json_conversion.log')),
            logging.StreamHandler()
        ]
    )

logger = logging.getLogger(__name__)

def process_file(file_path: str, output_dir: str):
    """
    Converts a single text file to JSON and saves it.
    Returns the JSON object.
    """
    try:
        data = build_json_from_text(file_path)
        if data:
            filename = os.path.basename(file_path).replace('.txt', '.json')
            output_path = os.path.join(output_dir, filename)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
                
            return data
    except Exception as e:
        logger.error(f"Error processing {file_path}: {e}")
    return None

def main():
    setup_logging(os.path.join(os.path.dirname(__file__), '..', 'logs'))
    logger.info("Starting JSON Conversion...")
    
    clean_dir = os.path.join(os.path.dirname(__file__), '..', 'data', 'clean')
    json_dir = os.path.join(os.path.dirname(__file__), '..', 'data', 'json')
    os.makedirs(json_dir, exist_ok=True)
    
    files = glob.glob(os.path.join(clean_dir, '*.txt'))
    logger.info(f"Found {len(files)} files to convert.")
    
    all_hadiths = []
    
    # Use ProcessPoolExecutor
    max_workers = max(1, cpu_count() - 1)
    
    with ProcessPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(process_file, file, json_dir): file for file in files}
        
        for i, future in enumerate(as_completed(futures)):
            result = future.result()
            if result:
                all_hadiths.append(result)
            
            if i % 1000 == 0:
                logger.info(f"Processed {i+1}/{len(files)} files.")
                
    logger.info(f"Conversion completed. Total hadiths: {len(all_hadiths)}")
    
    # Save aggregated file
    aggregated_path = os.path.join(json_dir, 'all_hadiths.json')
    logger.info(f"Saving aggregated file to {aggregated_path}...")
    with open(aggregated_path, 'w', encoding='utf-8') as f:
        json.dump(all_hadiths, f, ensure_ascii=False, indent=2)
        
    logger.info("Done.")

if __name__ == "__main__":
    main()
