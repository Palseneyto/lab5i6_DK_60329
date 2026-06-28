import sys
import os

def print_usage():
    print("Data Converter CLI Utility", file=sys.stderr)
    print("Usage: python converter_cli.py <pathFile1.x> <pathFile2.y>", file=sys.stderr)
    print("Supported formats: .json, .yml, .yaml, .xml", file=sys.stderr)

def main():
    if len(sys.argv) != 3:
        print_usage()
        sys.exit(1)
    src_file = sys.argv[1]
    dest_file = sys.argv[2]
    print(f"Task 1 CLI Argument Parsing Verified: {src_file} -> {dest_file}")
    sys.exit(0)

if __name__ == "__main__":
    main()
