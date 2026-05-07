#!/usr/bin/env python3

import os
import subprocess
import sys

# Path to the virtual environment's activate script
venv_activate = "/path/to/venv/bin/activate"

# Check if the script is already running in the virtual environment
if not os.getenv("VIRTUAL_ENV"):
    # If not, activate the virtual environment and re-run the script
    subprocess.call(f". {venv_activate} && python3 {' '.join(sys.argv)}", shell=True)
    sys.exit()


import os
import io
import argparse
from PIL import Image, ImageOps
from pypdf import PdfWriter, PdfReader

# --- CONFIGURATION ---
DEFAULT_OUTPUT_FOLDER = "/path/to/upload_files"
ALIASES = {
    "ana": "analysis"
}


# ---------------------

def get_final_name(input_name):
    # Check if the name matches an alias (case-insensitive)
    base_name = ALIASES.get(input_name.lower(), input_name)
    if not base_name.lower().endswith(".pdf"):
        base_name += ".pdf"
    return base_name


def main():
    parser = argparse.ArgumentParser(
        description="Concatenate images and PDFs in the current directory into a single PDF.")
    parser.add_argument("name", help="Name of the output PDF or an alias (e.g., 'ana' for 'Analysis')")
    parser.add_argument("-o", "--output_folder", default=DEFAULT_OUTPUT_FOLDER,
                        help="Override the default static output folder.")
    args = parser.parse_args()

    # The script looks at the command line's current working directory [[8]]
    current_dir = os.getcwd()
    final_filename = get_final_name(args.name)
    output_path = os.path.join(args.output_folder, final_filename)

    # Make sure output directory exists
    os.makedirs(args.output_folder, exist_ok=True)

    # Gather and filter files in the directory
    valid_extensions = {'.pdf', '.jpg', '.jpeg', '.png'}
    files = [f for f in os.listdir(current_dir) if os.path.isfile(os.path.join(current_dir, f))]

    valid_files = [f for f in files if os.path.splitext(f)[1].lower() in valid_extensions]

    # Sort files alphabetically (how they generally appear in a file manager)
    valid_files.sort()

    if not valid_files:
        print(f"No images or PDF files found in {current_dir}.")
        return

    merger = PdfWriter()

    print(f"Merging {len(valid_files)} files...")

    for filename in valid_files:
        filepath = os.path.join(current_dir, filename)
        ext = os.path.splitext(filename)[1].lower()

        try:
            if ext == '.pdf':
                merger.append(filepath)
                print(f"Added PDF: {filename}")
            else:
                # Handle images
                img = Image.open(filepath)

                # Automatically rotate the image based on EXIF orientation data
                img = ImageOps.exif_transpose(img)

                # Convert to RGB (required for saving as PDF, especially for PNGs with alpha)
                if img.mode != 'RGB':
                    img = img.convert('RGB')

                # Save image to an in-memory PDF file
                img_byte_arr = io.BytesIO()
                img.save(img_byte_arr, format='PDF')
                img_byte_arr.seek(0)

                merger.append(img_byte_arr)
                print(f"Added Image: {filename}")

        except Exception as e:
            print(f"Error processing {filename}: {e}")

    # Save the concatenated PDF
    with open(output_path, "wb") as output_file:
        merger.write(output_file)

    print(f"\nSuccess! PDF saved to: {output_path}")


if __name__ == "__main__":
    main()
