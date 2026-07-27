#!/usr/bin/env bash
# run_cell.sh
#
# Build (only when needed) and launch the toycell_description scene.
# Place this at the root of your colcon workspace (next to src/), e.g.
# ~/projects/toycelltwin/run_cell.sh
#
# Usage:
#   ./run_cell.sh                  # launch cell.launch.py (gz sim), builds first only if never built
#   ./run_cell.sh --no-gazebo      # launch control.launch.py instead (no gz sim at all)
#   ./run_cell.sh --launch rviz.launch.py   # launch any specific launch file by name
#   ./run_cell.sh --build          # force a (symlink) rebuild first, then launch
#   ./run_cell.sh --clean          # wipe build/install/log and do a fresh build
set -euo pipefail

# Always run relative to this script's own location, regardless of cwd.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

PKG="toycell_description"
LAUNCH_FILE="cell.launch.py"
FORCE_BUILD=0
CLEAN=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --build) FORCE_BUILD=1; shift ;;
    --clean) CLEAN=1; shift ;;
    --no-gazebo) LAUNCH_FILE="control.launch.py"; shift ;;
    --launch)
      if [[ $# -lt 2 ]]; then
        echo "--launch requires a launch file name (e.g. --launch rviz.launch.py)" >&2
        exit 1
      fi
      LAUNCH_FILE="$2"
      shift 2
      ;;
    -h|--help)
      echo "Usage: $0 [--no-gazebo] [--launch FILE] [--build] [--clean]"
      echo "  --no-gazebo      launch control.launch.py instead of cell.launch.py (no gz sim)"
      echo "  --launch FILE    launch a specific launch file by name (default: cell.launch.py)"
      echo "  --build          force a rebuild even if install/ already exists"
      echo "  --clean          remove build/ install/ log/ and rebuild from scratch"
      exit 0
      ;;
    *)
      echo "Unknown option: $1 (use --help)" >&2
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
  colcon build --packages-up-to "$PKG" --symlink-install
fi

# shellcheck disable=SC1091
# ROS/colcon's generated setup.bash references a few env vars without
# guarding them, which trips `set -u`. Relax just for this line.
set +u
source "install/setup.bash"
set -u

echo "==> launching $PKG $LAUNCH_FILE"
ros2 launch "$PKG" "$LAUNCH_FILE"