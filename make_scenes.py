
import bpy
import os
from mathutils import Vector

OUT = os.path.abspath("scenes")
os.makedirs(OUT, exist_ok=True)

def material(name, color, glow=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    if glow:
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m

blue = material("Hero blue", (0.02, 0.18, 0.8))
skin = material("Skin", (0.75, 0.43, 0.25))
black = material("Dark clothes", (0.015, 0.02, 0.04))
yellow = material("Windows", (1, 0.55, 0.04), 2)
red = material("Red", (0.8, 0.015, 0.02), 1)
ground = material("Road", (0.045, 0.055, 0.09))
white = material("Paper", (0.9, 0.88, 0.75))

def cube(name, loc, size, mat, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = size
    bpy.ops.object.transform_apply(
        location=False, rotation=False, scale=True
    )
    obj.data.materials.append(mat)

    if bevel:
        mod = obj.modifiers.new("Rounded edges", "BEVEL")
        mod.width = bevel
        mod.segments = 2

    return obj

def person(x, y, shirt):
    cube("Body", (x, y, 1.25), (0.8, 0.45, 1.1), shirt, 0.05)
    cube("Head", (x, y, 2.05), (0.7, 0.65, 0.7), skin, 0.07)
    cube("Hair", (x, y, 2.4), (0.72, 0.67, 0.2), black)
    cube("Left leg", (x-0.2, y, 0.45), (0.25, 0.3, 0.8), black)
    cube("Right leg", (x+0.2, y, 0.45), (0.25, 0.3, 0.8), black)
    cube("Left eye", (x-0.14, y-0.33, 2.1),
         (0.07, 0.025, 0.08), black)
    cube("Right eye", (x+0.14, y-0.33, 2.1),
         (0.07, 0.025, 0.08), black)

def make_scene(index):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 480
    scene.render.resolution_y = 854
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "Standard"

    if scene.world is None:
        scene.world = bpy.data.worlds.new("Night world")

    scene.world.color = (0.01, 0.015, 0.04)

    cube("Ground", (0, 0, -0.2), (24, 28, 0.4), ground)
    cube("Street", (0, -1, 0.03), (5, 24, 0.12), black)

    for y in range(-10, 12, 4):
        cube("Road line", (0, y, 0.1), (0.12, 1.4, 0.02), white)

    for x, y, h in [
        (-5, 5, 4),
        (5, 7, 5),
        (-6, -1, 3),
        (6, -2, 4)
    ]:
        cube("House", (x, y, h/2), (3, 3, h), black)

        for wx in [-0.8, 0.8]:
            for wz in [0.9, 2.1]:
                if wz < h:
                    cube(
                        "Window",
                        (x+wx, y-1.52, wz),
                        (0.42, 0.04, 0.55),
                        yellow
                    )

    if index == 0:
        person(0, -4, blue)
        cube("Street sign", (-2, -3, 2), (0.12, 0.12, 3), white)
        cube("Sign", (-2, -3, 3.4), (1.6, 0.15, 0.6), red)

    elif index == 1:
        person(-1, -3, blue)
        cube("Mysterious note", (1, -2, 1.6),
             (1.5, 0.08, 1.2), white)
        cube("Red seal", (1, -2.06, 1.65),
             (0.25, 0.05, 0.25), red)

    elif index == 2:
        person(-1, -3, blue)
        person(2, 2, black)
        cube("Lamp post", (0, 1, 2.5), (0.18, 0.18, 5), white)
        cube("Lamp", (0, 1, 5.1), (0.7, 0.7, 0.35), yellow)

    elif index == 3:
        person(-2, -3, blue)
        cube("Train", (1, 3, 1.8), (9, 2.4, 2.8), red, 0.1)

        for x in [-2, 0, 2, 4]:
            cube("Train window", (x, 1.77, 2.2),
                 (1.2, 0.06, 1.1), yellow)

    else:
        person(0, -3, blue)
        cube("Door", (0, 2, 1.5), (2.2, 0.18, 3), black)
        cube("Door light", (0, 1.88, 2.4),
             (0.18, 0.05, 0.18), yellow)
        cube("Final note", (2, -1, 1.5),
             (1.3, 0.06, 1.4), white)

    bpy.ops.object.camera_add(location=(0, -13, 7.2))
    camera = bpy.context.object

    target = Vector((0, 0, 1.7))
    camera.rotation_euler = (
        target - camera.location
    ).to_track_quat("-Z", "Y").to_euler()

    camera.data.lens = 38
    scene.camera = camera

    bpy.ops.object.light_add(type="AREA", location=(0, -5, 9))
    light = bpy.context.object
    light.data.energy = 1500
    light.data.shape = "DISK"
    light.data.size = 8

    scene.render.filepath = os.path.join(
        OUT, f"scene_{index}.png"
    )

    bpy.ops.render.render(write_still=True)

for i in range(5):
    make_scene(i)

print("All 3D scenes created!")

