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

def save_json(data, file_path: str):
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
    except Exception as e:
        raise ConversionError(f"Error writing JSON file {os.path.basename(file_path)}: {str(e)}")

import yaml

def load_yaml(file_path: str):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    except yaml.YAMLError as e:
        raise ConversionError(f"YAML syntax error in {os.path.basename(file_path)}: {str(e)}")
    except Exception as e:
        raise ConversionError(f"Error reading YAML file {os.path.basename(file_path)}: {str(e)}")

def save_yaml(data, file_path: str):
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            yaml.safe_dump(data, f, default_flow_style=False, sort_keys=False, allow_unicode=True)
    except Exception as e:
        raise ConversionError(f"Error writing YAML file {os.path.basename(file_path)}: {str(e)}")
