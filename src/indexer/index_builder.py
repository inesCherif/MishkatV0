import re
from typing import List, Dict, Set
from collections import defaultdict

def tokenize(text: str) -> Set[str]:
    """
    Tokenizes text into a set of unique words.
    - Lowercases English text.
    - Splits by whitespace.
    - Removes basic punctuation (optional, but good for search).
    """
    if not text:
        return set()
    
    # Simple normalization: lowercase
    text = text.lower()
    
    # Replace common punctuation with space to handle cases like "word1,word2"
    text = re.sub(r'[^\w\s]', ' ', text)
    
    # Split by whitespace
    tokens = text.split()
    
    return set(tokens)

def build_partial_index(hadiths: List[Dict]) -> Dict[str, List[str]]:
    """
    Builds an inverted index for a list of hadiths.
    Returns: {word: [hadith_id1, hadith_id2, ...]}
    """
    local_index = defaultdict(list)
    
    for hadith in hadiths:
        hadith_id = hadith.get('id')
        if not hadith_id:
            continue
            
        # Combine relevant text fields
        full_text = f"{hadith.get('arabic', '')} {hadith.get('english', '')}"
        
        tokens = tokenize(full_text)
        
        for token in tokens:
            local_index[token].append(hadith_id)
            
    return dict(local_index)

def merge_indices(indices: List[Dict[str, List[str]]]) -> Dict[str, List[str]]:
    """
    Merges multiple partial inverted indices into one.
    """
    global_index = defaultdict(list)
    
    for index in indices:
        for word, ids in index.items():
            global_index[word].extend(ids)
            
    # Optional: Deduplicate IDs if necessary (though partial indices shouldn't overlap in IDs if chunks are unique)
    # But since we are appending lists, let's just return as is. 
    # If we wanted to be safe against duplicate IDs for the same word (e.g. word appears twice in same hadith - handled by set in tokenize),
    # we are good because tokenize returns a set, so a hadith ID is added only once per word per partial index.
    
    return dict(global_index)
