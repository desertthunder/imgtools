"""Random image download sources."""

from __future__ import annotations

from enum import StrEnum
from pathlib import Path
from urllib.error import URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

from images.converter import ImageConversionError

_HTTP_TIMEOUT_SECONDS = 30


class RandomImageSource(StrEnum):
    """Supported random image source names."""

    PICSUM = "PICSUM"
    LOREM = "LOREM"
    DICEBEAR = "DICEBEAR"
    PLACEHOLD = "PLACEHOLD"

    @classmethod
    def fset(cls) -> frozenset[str]:
        """Return this enum's values as a frozen set."""
        return frozenset(item.value for item in cls)


def download_random_image(
    source: str | RandomImageSource,
    output_path: Path | str,
    # TODO: these could be a dimensions tuple
    width: int = 640,
    height: int = 480,
    # TODO: these could be a color tuple
    color: str = "0f172a",
    text_color: str = "ffffff",
    text: str = "imgtools",
) -> Path:
    """Download a random image from a supported source.

    Args:
        source: Case-insensitive source name, such as PICSUM, LOREM, DICEBEAR,
            or PLACEHOLD.
        output_path: Destination path for the downloaded image.
        width: Requested image width for sources that support dimensions.
        height: Requested image height for sources that support dimensions.
        color: Background color for placehold.co images.
        text_color: Text color for placehold.co images.
        text: Display text for placehold.co images.

    Returns:
        The output path after the image is downloaded.

    Raises:
        ImageConversionError: If the source, arguments, or download fails.
    """
    destination = Path(output_path)
    image_source = _normalize_source(source)
    _validate_dimensions(width=width, height=height)

    url = _random_image_url(
        source=image_source,
        width=width,
        height=height,
        color=color,
        text_color=text_color,
        text=text,
    )
    destination.parent.mkdir(parents=True, exist_ok=True)

    request = Request(url, headers={"User-Agent": "imgtools/0.1.0"})
    try:
        with urlopen(request, timeout=_HTTP_TIMEOUT_SECONDS) as response:
            destination.write_bytes(response.read())
    except URLError as exc:
        raise ImageConversionError(
            f"Could not download image from {url}: {exc}"
        ) from exc
    except OSError as exc:
        raise ImageConversionError(f"Could not write downloaded image: {exc}") from exc

    return destination


def _normalize_source(source: str | RandomImageSource) -> RandomImageSource:
    normalized = str(source).strip().upper()
    try:
        return RandomImageSource(normalized)
    except ValueError as exc:
        choices = ", ".join(sorted(RandomImageSource.fset()))
        raise ImageConversionError(
            f"Unsupported random image source '{source}'. Choose one of: {choices}."
        ) from exc


def _validate_dimensions(width: int, height: int) -> None:
    if width < 1 or height < 1:
        raise ImageConversionError("Width and height must be positive integers.")


def _random_image_url(
    source: RandomImageSource,
    width: int,
    height: int,
    color: str,
    text_color: str,
    text: str,
) -> str:
    if source in {RandomImageSource.PICSUM, RandomImageSource.LOREM}:
        return f"https://picsum.photos/{width}/{height}"

    if source is RandomImageSource.DICEBEAR:
        query = urlencode({"seed": "imgtools"})
        return f"https://api.dicebear.com/9.x/shapes/svg?{query}"

    background = _normalize_hex_color(color)
    foreground = _normalize_hex_color(text_color)
    label = quote(text)
    return f"https://placehold.co/{width}x{height}/{background}/{foreground}.png?text={label}"


def _normalize_hex_color(color: str) -> str:
    normalized = color.strip().removeprefix("#")
    if not normalized:
        raise ImageConversionError("Color values cannot be empty.")
    return normalized
