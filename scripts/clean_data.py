import os
import sys
import logging
import glob
from concurrent.futures import ProcessPoolExecutor, as_completed
from multiprocessing import cpu_count

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from processor.hadith_parser import parse_hadith
from processor.arabic_cleaner import clean_arabic

def setup_logging(log_dir):
    os.makedirs(log_dir, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(os.path.join(log_dir, 'cleaning.log')),
            logging.StreamHandler()
        ]
    )

logger = logging.getLogger(__name__)

def process_file(file_path: str, output_dir: str):
    """
    Processes a single HTML file: parses hadiths, cleans Arabic, saves to text.
    """
    try:
        collection = os.path.basename(os.path.dirname(file_path))
        
        with open(file_path, 'r', encoding='utf-8') as f:
            html_content = f.read()
            
        hadiths = parse_hadith(html_content, collection)
        
        if not hadiths:
            # logger.warning(f"No hadiths found in {file_path}")
            return 0
            
        count = 0
        for hadith in hadiths:
            # Clean Arabic
            cleaned_arabic = clean_arabic(hadith['arabic'])
            
            # Create a unique ID for the file
            # Use collection and number. 
            # Note: Number might contain spaces or colons, sanitize it.
            safe_number = hadith['number'].replace(':', '_').replace(' ', '_').replace('/', '_')
            
            # If multiple hadiths have same number (duplicates or parts), we might overwrite.
            # But usually Sunnah.com references are unique enough or we can append a hash/counter if needed.
            # For now, let's assume uniqueness or overwrite is acceptable for same reference.
            # Actually, let's append a short hash of content to avoid collisions if multiple hadiths share same number in same file?
            # But requirement says data/clean/{collection}_{id}.txt
            
            filename = f"{collection}_{safe_number}.txt"
            output_path = os.path.join(output_dir, filename)
            
            # Content format:
            # Collection: ...
            # Number: ...
            # Arabic: ...
            # English: ...
            
            content = f"Collection: {hadith['collection']}\n"
            content += f"Number: {hadith['number']}\n"
            content += f"Arabic: {cleaned_arabic}\n"
            content += f"English: {hadith['english']}\n"
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            count += 1
            
        return count

    except Exception as e:
        logger.error(f"Error processing {file_path}: {e}")
        return 0

def main():
    setup_logging(os.path.join(os.path.dirname(__file__), '..', 'logs'))
    logger.info("Starting Data Cleaning...")
    
    raw_dir = os.path.join(os.path.dirname(__file__), '..', 'data', 'raw')
    clean_dir = os.path.join(os.path.dirname(__file__), '..', 'data', 'clean')
    os.makedirs(clean_dir, exist_ok=True)
    
    # Find all HTML files
    # glob pattern: data/raw/*/*.html
    files = glob.glob(os.path.join(raw_dir, '*', '*.html'))
    logger.info(f"Found {len(files)} files to process.")
    
    total_hadiths = 0
    
    # Use ProcessPoolExecutor for CPU-bound task (parsing and cleaning)
    # Leave some CPUs free
    max_workers = max(1, cpu_count() - 1)
    
    with ProcessPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(process_file, file, clean_dir): file for file in files}
        
        for i, future in enumerate(as_completed(futures)):
            file = futures[future]
            try:
                count = future.result()
                total_hadiths += count
                if i % 100 == 0:
                    logger.info(f"Processed {i+1}/{len(files)} files. Total hadiths: {total_hadiths}")
            except Exception as e:
                logger.error(f"Failed to process {file}: {e}")
                
    logger.info(f"Data Cleaning completed. Total hadiths extracted: {total_hadiths}")

if __name__ == "__main__":
    main()
