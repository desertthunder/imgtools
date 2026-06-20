"""Core image conversion functions."""

from __future__ import annotations

from enum import StrEnum
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageOps, UnidentifiedImageError

_FORMAT_ALIASES = {"JPG": "JPEG"}


class ImageConversionError(Exception):
    """Raised when an image cannot be converted as requested."""


class RasterInputFormat(StrEnum):
    """Raster image formats imgtools can read."""

    PNG = "PNG"
    JPEG = "JPEG"
    WEBP = "WEBP"

    @classmethod
    def fset(cls) -> frozenset[str]:
        """Return this enum's values as a frozen set."""
        return frozenset(item.value for item in cls)


class SvgInputFormat(StrEnum):
    """Vector image formats imgtools can read."""

    SVG = "SVG"

    @classmethod
    def fset(cls) -> frozenset[str]:
        """Return this enum's values as a frozen set."""
        return frozenset(item.value for item in cls)


class OutputFormat(StrEnum):
    """Image formats imgtools can write."""

    PNG = "PNG"
    JPEG = "JPEG"
    WEBP = "WEBP"
    ICO = "ICO"

    @classmethod
    def fset(cls) -> frozenset[str]:
        """Return this enum's values as a frozen set."""
        return frozenset(item.value for item in cls)


def supported_input_formats() -> tuple[str, ...]:
    """Return the image formats imgtools can read."""
    return tuple(sorted(RasterInputFormat.fset() | SvgInputFormat.fset()))


def supported_output_formats() -> tuple[str, ...]:
    """Return the image formats imgtools can write."""
    return tuple(sorted(OutputFormat.fset()))


def normalize_format(format_name: str) -> str:
    """Normalize a case-insensitive image format name for validation and output."""
    normalized = format_name.strip().upper()
    return _FORMAT_ALIASES.get(normalized, normalized)


def convert_image(
    input_path: Path | str, output_path: Path | str, target_format: str
) -> Path:
    """Convert an image file to the requested target format.

    Args:
        input_path: Path to a supported input image.
        output_path: Destination path for the converted image.
        target_format: Case-insensitive output format such as PNG, JPEG, WEBP, or ICO.

    Returns:
        The output path after the converted file is written.

    Raises:
        ImageConversionError: If the input, output, or format is unsupported.
    """
    source = Path(input_path)
    destination = Path(output_path)
    output_format = normalize_format(target_format)

    if output_format not in OutputFormat.fset():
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

    if input_format in SvgInputFormat.fset():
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

    if detected_format not in RasterInputFormat.fset():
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
