import sys
import os
from converter_core import convert_file, ConversionError

def print_usage():
    print("Data Converter CLI Utility", file=sys.stderr)
    print("Usage: python converter_cli.py <pathFile1.x> <pathFile2.y>", file=sys.stderr)
    print("Supported formats: .json, .yml, .yaml, .xml", file=sys.stderr)

def main():
    # Task 1: Check number of arguments
    if len(sys.argv) != 3:
        print_usage()
        sys.exit(1)
        
    src_file = sys.argv[1]
    dest_file = sys.argv[2]
    
    # Perform conversion and catch potential errors
    try:
        convert_file(src_file, dest_file)
        print(f"Success: Converted '{src_file}' to '{dest_file}' successfully.")
        sys.exit(0)
    except ConversionError as e:
        print(f"Error: {str(e)}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {str(e)}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
