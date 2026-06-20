"""Command line interface for imgtools."""

from __future__ import annotations

import os
from pathlib import Path

import click
from rich.console import Console

from images import (
    ImageConversionError,
    RandomImageSource,
    convert_image,
    download_random_image,
    normalize_format,
    supported_output_formats,
)

console = Console(no_color=bool(os.environ.get("NO_COLOR")))

# TODO: default output dir should be dist, not .sandbox
_DEFAULT_RANDOM_OUTPUT = Path(".sandbox/random-picsum.jpg")

# TODO: make this an StrEnum
_SOURCE_CHOICES = ["PICSUM", "LOREM", "DICEBEAR", "PLACEHOLD"]


class ImgtoolsGroup(click.Group):
    """Click group that keeps bare file conversion as the default command."""

    def parse_args(self, ctx: click.Context, args: list[str]) -> list[str]:
        """Route bare file arguments to the hidden convert command."""
        if args and args[0] not in self.commands and args[0] not in {"-h", "--help"}:
            args.insert(0, "convert")
        return super().parse_args(ctx, args)


@click.group(
    cls=ImgtoolsGroup, context_settings={"help_option_names": ["-h", "--help"]}
)
def cli() -> None:
    """Convert images and download random examples."""


@cli.command(name="convert", hidden=True)
@click.argument("file", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option(
    "-t",
    "--to",
    "target_format",
    default="PNG",
    show_default=True,
    metavar="FORMAT",
    help="Target format: PNG, JPEG, WEBP, or ICO.",
)
@click.option(
    "-o",
    "--out",
    "output_path",
    required=False,
    type=click.Path(dir_okay=False, path_type=Path),
    metavar="PATH",
    help="Path for the converted output image.",
)
def convert(file: Path, target_format: str, output_path: Path | None) -> None:
    """Convert images and download random examples."""
    resolved_output_path = output_path or _default_conversion_output(
        file, target_format
    )
    try:
        converted_path = convert_image(file, resolved_output_path, target_format)
    except ImageConversionError as exc:
        formats = ", ".join(supported_output_formats())
        console.print(f"[bold red]Error:[/bold red] {exc}")
        console.print(f"[dim]Supported output formats: {formats}[/dim]")
        raise click.exceptions.Exit(1) from exc

    console.print(f"[bold green]Converted[/bold green] {file} -> {converted_path}")


@cli.command()
@click.option(
    "-s",
    "--src",
    "--source",
    "source",
    type=click.Choice(_SOURCE_CHOICES, case_sensitive=False),
    default=RandomImageSource.PICSUM.value,
    show_default=True,
    help="Random image source.",
)
@click.option(
    "-o",
    "--out",
    "output_path",
    default=_DEFAULT_RANDOM_OUTPUT,
    show_default=True,
    type=click.Path(dir_okay=False, path_type=Path),
    metavar="PATH",
    help="Path for the downloaded output image.",
)
@click.option("--width", type=click.IntRange(min=1), default=640, show_default=True)
@click.option("--height", type=click.IntRange(min=1), default=480, show_default=True)
@click.option(
    "--color",
    default="0f172a",
    show_default=True,
    help="placehold.co background color as a hex value.",
)
@click.option(
    "--text-color",
    default="ffffff",
    show_default=True,
    help="placehold.co text color as a hex value.",
)
@click.option(
    "--text",
    default="imgtools",
    show_default=True,
    help="placehold.co display text.",
)
def random(
    source: str,
    output_path: Path,
    width: int,
    height: int,
    color: str,
    text_color: str,
    text: str,
) -> None:
    """Download a random image from a supported source."""
    try:
        downloaded_path = download_random_image(
            source=source,
            output_path=output_path,
            width=width,
            height=height,
            color=color,
            text_color=text_color,
            text=text,
        )
    except ImageConversionError as exc:
        console.print(f"[bold red]Error:[/bold red] {exc}")
        raise click.exceptions.Exit(1) from exc

    console.print(f"[bold green]Downloaded[/bold green] {downloaded_path}")


def _default_conversion_output(file: Path, target_format: str) -> Path:
    """Build the default output path for a converted image."""
    extension = _default_extension(target_format)
    return Path(".sandbox") / f"{file.stem}.{extension}"


def _default_extension(target_format: str) -> str:
    """Return the preferred file extension for a target format."""
    output_format = normalize_format(target_format)
    if output_format == "JPEG":
        return "jpg"
    return output_format.lower()


if __name__ == "__main__":
    cli()
