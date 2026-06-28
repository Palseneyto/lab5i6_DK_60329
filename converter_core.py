import json
import os

class ConversionError(Exception):
    pass

def load_json(file_path: str):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        raise ConversionError(f"JSON syntax error in {os.path.basename(file_path)} at line {e.lineno}, column {e.colno}: {e.msg}")
    except Exception as e:
        raise ConversionError(f"Error reading JSON file {os.path.basename(file_path)}: {str(e)}")
