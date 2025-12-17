from bs4 import BeautifulSoup
import re

def parse_hadith(html_content: str, collection_name: str) -> list[dict]:
    """
    Parses HTML content and extracts a list of hadiths.
    Returns a list of dictionaries with keys: collection, number, arabic, english.
    """
    soup = BeautifulSoup(html_content, 'lxml')
    hadiths = []

    # Find all hadith containers
    # Sunnah.com uses div with class 'actualHadithContainer'
    containers = soup.find_all('div', class_='actualHadithContainer')

    for container in containers:
        try:
            # Extract English
            english_text = ""
            english_container = container.find('div', class_='englishcontainer')
            if english_container:
                # Narrated part
                narrated = english_container.find('div', class_='hadith_narrated')
                narrated_text = narrated.get_text(strip=True) + " " if narrated else ""
                
                # Text details
                text_details = english_container.find('div', class_='text_details')
                details_text = text_details.get_text(strip=True) if text_details else ""
                
                english_text = (narrated_text + details_text).strip()

            # Extract Arabic
            arabic_text = ""
            arabic_container = container.find('div', class_='arabic_hadith_full')
            if arabic_container:
                # Sanad (Chain)
                sanad = arabic_container.find('span', class_='arabic_sanad')
                sanad_text = sanad.get_text(strip=True) + " " if sanad else ""
                
                # Matn (Text)
                matn = arabic_container.find('span', class_='arabic_text_details')
                matn_text = matn.get_text(strip=True) if matn else ""
                
                arabic_text = (sanad_text + matn_text).strip()

            # Extract Hadith Number / Reference
            # Try to find the reference table
            reference_table = container.find('table', class_='hadith_reference')
            hadith_number = "Unknown"
            
            if reference_table:
                # Look for "Reference" row
                rows = reference_table.find_all('tr')
                for row in rows:
                    cells = row.find_all('td')
                    if len(cells) >= 2:
                        header = cells[0].get_text(strip=True)
                        value = cells[1].get_text(strip=True).replace(':', '').strip()
                        
                        if "Reference" in header and "In-book" not in header:
                            hadith_number = value
                            break
                        elif "In-book reference" in header and hadith_number == "Unknown":
                             hadith_number = value

            # If still unknown, try to use ID
            if hadith_number == "Unknown":
                 # id="h100070"
                 hadith_number = container.get('id', 'Unknown')

            if arabic_text or english_text:
                hadiths.append({
                    'collection': collection_name,
                    'number': hadith_number,
                    'arabic': arabic_text,
                    'english': english_text
                })

        except Exception as e:
            # Log error but continue
            print(f"Error parsing hadith in {collection_name}: {e}")
            continue

    return hadiths
