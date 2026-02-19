"""
Utility script to convert files to base64 encoding.
Useful for testing the evaluation service with actual PDF/DOCX files.
"""

import base64
import sys
from pathlib import Path
from typing import Optional


def file_to_base64(file_path: str) -> str:
    """
    Convert a file to base64 encoded string.

    Args:
        file_path: Path to the file to encode

    Returns:
        str: Base64 encoded string

    Raises:
        FileNotFoundError: If file doesn't exist
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    with open(path, "rb") as file:
        file_content = file.read()
        base64_encoded = base64.b64encode(file_content).decode("utf-8")

    return base64_encoded


def base64_to_file(base64_string: str, output_path: str) -> None:
    """
    Convert a base64 string back to a file.

    Args:
        base64_string: Base64 encoded string
        output_path: Path where to save the decoded file
    """
    file_content = base64.b64decode(base64_string)

    with open(output_path, "wb") as file:
        file.write(file_content)

    print(f"File saved to: {output_path}")


def print_base64_info(file_path: str) -> None:
    """
    Print base64 encoded string and file info.

    Args:
        file_path: Path to the file
    """
    path = Path(file_path)
    base64_string = file_to_base64(file_path)

    print(f"\n{'=' * 80}")
    print(f"File: {path.name}")
    print(f"Size: {path.stat().st_size:,} bytes")
    print(f"Type: {path.suffix.upper().replace('.', '')}")
    print(f"Base64 length: {len(base64_string):,} characters")
    print(f"{'=' * 80}")
    print("\nBase64 encoded string:")
    print(f"{'-' * 80}")
    print(base64_string)
    print(f"{'-' * 80}\n")


def save_base64_to_file(file_path: str, output_txt_path: Optional[str] = None) -> None:
    """
    Save base64 encoded string to a text file.

    Args:
        file_path: Path to the file to encode
        output_txt_path: Path to save the base64 string (optional)
    """
    base64_string = file_to_base64(file_path)

    if output_txt_path is None:
        path = Path(file_path)
        output_txt_path = f"{path.stem}_base64.txt"

    with open(output_txt_path, "w") as f:
        f.write(base64_string)

    print(f"Base64 string saved to: {output_txt_path}")


def main():
    """
    Main function for command-line usage.

    Usage:
        python file_to_base64.py <file_path>                    # Print to console
        python file_to_base64.py <file_path> --save             # Save to txt file
        python file_to_base64.py <file_path> --save output.txt  # Save to specific file
    """
    if len(sys.argv) < 2:
        print("Usage:")
        print(
            "  python file_to_base64.py <file_path>                    # Print to console"
        )
        print(
            "  python file_to_base64.py <file_path> --save             # Save to txt file"
        )
        print(
            "  python file_to_base64.py <file_path> --save output.txt  # Save to specific file"
        )
        print("\nExamples:")
        print("  python file_to_base64.py proposal.pdf")
        print("  python file_to_base64.py tna.docx --save")
        print("  python file_to_base64.py document.pdf --save encoded.txt")
        sys.exit(1)

    file_path = sys.argv[1]

    try:
        if len(sys.argv) > 2 and sys.argv[2] == "--save":
            output_path = sys.argv[3] if len(sys.argv) > 3 else None
            save_base64_to_file(file_path, output_path)
        else:
            print_base64_info(file_path)

    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
