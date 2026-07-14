# ToyCellTwin

A digital twin of a small robotic assembly cell, built to explore
mission-driven multi-robot coordination, geometric locking, and
physical feasibility checking before a mission ever reaches a real cell.

## Scope (current target)

**Cell layout**
- One assembly table.
- Four robot arms: two on the table's "top" long edge, two on the
  "bottom" long edge.
- Two cameras, mounted at opposite table corners.

**Mission types**
- `place_board` — pick a board from a staging pose, place it onto the
  batten frame on the table.
- `staple_line` — trace a straight-line path (e.g. along a board/frame
  edge) and staple at intervals along it.

**Mission source**
- Missions arrive from FES pre-ordered, each already assigned to a
  specific robot. This project does **not** implement scheduling —
  only mission execution, coordination, and verification.

**Geometric locking**
- Before starting a mission, a robot must acquire a lock on the table
  region its motion will occupy.
- If another robot holds an overlapping lock, the requesting robot
  waits until it's released.
- Locking starts coarse (fixed named zones / quadrants on the table)
  and may be refined to per-motion swept-volume regions later.

**Inspection loop**
- On mission completion, both corner cameras capture a snapshot.
- Snapshots are handed to an FES-side inspection step (stubbed in this
  project — see [Status](#status)).
- A failed inspection triggers a cell-wide stop.

## Status

- [ ] ROS2 workspace scaffold (packages, mission action interface).
- [ ] Four-arm cell description (URDF/xacro) + Gazebo world.
- [ ] `place_board` / `staple_line` mission execution via MoveIt2.
- [ ] Lock manager (coarse zone locking).
- [ ] Corner cameras + snapshot-on-mission-end.
- [ ] Stubbed FES inspection callback + cell-wide e-stop.

## Next Step
BlenderProc can load a URDF directly (bproc.loader.load_urdf(...)), which means you can reuse the same robot/table/frame/board description files you're already building for Gazebo. At each mission-complete event, you:

 - Read the joint angles + free-body poses from your ROS2 log/topic at that timestamp.
 - Set those same values on the BlenderProc-loaded URDF/objects.
 - Render with Cycles → get a photorealistic PNG + optional auto-generated labels (segmentation, bounding boxes).
