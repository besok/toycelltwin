"""
ToyCellTwin - cell builder
Builds a table (thin box) with two KUKA iiwa14 arms welded on opposite
long edges, facing each other across the table.

All units are meters / kilograms (SI), per Drake convention.
"""
from pydrake.math import RigidTransform, RollPitchYaw
from pydrake.multibody.plant import AddMultibodyPlantSceneGraph
from pydrake.multibody.parsing import Parser
from pydrake.systems.framework import DiagramBuilder

# ---- Table dimensions (meters) ----
TABLE_LENGTH = 1.2   # along x-axis (the direction the arms face each other)
TABLE_WIDTH = 0.7    # along y-axis
TABLE_THICKNESS = 0.05
TABLE_TOP_HEIGHT = 0.85  # standard-ish workbench height, world frame z of table TOP

IIWA_URL = "package://drake_models/iiwa_description/urdf/iiwa14_polytope_collision.urdf"


def make_table_sdf(length=TABLE_LENGTH, width=TABLE_WIDTH, thickness=TABLE_THICKNESS,
                    top_height=TABLE_TOP_HEIGHT):
    """Return an inline SDF string for a simple thin-box table, static (zero mass).

    The <static>true</static> tag makes SDFormat auto-weld the model to the
    world at the pose given below (link origin = box geometric center), so we
    place the pose here directly instead of welding again in Python.
    """
    center_z = top_height - thickness / 2
    return f"""
    <?xml version="1.0"?>
    <sdf version="1.7">
      <model name="assembly_table">
        <static>true</static>
        <pose>0 0 {center_z} 0 0 0</pose>
        <link name="table_top">
          <visual name="visual">
            <geometry>
              <box>
                <size>{length} {width} {thickness}</size>
              </box>
            </geometry>
            <material>
              <diffuse>0.55 0.4 0.25 1.0</diffuse>
            </material>
          </visual>
          <collision name="collision">
            <geometry>
              <box>
                <size>{length} {width} {thickness}</size>
              </box>
            </geometry>
          </collision>
        </link>
      </model>
    </sdf>
    """


def build_cell(time_step: float = 0.0):
    """Builds a diagram with: a table + two iiwa14 arms facing each other
    across the table's long axis. Returns (builder, plant, scene_graph, arm_indices)."""
    builder = DiagramBuilder()
    plant, scene_graph = AddMultibodyPlantSceneGraph(builder, time_step=time_step)
    parser = Parser(plant)

    # --- Table ---
    # <static>true</static> + <pose> in the SDF already welds/places the table
    # relative to the world, so no manual WeldFrames call is needed here.
    table_model = parser.AddModelsFromString(make_table_sdf(), "sdf")[0]

    # --- Arm 1: mounted at -x end of table, facing +x (toward the other arm) ---
    arm1 = parser.AddModelsFromUrl(IIWA_URL)[0]
    plant.RenameModelInstance(arm1, "iiwa_left")
    X_WArm1 = RigidTransform(
        RollPitchYaw(0, 0, 0),  # default orientation: arm faces +x already
        [-TABLE_LENGTH / 2 - 0.05, 0, TABLE_TOP_HEIGHT],
    )
    plant.WeldFrames(plant.world_frame(), plant.GetFrameByName("base", arm1), X_WArm1)

    # --- Arm 2: mounted at +x end of table, rotated 180 deg to face -x
    #     (i.e. facing arm 1, across the table) ---
    arm2 = parser.AddModelsFromUrl(IIWA_URL)[0]
    plant.RenameModelInstance(arm2, "iiwa_right")
    X_WArm2 = RigidTransform(
        RollPitchYaw(0, 0, 3.14159265),  # yaw 180 deg
        [TABLE_LENGTH / 2 + 0.05, 0, TABLE_TOP_HEIGHT],
    )
    plant.WeldFrames(plant.world_frame(), plant.GetFrameByName("base", arm2), X_WArm2)

    plant.Finalize()

    return builder, plant, scene_graph, {"table": table_model, "left": arm1, "right": arm2}


def visualize():
    """Opens an interactive Meshcat view of the cell in your browser.
    Run this and open the printed URL (usually http://localhost:7000)."""
    from pydrake.geometry import StartMeshcat
    from pydrake.visualization import AddDefaultVisualization

    meshcat = StartMeshcat()
    builder, plant, scene_graph, models = build_cell()
    AddDefaultVisualization(builder=builder, meshcat=meshcat)

    diagram = builder.Build()
    context = diagram.CreateDefaultContext()
    diagram.ForcedPublish(context)  # push the current (default) pose to the browser

    print("\nOpen the URL above in your browser to see the cell.")
    input("Press Enter here to exit...\n")


if __name__ == "__main__":
    import sys

    if "--visualize" in sys.argv:
        visualize()
    else:
        builder, plant, scene_graph, models = build_cell()
        print("Plant finalized OK.")
        print("Total generalized positions (should be 14, 7 per arm):", plant.num_positions())
        print("Model instances:", {k: int(v) for k, v in models.items()})
        print("Table top world height (m):", TABLE_TOP_HEIGHT)
        print("Table length x width x thickness (m):",
              TABLE_LENGTH, "x", TABLE_WIDTH, "x", TABLE_THICKNESS)
        print("\nTip: run with --visualize to open an interactive Meshcat view.")