import json
import os
import xml.etree.ElementTree as ET
import yaml

class ConversionError(Exception):
    """Custom exception class for data conversion and validation errors."""
    pass

def load_json(file_path: str):
    """Loads and validates a JSON file, returning the parsed Python object."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        raise ConversionError(f"JSON syntax error in {os.path.basename(file_path)} at line {e.lineno}, column {e.colno}: {e.msg}")
    except Exception as e:
        raise ConversionError(f"Error reading JSON file {os.path.basename(file_path)}: {str(e)}")

def save_json(data, file_path: str):
    """Saves a Python object to a JSON file."""
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
    except Exception as e:
        raise ConversionError(f"Error writing JSON file {os.path.basename(file_path)}: {str(e)}")

def load_yaml(file_path: str):
    """Loads and validates a YAML file, returning the parsed Python object."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            # safe_load is safer and loads standard YAML types
            return yaml.safe_load(f)
    except yaml.YAMLError as e:
        raise ConversionError(f"YAML syntax error in {os.path.basename(file_path)}: {str(e)}")
    except Exception as e:
        raise ConversionError(f"Error reading YAML file {os.path.basename(file_path)}: {str(e)}")

def save_yaml(data, file_path: str):
    """Saves a Python object to a YAML file."""
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            yaml.safe_dump(data, f, default_flow_style=False, sort_keys=False, allow_unicode=True)
    except Exception as e:
        raise ConversionError(f"Error writing YAML file {os.path.basename(file_path)}: {str(e)}")

def _element_to_dict(element: ET.Element):
    """Recursively converts an XML ElementTree Element to a Python dict/value."""
    children = list(element)
    if not children:
        text = element.text
        if text is None:
            return None
        text = text.strip()
        # Handle type conversion for leaf nodes
        if text.lower() == "true":
            return True
        if text.lower() == "false":
            return False
        try:
            if "." in text:
                return float(text)
            return int(text)
        except ValueError:
            return text

    child_dict = {}
    for child in children:
        child_val = _element_to_dict(child)
        if child.tag in child_dict:
            # If the tag already exists, convert to list (or append to it)
            if isinstance(child_dict[child.tag], list):
                child_dict[child.tag].append(child_val)
            else:
                child_dict[child.tag] = [child_dict[child.tag], child_val]
        else:
            child_dict[child.tag] = child_val
    return child_dict

def load_xml(file_path: str):
    """Loads and validates an XML file, returning the parsed Python object."""
    try:
        tree = ET.parse(file_path)
        root = tree.getroot()
        # Return dict representing the root and its children
        return {root.tag: _element_to_dict(root)}
    except ET.ParseError as e:
        raise ConversionError(f"XML syntax error in {os.path.basename(file_path)}: {str(e)}")
    except Exception as e:
        raise ConversionError(f"Error reading XML file {os.path.basename(file_path)}: {str(e)}")

def _dict_to_element(tag: str, val) -> ET.Element:
    """Recursively builds an XML ElementTree Element from a Python dict/value."""
    element = ET.Element(tag)
    if isinstance(val, dict):
        for k, v in val.items():
            if isinstance(v, list):
                for item in v:
                    element.append(_dict_to_element(k, item))
            else:
                element.append(_dict_to_element(k, v))
    elif isinstance(val, list):
        for item in val:
            element.append(_dict_to_element("item", item))
    else:
        if val is not None:
            # Convert boolean to lower case (standard in XML/JSON) or stringify
            if isinstance(val, bool):
                element.text = str(val).lower()
            else:
                element.text = str(val)
    return element

def save_xml(data, file_path: str):
    """Saves a Python object to an XML file."""
    try:
        # Determine the root tag
        if isinstance(data, dict) and len(data) == 1:
            root_tag, root_val = list(data.items())[0]
        else:
            root_tag = "root"
            root_val = data
        
        root_element = _dict_to_element(root_tag, root_val)
        tree = ET.ElementTree(root_element)
        
        # Pretty print XML (Python 3.9+)
        try:
            ET.indent(tree, space="  ")
        except AttributeError:
            pass
        
        with open(file_path, 'wb') as f:
            tree.write(f, encoding='utf-8', xml_declaration=True)
    except Exception as e:
        raise ConversionError(f"Error writing XML file {os.path.basename(file_path)}: {str(e)}")

def convert_file(src_path: str, dest_path: str):
    """Converts a file from one format to another based on its extensions."""
    if not os.path.exists(src_path):
        raise ConversionError(f"Source file does not exist: {src_path}")
    
    src_ext = os.path.splitext(src_path.lower())[1]
    dest_ext = os.path.splitext(dest_path.lower())[1]
    
    # Load data from source
    if src_ext == ".json":
        data = load_json(src_path)
    elif src_ext in (".yml", ".yaml"):
        data = load_yaml(src_path)
    elif src_ext == ".xml":
        data = load_xml(src_path)
    else:
        raise ConversionError(f"Unsupported source format: {src_ext}. Supported: .json, .yml, .yaml, .xml")
        
    # Save data to destination
    if dest_ext == ".json":
        save_json(data, dest_path)
    elif dest_ext in (".yml", ".yaml"):
        save_yaml(data, dest_path)
    elif dest_ext == ".xml":
        save_xml(data, dest_path)
    else:
        raise ConversionError(f"Unsupported destination format: {dest_ext}. Supported: .json, .yml, .yaml, .xml")
