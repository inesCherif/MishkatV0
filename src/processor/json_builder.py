import os

def build_json_from_text(file_path: str) -> dict:
    """
    Reads a cleaned text file and parses it into a dictionary.
    Expected format:
    Collection: ...
    Number: ...
    Arabic: ...
    English: ...
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        data = {}
        
        # Simple parsing based on known prefixes
        # We can't just split by newline because Arabic/English text might be multiline.
        # But our cleaner script put them on single lines (mostly).
        # Let's use a more robust parsing strategy: split by known keys.
        
        # Initialize keys
        current_key = None
        current_value = []
        
        lines = content.splitlines()
        for line in lines:
            if line.startswith("Collection: "):
                if current_key:
                    data[current_key] = "\n".join(current_value).strip()
                current_key = "collection"
                current_value = [line.replace("Collection: ", "", 1)]
            elif line.startswith("Number: "):
                if current_key:
                    data[current_key] = "\n".join(current_value).strip()
                current_key = "number"
                current_value = [line.replace("Number: ", "", 1)]
            elif line.startswith("Arabic: "):
                if current_key:
                    data[current_key] = "\n".join(current_value).strip()
                current_key = "arabic"
                current_value = [line.replace("Arabic: ", "", 1)]
            elif line.startswith("English: "):
                if current_key:
                    data[current_key] = "\n".join(current_value).strip()
                current_key = "english"
                current_value = [line.replace("English: ", "", 1)]
            else:
                if current_key:
                    current_value.append(line)
        
        # Add last key
        if current_key:
            data[current_key] = "\n".join(current_value).strip()

        # Add ID derived from filename (without extension)
        filename = os.path.basename(file_path)
        data['id'] = os.path.splitext(filename)[0]

        return data

    except Exception as e:
        print(f"Error building JSON from {file_path}: {e}")
        return None
