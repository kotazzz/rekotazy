import sys
from kotazy.interpreter import run

if __name__ == '__main__':
    if len(sys.argv) != 2:
        print("Usage: python main.py <file.ktz>")
        sys.exit(1)

    file_path = sys.argv[1]

    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            code = file.read()
    except FileNotFoundError:
        print(f"Error: File '{file_path}' not found.")
        sys.exit(1)

    run(code)