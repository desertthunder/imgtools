# TODO

## Package imgtools as a Nix-installable CLI

The project can be installed on the system path with Nix, but CairoSVG needs
the native `cairo` shared library at runtime.

A plain `pip install` or `uv tool install` is brittle unless the shell always
exposes cairo on the dynamic linker path.

## Preferred

```sh
nix run . -- imgtools random
nix run . -- imgtools some.jpg --to png
nix profile install .#imgtools
```

The flake should expose a package and app, wrapping the executable so cairo is
available at runtime.

```nix
packages.imgtools = pkgs.python313Packages.buildPythonApplication {
  pname = "imgtools";
  version = "0.1.0";
  pyproject = true;

  src = ./.;

  build-system = [
    pkgs.python313Packages.setuptools
  ];

  dependencies = [
    pkgs.python313Packages.click
    pkgs.python313Packages.pillow
    pkgs.python313Packages.rich
    pkgs.python313Packages.cairosvg
  ];

  makeWrapperArgs = [
    "--prefix LD_LIBRARY_PATH : ${pkgs.lib.makeLibraryPath [ pkgs.cairo ]}"
  ];
};

apps.default = {
  type = "app";
  program = "${self.packages.${system}.imgtools}/bin/imgtools";
};
```

After this, `nix profile install .#imgtools` should provide a normal
`imgtools` command with cairo available.
