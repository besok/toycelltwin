"""
ToyCellTwin - offscreen render
Renders a static RGB image of the cell (table + two iiwa14 arms) using
Drake's built-in VTK offscreen renderer. Saves a PNG for quick visual
inspection (useful when there's no interactive display / Meshcat browser
available, e.g. headless dev boxes or CI).
"""
import sys
import os
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
from build_cell import build_cell  # noqa: E402

from pydrake.geometry import (
    MakeRenderEngineVtk,
    RenderEngineVtkParams,
    ClippingRange,
    ColorRenderCamera,
    DepthRenderCamera,
    DepthRange,
    RenderCameraCore,
)
from pydrake.systems.sensors import CameraInfo, RgbdSensor
from pydrake.math import RigidTransform, RollPitchYaw, RotationMatrix
from pydrake.systems.framework import DiagramBuilder


RENDERER_NAME = "vtk_renderer"


def add_camera(builder, plant, scene_graph, X_WCamera, width=960, height=720, fov_y=0.9):
    scene_graph.AddRenderer(RENDERER_NAME, MakeRenderEngineVtk(RenderEngineVtkParams()))

    intrinsics = CameraInfo(width=width, height=height, fov_y=fov_y)
    clipping = ClippingRange(near=0.05, far=10.0)
    core = RenderCameraCore(RENDERER_NAME, intrinsics, clipping, RigidTransform())
    color_camera = ColorRenderCamera(core, show_window=False)
    depth_camera = DepthRenderCamera(core, DepthRange(0.05, 10.0))

    sensor = builder.AddSystem(
        RgbdSensor(
            parent_id=scene_graph.world_frame_id(),
            X_PB=X_WCamera,
            color_camera=color_camera,
            depth_camera=depth_camera,
        )
    )
    builder.Connect(
        scene_graph.get_query_output_port(),
        sensor.query_object_input_port(),
    )
    return sensor


def look_at(camera_pos, target_pos):
    """Build a RigidTransform placing a camera at camera_pos, looking at target_pos,
    with a roughly upright orientation (Drake camera convention: +z out of lens,
    +x right, +y down in image space -- we build it via a simple look-at basis)."""
    camera_pos = np.array(camera_pos, dtype=float)
    target_pos = np.array(target_pos, dtype=float)
    z_axis = target_pos - camera_pos
    z_axis /= np.linalg.norm(z_axis)
    world_up = np.array([0.0, 0.0, 1.0])
    x_axis = np.cross(z_axis, world_up)
    x_axis /= np.linalg.norm(x_axis)
    y_axis = np.cross(z_axis, x_axis)
    R = np.column_stack((x_axis, y_axis, z_axis))
    return RigidTransform(RotationMatrix(R), camera_pos)


def main(out_path="render.png"):
    builder, plant, scene_graph, models = build_cell()

    # Camera: a bit above and to the side, looking down at the table/cell center.
    X_WCamera = look_at(camera_pos=[1.6, -1.8, 1.6], target_pos=[0.0, 0.0, 0.9])
    sensor = add_camera(builder, plant, scene_graph, X_WCamera)

    diagram = builder.Build()
    context = diagram.CreateDefaultContext()

    sensor_context = sensor.GetMyContextFromRoot(context)
    color_image = sensor.color_image_output_port().Eval(sensor_context)
    rgb = np.array(color_image.data)[:, :, :3]  # drop alpha

    Image.fromarray(rgb).save(out_path)
    print(f"Saved render to {out_path}, shape={rgb.shape}")


if __name__ == "__main__":
    main(os.path.join(os.path.dirname(__file__), "..", "render.png"))