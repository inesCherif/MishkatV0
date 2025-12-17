import os
import json
import time
import logging
import multiprocessing
from functools import partial
import sys

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.indexer.index_builder import build_partial_index, merge_indices

# Setup logging
log_dir = os.path.join(os.path.dirname(__file__), '..', 'logs')
os.makedirs(log_dir, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(log_dir, 'indexing.log')),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def chunk_data(data, num_chunks):
    """Yield successive n-sized chunks from data."""
    chunk_size = len(data) // num_chunks + 1
    for i in range(0, len(data), chunk_size):
        yield data[i:i + chunk_size]

def main():
    start_time = time.time()
    logger.info("Starting Indexing Process...")

    # Paths
    base_dir = os.path.dirname(os.path.dirname(__file__))
    input_file = os.path.join(base_dir, 'data', 'json', 'all_hadiths.json')
    output_dir = os.path.join(base_dir, 'data', 'index')
    output_file = os.path.join(output_dir, 'inverted_index.json')
    
    os.makedirs(output_dir, exist_ok=True)

    # 1. Load Data
    logger.info(f"Loading data from {input_file}...")
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            all_hadiths = json.load(f)
    except FileNotFoundError:
        logger.error(f"Input file not found: {input_file}")
        return
    
    total_hadiths = len(all_hadiths)
    logger.info(f"Loaded {total_hadiths} hadiths.")

    # 2. Multiprocessing Setup
    num_processes = multiprocessing.cpu_count()
    logger.info(f"Using {num_processes} processes.")
    
    chunks = list(chunk_data(all_hadiths, num_processes))
    
    # 3. Build Partial Indices
    logger.info("Building partial indices...")
    with multiprocessing.Pool(processes=num_processes) as pool:
        partial_indices = pool.map(build_partial_index, chunks)
        
    # 4. Merge Indices
    logger.info("Merging indices...")
    global_index = merge_indices(partial_indices)
    
    # 5. Save Index
    logger.info(f"Saving index to {output_file}...")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(global_index, f, ensure_ascii=False) # No indent to save space
        
    # 6. Statistics
    total_words = len(global_index)
    
    # Calculate average words per hadith (approximate, based on index entries)
    # This is a bit complex to get exactly from the inverted index without re-traversing.
    # A simpler metric for "average words per hadith" might be total tokens / total hadiths.
    # But we only have unique words per hadith in the index.
    # Let's count total postings (sum of list lengths) as "total unique word occurrences".
    total_postings = sum(len(ids) for ids in global_index.values())
    avg_unique_words = total_postings / total_hadiths if total_hadiths > 0 else 0
    
    logger.info("Indexing Completed Successfully.")
    logger.info(f"Total unique words in index: {total_words}")
    logger.info(f"Total postings (word-hadith pairs): {total_postings}")
    logger.info(f"Average unique words per hadith: {avg_unique_words:.2f}")
    logger.info(f"Time taken: {time.time() - start_time:.2f} seconds")

if __name__ == "__main__":
    multiprocessing.freeze_support() # For Windows support
    main()
