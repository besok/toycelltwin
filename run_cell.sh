#!/usr/bin/env bash
# run_cell.sh
#
# Build (only when needed) and launch the toycell_description Gazebo scene.
# Place this at the root of your colcon workspace (next to src/), e.g.
# ~/projects/toycelltwin/run_cell.sh
#
# Usage:
#   ./run_cell.sh            # launch; builds first only if never built
#   ./run_cell.sh --build    # force a (symlink) rebuild first, then launch
#   ./run_cell.sh --clean    # wipe build/install/log and do a fresh build
set -euo pipefail

# Always run relative to this script's own location, regardless of cwd.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

PKG="toycell_description"
FORCE_BUILD=0
CLEAN=0

for arg in "$@"; do
  case "$arg" in
    --build) FORCE_BUILD=1 ;;
    --clean) CLEAN=1 ;;
    -h|--help)
      echo "Usage: $0 [--build] [--clean]"
      echo "  --build   force a rebuild even if install/ already exists"
      echo "  --clean   remove build/ install/ log/ and rebuild from scratch"
      exit 0
      ;;
    *)
      echo "Unknown option: $arg (use --help)" >&2
      exit 1
      ;;
  esac
done

if [[ "$CLEAN" -eq 1 ]]; then
  echo "==> removing build/ install/ log/"
  rm -rf build install log
  FORCE_BUILD=1
fi

# Only build if we've never built before, or the caller asked for it.
# --symlink-install means edits to urdf/launch files after this take
# effect immediately without needing to rebuild at all.
if [[ "$FORCE_BUILD" -eq 1 || ! -d "install/$PKG" ]]; then
  echo "==> building $PKG (symlink install)"
  colcon build --packages-select "$PKG" --symlink-install
fi

# shellcheck disable=SC1091
# ROS/colcon's generated setup.bash references a few env vars without
# guarding them, which trips `set -u`. Relax just for this line.
set +u
source "install/setup.bash"
set -u

echo "==> launching $PKG"
ros2 launch "$PKG" cell.launch.py