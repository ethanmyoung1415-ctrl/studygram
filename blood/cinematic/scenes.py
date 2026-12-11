"""Blender teaching models for the first two Blood reels."""
import json
import math
from pathlib import Path
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

OUT = Path(sys.argv[sys.argv.index("--") + 1])
OUT.mkdir(parents=True, exist_ok=True)


def material(name, color, roughness=0.36):
    result = bpy.data.materials.new(name)
    result.use_nodes = True
    shader = result.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = roughness
    return result


def smooth(obj, name, mat):
    obj.name = name
    obj.data.materials.append(mat)
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    return obj


def ball(name, location, scale, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=location)
    obj = bpy.context.object
    obj.scale = scale
    return smooth(obj, name, mat)


def cylinder(name, center, radius, height, mat):
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=radius, depth=height,
                                      location=(0, 0, center))
    obj = bpy.context.object
    modifier = obj.modifiers.new("Rounded edge", "BEVEL")
    modifier.width = min(.055, height * .2)
    modifier.segments = 3
    obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return smooth(obj, name, mat)


def ring(name, location, radius, thickness, mat):
    bpy.ops.mesh.primitive_torus_add(location=location, major_radius=radius,
                                    minor_radius=thickness, major_segments=64)
    return smooth(bpy.context.object, name, mat)


def red_cell(location, rotation, scale, mat):
    profile = [(0, .10), (.28, .105), (.55, .16), (.76, .23), (.90, .23),
               (1, .13), (1.02, 0), (1, -.13), (.90, -.23), (.76, -.23),
               (.55, -.16), (.28, -.105), (0, -.10)]
    vertices = [(radius * math.cos(k * math.tau / 64), radius * math.sin(k * math.tau / 64), z)
                for radius, z in profile for k in range(64)]
    faces = [(j * 64 + k, j * 64 + (k + 1) % 64,
              (j + 1) * 64 + (k + 1) % 64, (j + 1) * 64 + k)
             for j in range(len(profile) - 1) for k in range(64)]
    mesh = bpy.data.meshes.new("Biconcave profile")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("Red blood cell", mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = rotation
    obj.scale = (scale,) * 3
    smooth(obj, "Red blood cell", mat)


def setup(camera_location, target, scale):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = False
    scene.render.resolution_x = 540
    scene.render.resolution_y = 696
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes["Background"]
    background.inputs[0].default_value = (.021, .032, .051, 1)
    background.inputs[1].default_value = .55
    bpy.ops.object.camera_add(location=camera_location)
    camera = bpy.context.object
    camera.rotation_euler = (Vector(target) - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = scale
    scene.camera = camera
    for location, power, color in [
        ((-3, -4, 5), 650, (1, .78, .66)),
        ((4, 2, 4), 950, (.50, .79, 1)),
        ((2, -4, .5), 170, (.74, .87, 1)),
    ]:
        bpy.ops.object.light_add(type="AREA", location=location)
        light = bpy.context.object
        light.data.energy, light.data.color, light.data.shape, light.data.size = power, color, "DISK", 4
        light.rotation_euler = (Vector(target) - light.location).to_track_quat("-Z", "Y").to_euler()
    return scene


def save(scene, name, anchors):
    bpy.context.view_layer.update()
    coordinates = {}
    for label, point in anchors.items():
        p = world_to_camera_view(scene, scene.camera, Vector(point))
        coordinates[label] = [p.x, 1 - p.y]
    scene.render.filepath = str(OUT / f"{name}.png")
    bpy.ops.render.render(write_still=True)
    (OUT / f"{name}.json").write_text(json.dumps(coordinates))


def samples():
    for phase in ("whole", "layers"):
        scene = setup((4, -10, 3.8), (0, 0, 2.1), 5.6)
        red = material("Packed red cells", (.45, .012, .027))
        amber = material("Plasma", (.79, .42, .058))
        ivory = material("Buffy coat", (.91, .84, .56))
        metal = material("Tube rim", (.29, .45, .54))
        ring("Tube rim", (0, 0, 4.30), .53, .035, metal)
        ring("Base rim", (0, 0, .20), .53, .036, metal)
        for x in (-.53, .53):
            bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=.024, depth=4.10, location=(x, 0, 2.25))
            smooth(bpy.context.object, "Sample tube outline", metal)
        if phase == "whole":
            cylinder("Whole blood", 2.15, .495, 3.90, red)
            save(scene, phase, {"Whole blood": (0, -.48, 2.35)})
        else:
            cylinder("Packed red cells", 1.10, .495, 1.76, red)
            cylinder("Buffy coat", 2.01, .495, .06, ivory)
            cylinder("Plasma", 3.06, .495, 2.04, amber)
            save(scene, phase, {"Plasma": (0,-.48,3.22), "Buffy coat": (0,-.48,2.01),
                                "Packed red cells": (0,-.48,1.30),
                                "Top": (0,-.49,4.08), "Boundary": (0,-.49,1.98),
                                "Bottom": (0,-.49,.22)})


def cells():
    for phase in ("shape", "oxygen", "delivery"):
        scene = setup((0, -7, 4.8), (0, 0, 0), 6.1)
        red = material("Erythrocyte membrane", (.63, .022, .047))
        cyan = material("Oxygen marker", (.055, .62, .84), .28)
        red_cell((0, 0, 0), (.18, .20, .0), 1.48, red)
        red_cell((-1.30, .5, -.42), (-.32, .71, -.2), .70, red)
        red_cell((1.36, .62, -.49), (.32, -.45, .4), .77, red)
        if phase == "shape":
            save(scene, phase, {"Thin center": (0, 0, .14), "Thicker rim": (.92,-.68,.32)})
        else:
            if phase == "oxygen":
                positions = [(-.55,-.22,.53), (.48,-.30,.51), (-.25,.56,.53), (.50,.43,.55)]
            else:
                positions = [(1.17,-.27,.59), (1.61,-.20,.56), (2.10,-.13,.52), (2.55,-.06,.47)]
            for x, y, z in positions:
                ball("Oxygen molecule", (x-.08,y,z), (.106,.106,.106), cyan)
                ball("Oxygen molecule", (x+.08,y,z), (.106,.106,.106), cyan)
            label = "Oxygen carried by hemoglobin" if phase == "oxygen" else "Oxygen toward nearby cells"
            save(scene, phase, {label: positions[1]})


samples()
cells()
