import sys
import os
import time

# Add src to python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from search.search_engine import SearchEngine

def main():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, "data")
    
    print("Initializing Search Engine...")
    try:
        engine = SearchEngine(data_dir)
    except Exception as e:
        print(f"Failed to initialize search engine: {e}")
        return

    print("\n=== Hadith Search Engine CLI ===")
    print("Type 'exit' or 'quit' to stop.")
    
    while True:
        try:
            query = input("\nEnter search query: ").strip()
            if query.lower() in ('exit', 'quit'):
                break
            
            if not query:
                continue
                
            mode = input("Search mode (AND/OR) [default: AND]: ").strip().upper()
            if mode not in ('AND', 'OR'):
                mode = 'AND'
                
            results_data = engine.search(query, mode=mode, limit=5)
            results = results_data['results']
            total = results_data['total']
            elapsed = results_data['time']
            
            print(f"\nFound {total} results in {elapsed:.4f}s (Showing top {len(results)})")
            
            for i, hadith in enumerate(results, 1):
                print(f"\n--- Result {i} ---")
                print(f"ID: {hadith['collection']} {hadith['number']}")
                print(f"Text: {hadith['english'][:500]}..." if len(hadith['english']) > 500 else f"Text: {hadith['english']}")
                
        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except Exception as e:
            print(f"Error during search: {e}")

if __name__ == "__main__":
    main()
