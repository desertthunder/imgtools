# imgtools

Image conversion utilities.

## Usage

```sh
uv run imgtools <file>
uv run imgtools <file> -t PNG -o path/to/output.png
uv run imgtools <file> --to JPEG --out path/to/output.jpg
```

Without `-t` and `-o`, conversion defaults to PNG output at `.sandbox/<input-name>.png`.

## Random Images

Download a random Picsum image:

```sh
uv run imgtools random
uv run imgtools random --source PICSUM --out .sandbox/picsum.jpg
```

`LOREM` is also accepted as an alias for Picsum.

Download from DiceBear:

```sh
uv run imgtools random --source DICEBEAR --out .sandbox/avatar.svg
```

Download from placehold.co:

```sh
uv run imgtools random --source PLACEHOLD \
  --width 640 --height 360 \
  --color 0f172a --text-color ffffff --text imgtools \
  --out .sandbox/placeholder.png
```

---

| To & From | To  | From |
| --------- | --- | ---- |
| PNG       | ICO | SVG  |
| JPEG      |     |      |
| WebP      |     |      |

## Environment

With direnv:

```sh
direnv allow
uv sync
```

Without direnv:

```sh
nix develop
uv sync
```

The Nix shell provides the cairo system library required for SVG conversion.
