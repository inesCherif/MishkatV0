import json
import re
import time
from pathlib import Path
from typing import List, Dict, Set, Optional

class SearchEngine:
    def __init__(self, data_dir: str):
        self.data_dir = Path(data_dir)
        self.index_path = self.data_dir / "index" / "inverted_index.json"
        self.hadiths_path = self.data_dir / "json" / "all_hadiths.json"
        
        self.inverted_index: Dict[str, List[str]] = {}
        self.hadiths_data: Dict[str, dict] = {}
        
        self._load_data()

    def _load_data(self):
        """Loads the inverted index and hadith data."""
        print("Loading search data...")
        start = time.time()
        try:
            with open(self.index_path, 'r', encoding='utf-8') as f:
                self.inverted_index = json.load(f)
            
            with open(self.hadiths_path, 'r', encoding='utf-8') as f:
                hadiths_list = json.load(f)
                self.hadiths_data = {h['id']: h for h in hadiths_list}
                
            print(f"Data loaded in {time.time() - start:.2f}s")
        except FileNotFoundError:
            print("Error: Data files not found. Please run indexing first.")
            self.inverted_index = {}
            self.hadiths_data = {}

    def _tokenize(self, text: str) -> List[str]:
        """Tokenizes text: lowercase and split by non-alphanumeric."""
        return re.findall(r'\b\w+\b', text.lower())

    def search(self, query: str, mode: str = 'AND', limit: int = 20) -> Dict:
        """
        Searches for the query in the hadith collection.
        mode: 'AND' (all terms must match) or 'OR' (any term matches)
        """
        start_time = time.time()
        tokens = self._tokenize(query)
        
        if not tokens:
            return {'results': [], 'total': 0, 'time': 0}

        result_sets: List[Set[str]] = []
        for token in tokens:
            if token in self.inverted_index:
                result_sets.append(set(self.inverted_index[token]))
            else:
                result_sets.append(set())

        if mode.upper() == 'AND':
            if not result_sets:
                final_ids = set()
            else:
                final_ids = set.intersection(*result_sets)
        else: # OR
            final_ids = set.union(*result_sets) if result_sets else set()

        results = []
        for hid in list(final_ids)[:limit]:
            if hid in self.hadiths_data:
                hadith = self.hadiths_data[hid].copy()
                # Highlight matches in English text
                hadith['english'] = self.highlight(hadith['english'], tokens)
                results.append(hadith)

        return {
            'results': results,
            'total': len(final_ids),
            'time': time.time() - start_time
        }

    def highlight(self, text: str, tokens: List[str]) -> str:
        """Highlights query tokens in the text using ANSI colors."""
        # Sort tokens by length descending to handle overlapping matches correctly
        sorted_tokens = sorted(list(set(tokens)), key=len, reverse=True)
        
        # Create a regex pattern that matches any of the tokens, case-insensitive
        # Use word boundaries to avoid partial matches inside other words
        pattern = r'\b(' + '|'.join(map(re.escape, sorted_tokens)) + r')\b'
        
        # Replacement function to add ANSI color codes
        # \033[93m is Yellow, \033[0m is Reset
        def replace(match):
            return f"\033[93m{match.group(0)}\033[0m"
            
        return re.sub(pattern, replace, text, flags=re.IGNORECASE)
