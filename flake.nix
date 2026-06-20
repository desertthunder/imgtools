{
  description = "Development shell for imgtools";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
  };

  outputs =
    { nixpkgs, ... }:
    let
      systems = [
        "aarch64-darwin"
        "aarch64-linux"
        "x86_64-darwin"
        "x86_64-linux"
      ];

      forAllSystems =
        function: nixpkgs.lib.genAttrs systems (system: function nixpkgs.legacyPackages.${system});
    in
    {
      devShells = forAllSystems (pkgs: {
        default = pkgs.mkShell {
          packages = [
            pkgs.cairo
            pkgs.pkg-config
            pkgs.python313
            pkgs.uv
          ];

          LD_LIBRARY_PATH = pkgs.lib.makeLibraryPath [
            pkgs.cairo
          ];
        };
      });
    };
}
