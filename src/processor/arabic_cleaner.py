import re

def clean_arabic(text: str) -> str:
    """
    Cleans and normalizes Arabic text.
    - Removes diacritics (Tashkeel)
    - Normalizes Alef forms
    - Removes Tatweel (Kashida)
    - Normalizes whitespace
    """
    if not text:
        return ""

    # Remove HTML tags (just in case, though parser should handle it)
    text = re.sub(r'<[^>]+>', ' ', text)

    # Remove Tashkeel (Diacritics)
    tashkeel = re.compile(r'[\u0617-\u061A\u064B-\u0652]')
    text = re.sub(tashkeel, '', text)

    # Remove Tatweel (Kashida)
    text = re.sub(r'\u0640', '', text)

    # Normalize Alef
    text = re.sub(r'[أإآ]', 'ا', text)
    
    # Normalize Yaa (Optional, sometimes ى becomes ي or vice versa, but usually better to keep distinct or normalize to ى if at end)
    # For search, usually normalizing ى to ي is common or vice versa. 
    # Let's normalize ى to ي for consistency if needed, or keep as is. 
    # Standard simple normalization often just does Alef. 
    # Let's stick to Alef and Tashkeel for now as it's safer.
    
    # Normalize Teh Marbuta to Heh (Optional)
    # text = re.sub(r'ة', 'ه', text)

    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text).strip()

    return text
