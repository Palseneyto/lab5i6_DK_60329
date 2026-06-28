import os
import unittest
import json
import yaml
import xml.etree.ElementTree as ET
from converter_core import (
    convert_file, load_json, save_json, load_yaml, save_yaml, 
    load_xml, save_xml, ConversionError
)

class TestDataConverter(unittest.TestCase):
    def setUp(self):
        # Create a temporary directory or filenames for test files
        self.test_json_path = "temp_test.json"
        self.test_yaml_path = "temp_test.yaml"
        self.test_xml_path = "temp_test.xml"
        self.test_json_out = "temp_test_out.json"
        
        # Standard sample dataset
        self.sample_data = {
            "root": {
                "name": "Alex Mercer",
                "role": "Software Engineer",
                "active": True,
                "score": 98.5,
                "id": 1042,
                "skills": {
                    "skill": ["Python", "Git", "PyQt6"]
                }
            }
        }
        
    def tearDown(self):
        # Clean up temporary test files
        for path in [self.test_json_path, self.test_yaml_path, self.test_xml_path, self.test_json_out]:
            if os.path.exists(path):
                os.remove(path)

    def test_json_load_save(self):
        save_json(self.sample_data, self.test_json_path)
        loaded = load_json(self.test_json_path)
        self.assertEqual(loaded, self.sample_data)

    def test_yaml_load_save(self):
        save_yaml(self.sample_data, self.test_yaml_path)
        loaded = load_yaml(self.test_yaml_path)
        self.assertEqual(loaded, self.sample_data)

    def test_xml_load_save(self):
        save_xml(self.sample_data, self.test_xml_path)
        loaded = load_xml(self.test_xml_path)
        # Verify nested structures map correctly
        self.assertEqual(loaded["root"]["name"], "Alex Mercer")
        self.assertEqual(loaded["root"]["active"], True)
        self.assertEqual(loaded["root"]["score"], 98.5)
        self.assertEqual(loaded["root"]["id"], 1042)
        # Verify lists under xml tags map back to list objects
        self.assertEqual(loaded["root"]["skills"]["skill"], ["Python", "Git", "PyQt6"])

    def test_conversion_chain(self):
        # Save sample as JSON
        save_json(self.sample_data, self.test_json_path)
        
        # Convert JSON -> YAML
        convert_file(self.test_json_path, self.test_yaml_path)
        loaded_yaml = load_yaml(self.test_yaml_path)
        self.assertEqual(loaded_yaml, self.sample_data)
        
        # Convert YAML -> XML
        convert_file(self.test_yaml_path, self.test_xml_path)
        loaded_xml = load_xml(self.test_xml_path)
        self.assertEqual(loaded_xml["root"]["name"], "Alex Mercer")
        
        # Convert XML -> JSON
        convert_file(self.test_xml_path, self.test_json_out)
        loaded_json_out = load_json(self.test_json_out)
        self.assertEqual(loaded_json_out, self.sample_data)

    def test_invalid_json_syntax(self):
        # Write corrupted JSON
        with open(self.test_json_path, "w") as f:
            f.write("{'bad_quotes': 123, invalid_json: }")
            
        with self.assertRaises(ConversionError):
            load_json(self.test_json_path)

    def test_invalid_yaml_syntax(self):
        # Write corrupted YAML (unbalanced block mappings)
        with open(self.test_yaml_path, "w") as f:
            f.write("key1:\n  - nested:\n  key2: unmatched")
            
        with self.assertRaises(ConversionError):
            load_yaml(self.test_yaml_path)

    def test_invalid_xml_syntax(self):
        # Write corrupted XML (unclosed tag)
        with open(self.test_xml_path, "w") as f:
            f.write("<root><name>John</root>")
            
        with self.assertRaises(ConversionError):
            load_xml(self.test_xml_path)

if __name__ == "__main__":
    unittest.main()
