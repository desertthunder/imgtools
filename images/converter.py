"""Core image conversion functions."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

from PIL import Image, ImageOps, UnidentifiedImageError

# TODO: StrEnum with an fset method
_RASTER_INPUT_FORMATS = frozenset({"PNG", "JPEG", "WEBP"})
_SVG_INPUT_FORMATS = frozenset({"SVG"})

# TODO: StrEnum with an fset method
_OUTPUT_FORMATS = frozenset({"PNG", "JPEG", "WEBP", "ICO"})
_FORMAT_ALIASES = {"JPG": "JPEG"}


class ImageConversionError(Exception):
    """Raised when an image cannot be converted as requested."""


def supported_input_formats() -> tuple[str, ...]:
    """Return the image formats imgtools can read."""
    return tuple(sorted(_RASTER_INPUT_FORMATS | _SVG_INPUT_FORMATS))


def supported_output_formats() -> tuple[str, ...]:
    """Return the image formats imgtools can write."""
    return tuple(sorted(_OUTPUT_FORMATS))


def normalize_format(format_name: str) -> str:
    """Normalize an image format name for validation and Pillow output."""
    normalized = format_name.strip().upper()
    return _FORMAT_ALIASES.get(normalized, normalized)


def convert_image(
    input_path: Path | str, output_path: Path | str, target_format: str
) -> Path:
    """Convert an image file to the requested target format.

    Args:
        input_path: Path to a supported input image.
        output_path: Destination path for the converted image.
        target_format: Output format such as PNG, JPEG, WEBP, or ICO.

    Returns:
        The output path after the converted file is written.

    Raises:
        ImageConversionError: If the input, output, or format is unsupported.
    """
    source = Path(input_path)
    destination = Path(output_path)
    output_format = normalize_format(target_format)

    if output_format not in _OUTPUT_FORMATS:
        raise ImageConversionError(
            f"Unsupported output format '{target_format}'. "
            f"Choose one of: {', '.join(supported_output_formats())}."
        )

    if not source.is_file():
        raise ImageConversionError(f"Input file does not exist: {source}")

    destination.parent.mkdir(parents=True, exist_ok=True)

    try:
        with _open_supported_image(source) as image:
            prepared = _prepare_for_output(image, output_format)
            prepared.save(destination, format=output_format)
    except ImageConversionError:
        raise
    except OSError as exc:
        raise ImageConversionError(f"Could not write converted image: {exc}") from exc

    return destination


def _open_supported_image(source: Path) -> Image.Image:
    input_format = normalize_format(source.suffix.removeprefix("."))

    if input_format in _SVG_INPUT_FORMATS:
        try:
            import cairosvg

            png_bytes = cairosvg.svg2png(url=str(source))
        except OSError as exc:
            raise ImageConversionError(
                "SVG conversion requires the cairo system library to be installed."
            ) from exc
        return Image.open(BytesIO(png_bytes))

    try:
        image = Image.open(source)
        detected_format = normalize_format(image.format or input_format)
    except UnidentifiedImageError as exc:
        raise ImageConversionError(
            f"Unsupported or unreadable image: {source}"
        ) from exc

    if detected_format not in _RASTER_INPUT_FORMATS:
        image.close()
        raise ImageConversionError(
            f"Unsupported input format '{detected_format}'. "
            f"Choose one of: {', '.join(supported_input_formats())}."
        )

    return ImageOps.exif_transpose(image)


def _prepare_for_output(image: Image.Image, output_format: str) -> Image.Image:
    if output_format == "JPEG" and image.mode in {"RGBA", "LA", "P"}:
        background = Image.new("RGB", image.size, (255, 255, 255))
        if image.mode == "P":
            image = image.convert("RGBA")
        alpha = image.getchannel("A") if image.mode in {"RGBA", "LA"} else None
        background.paste(image, mask=alpha)
        return background

    if output_format in {"JPEG", "ICO"} and image.mode not in {"RGB", "RGBA"}:
        return image.convert("RGB")

    return image
