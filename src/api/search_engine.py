import json
import time
import re
import logging
from typing import List, Set, Dict
from pathlib import Path
from .models import HadithResult, SearchResponse

logger = logging.getLogger(__name__)

class SearchEngine:
    def __init__(self, data_dir: str):
        self.data_dir = Path(data_dir)
        self.index_path = self.data_dir / "index" / "inverted_index.json"
        self.hadiths_path = self.data_dir / "json" / "all_hadiths.json"
        
        self.inverted_index: Dict[str, List[str]] = {}
        self.hadiths_data: Dict[str, dict] = {}
        
        self._load_data()

    def _load_data(self):
        """Loads the inverted index and hadith data into memory."""
        logger.info("Loading search index and data...")
        start_time = time.time()
        
        try:
            with open(self.index_path, 'r', encoding='utf-8') as f:
                self.inverted_index = json.load(f)
            
            with open(self.hadiths_path, 'r', encoding='utf-8') as f:
                hadiths_list = json.load(f)
                # Convert list to dict for O(1) lookup by ID
                self.hadiths_data = {h['id']: h for h in hadiths_list}
                
            elapsed = time.time() - start_time
            logger.info(f"Data loaded in {elapsed:.2f}s. Index size: {len(self.inverted_index)} terms. Hadiths: {len(self.hadiths_data)}")
            
        except FileNotFoundError as e:
            logger.error(f"Failed to load data: {e}")
            raise RuntimeError(f"Could not load search data from {self.data_dir}")

    def _tokenize(self, text: str) -> List[str]:
        """Simple tokenization: lowercase and split by non-alphanumeric."""
        # This should match the tokenization used in the indexer
        text = text.lower()
        return re.findall(r'\b\w+\b', text)

    def search(self, query: str, limit: int = 20) -> SearchResponse:
        start_time = time.time()
        tokens = self._tokenize(query)
        
        if not tokens:
            return SearchResponse(
                query=query,
                total_results=0,
                time_taken_ms=0.0,
                results=[]
            )

        # Retrieve sets of hadith IDs for each token
        result_sets: List[Set[str]] = []
        for token in tokens:
            if token in self.inverted_index:
                result_sets.append(set(self.inverted_index[token]))
            else:
                # If any token is not in index, AND search fails immediately
                result_sets.append(set())
                break
        
        # Intersection (AND search)
        if not result_sets:
             common_ids = set()
        else:
            common_ids = set.intersection(*result_sets)
        
        results = []
        for hid in list(common_ids)[:limit]:
            if hid in self.hadiths_data:
                h_data = self.hadiths_data[hid]
                results.append(HadithResult(**h_data))
        
        elapsed_ms = (time.time() - start_time) * 1000
        
        return SearchResponse(
            query=query,
            total_results=len(common_ids),
            time_taken_ms=elapsed_ms,
            results=results
        )
