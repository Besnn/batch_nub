import argparse
from pathlib import Path

"""
Batch Nub: A tool for batch image processing with exposure and contrast adjustments.
(Originally to convert silly nub images to softer ones for the eyes at night time)

Usage:
    batch_nub.py [options] input_directory output_directory

Options:
    -e, --exposure-factor <factor>  Exposure factor (default: 1.0)
    -c, --contrast-factor <factor>  Contrast factor (default: 1.0)
    -r, --recursive                 Process subdirectories recursively
    -h, --help                      Show this help message and exit
"""

from PIL import Image, ImageEnhance

SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".tif", ".webp"}


def adjust_image(input_path: Path, output_path: Path,
                 exposure_factor: float, contrast_factor: float) -> None:
    """
    Adjust exposure (brightness) and contrast of one image and save it.

    exposure_factor < 1.0  -> darker
    contrast_factor  < 1.0 -> lower contrast
    """
    with Image.open(input_path) as img:
        # Ensure we operate in a mode that supports enhancements well
        img = img.convert("RGB")

        # Exposure = brightness
        if exposure_factor != 1.0:
            enhancer_brightness = ImageEnhance.Brightness(img)
            img = enhancer_brightness.enhance(exposure_factor)

        # Contrast
        if contrast_factor != 1.0:
            enhancer_contrast = ImageEnhance.Contrast(img)
            img = enhancer_contrast.enhance(contrast_factor)

        # Make sure output directory exists
        output_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(output_path)


def process_folder(input_dir: Path, output_dir: Path,
                   exposure_factor: float, contrast_factor: float,
                   recursive: bool) -> None:
    if not input_dir.exists() or not input_dir.is_dir():
        raise ValueError(f"Input directory does not exist or is not a directory: {input_dir}")

    if recursive:
        files = [p for p in input_dir.rglob("*") if p.suffix.lower() in SUPPORTED_EXTENSIONS]
    else:
        files = [p for p in input_dir.iterdir() if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS]

    if not files:
        print("No supported image files found.")
        return

    for src in files:
        # Preserve relative folder structure
        rel = src.relative_to(input_dir)
        dst = output_dir / rel
        print(f"Processing: {src} -> {dst}")
        try:
            adjust_image(src, dst, exposure_factor, contrast_factor)
        except Exception as e:
            print(f"Failed to process {src}: {e}")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Batch lower exposure and contrast of images in a folder."
    )
    parser.add_argument("input_dir", type=str, help="Path to input directory containing images.")
    parser.add_argument("output_dir", type=str, help="Path to output directory for processed images.")

    parser.add_argument(
        "--exposure",
        type=float,
        default=0.8,
        help="Exposure (brightness) factor. <1.0 = darker, >1.0 = brighter. Default: 0.8"
    )
    parser.add_argument(
        "--contrast",
        type=float,
        default=0.9,
        help="Contrast factor. <1.0 = lower contrast, >1.0 = higher contrast. Default: 0.9"
    )
    parser.add_argument(
        "-r", "--recursive",
        action="store_true",
        help="Recursively process subfolders."
    )

    return parser.parse_args()


def main():
    args = parse_args()
    input_dir = Path(args.input_dir)
    output_dir = Path(args.output_dir)

    process_folder(
        input_dir=input_dir,
        output_dir=output_dir,
        exposure_factor=args.exposure,
        contrast_factor=args.contrast,
        recursive=args.recursive
    )


if __name__ == "__main__":
    main()
