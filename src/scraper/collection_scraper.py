import os
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from bs4 import BeautifulSoup
from .page_fetcher import fetch_page

logger = logging.getLogger(__name__)

def get_book_range(html_content: str) -> list[int]:
    """
    Parses the HTML to find the range of book numbers.
    Returns a list of book numbers to scrape.
    """
    soup = BeautifulSoup(html_content, 'lxml')
    
    # Sunnah.com lists books with class 'book_title'
    # Inside, there is a link with href '/collection/bookNumber'
    # or div with class 'book_number'
    
    book_titles = soup.find_all('div', class_='book_title')
    book_numbers = []
    
    for title in book_titles:
        try:
            # Try to find the book number div
            number_div = title.find('div', class_='book_number')
            if number_div:
                num_text = number_div.get_text(strip=True)
                if num_text.isdigit():
                    book_numbers.append(int(num_text))
                    continue
            
            # Fallback: check the link
            link = title.find('a')
            if link and link.get('href'):
                href = link.get('href')
                parts = href.split('/')
                if parts and parts[-1].isdigit():
                    book_numbers.append(int(parts[-1]))
        except Exception:
            continue
            
    if not book_numbers:
        # If no books found, maybe it's a single page or different structure.
        # Check for pagination again just in case (for some collections like 40 hadith)
        # But for major collections, it's books.
        # If we return empty, we might default to [1] or handle it.
        return [1]

    return sorted(list(set(book_numbers)))

def save_page(html_content: str, collection: str, page: str, output_dir: str):
    """
    Saves the HTML content to a file.
    """
    collection_dir = os.path.join(output_dir, collection)
    os.makedirs(collection_dir, exist_ok=True)
    file_path = os.path.join(collection_dir, f"{page}.html")
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    logger.info(f"Saved {collection} page {page} to {file_path}")

def scrape_page_task(collection: str, book_number: int, base_url: str, output_dir: str, timeout: int, retries: int):
    """
    Task to scrape a single book page.
    """
    url = f"{base_url}/{collection}/{book_number}"
    
    try:
        html = fetch_page(url, timeout, retries)
        save_page(html, collection, book_number, output_dir)
        return True
    except Exception as e:
        logger.error(f"Failed to scrape {collection} book {book_number}: {e}")
        return False

def scrape_collection(collection: str, config: dict):
    """
    Scrapes all books of a collection.
    """
    base_url = config['scraper']['base_url']
    output_dir = config['scraper']['output_dir']
    threads = config['scraper']['threads']
    timeout = config['scraper']['timeout']
    retries = config['scraper']['retries']

    logger.info(f"Starting scrape for collection: {collection}")
    
    # Fetch main page to determine books
    main_page_url = f"{base_url}/{collection}"
    try:
        main_page_html = fetch_page(main_page_url, timeout, retries)
        # Save main page as 'index.html' or '0.html' to preserve it?
        # Requirement says data/raw/{collection}/{page_number}.html
        # We can save it as 'index.html'
        save_page(main_page_html, collection, 'index', output_dir)
        
        book_numbers = get_book_range(main_page_html)
        logger.info(f"Found {len(book_numbers)} books for {collection}")
        
        if book_numbers:
            with ThreadPoolExecutor(max_workers=threads) as executor:
                futures = []
                for book_num in book_numbers:
                    futures.append(executor.submit(scrape_page_task, collection, book_num, base_url, output_dir, timeout, retries))
                
                for future in as_completed(futures):
                    future.result()
                    
    except Exception as e:
        logger.error(f"Critical error scraping {collection}: {e}")

