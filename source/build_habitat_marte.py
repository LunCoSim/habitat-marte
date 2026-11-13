"""Build the Habitat Marte visual study and export a LunCoSim-ready GLB.

Run with: blender --background --python source/build_habitat_marte.py
Blender's native scene is Z-up; the GLB exporter writes the standard Y-up,
metre-scale glTF representation consumed by LunCoSim.
"""

import math
import os
import random
from pathlib import Path

import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "assets" / "habitat_marte.glb"
BLEND = ROOT / "source" / "habitat_marte.blend"
RENDER = ROOT / "renders" / "habitat_marte_blender_preview.png"
PARTS = ROOT / "assets" / "habitat_parts"
random.seed(20261112)


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.materials, bpy.data.curves, bpy.data.meshes,
                       bpy.data.cameras, bpy.data.lights, bpy.data.images):
        for item in list(datablocks):
            if item.users == 0:
                datablocks.remove(item)


def material(name, color, metallic=0.0, roughness=0.72, alpha=1.0,
             emission=None, emission_strength=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, alpha)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, alpha)
    p.inputs["Metallic"].default_value = metallic
    p.inputs["Roughness"].default_value = roughness
    p.inputs["Alpha"].default_value = alpha
    if emission is not None:
        p.inputs["Emission Color"].default_value = (*emission, 1.0)
        p.inputs["Emission Strength"].default_value = emission_strength
    if alpha < 1.0:
        m.surface_render_method = "DITHERED"
    return m


def put_material(obj, m):
    if m:
        obj.data.materials.clear()
        obj.data.materials.append(m)
    return obj


def finish_mesh(obj, bevel=0.0, smooth=False):
    if bevel > 0:
        mod = obj.modifiers.new("Soft manufactured edges", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        mod.limit_method = "ANGLE"
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=mod.name)
    if smooth and obj.type == "MESH":
        for face in obj.data.polygons:
            face.use_smooth = True
    return obj


def box(name, location, dimensions, m, bevel=0.04, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.location = location
    obj.rotation_euler = rotation
    put_material(obj, m)
    return finish_mesh(obj, min(bevel, min(dimensions) * 0.45))


def sphere(name, location, scale, m, segments=16, rings=10):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings,
                                         radius=1, location=(0, 0, 0))
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.location = location
    put_material(obj, m)
    return finish_mesh(obj, smooth=True)


def cylinder(name, location, radius, depth, m, vertices=24,
             rotation=(0, 0, 0), bevel=0.025):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius,
                                         depth=depth, location=(0, 0, 0))
    obj = bpy.context.object
    obj.name = name
    obj.location = location
    obj.rotation_euler = rotation
    put_material(obj, m)
    return finish_mesh(obj, min(bevel, radius * 0.35, depth * 0.2), smooth=True)


def beam(name, a, b, radius, m, vertices=10):
    start, end = Vector(a), Vector(b)
    delta = end - start
    obj = cylinder(name, (start + end) * 0.5, radius, delta.length, m,
                   vertices=vertices)
    obj.rotation_euler = delta.to_track_quat("Z", "Y").to_euler()
    return obj


def curve_tube(name, points, radius, m, cyclic=False, resolution=1):
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = "3D"
    data.resolution_u = resolution
    data.bevel_depth = radius
    data.bevel_resolution = 1
    spline = data.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for point, co in zip(spline.points, points):
        point.co = (*co, 1.0)
    spline.use_cyclic_u = cyclic
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    put_material(obj, m)
    return obj


def text_mesh(name, body, location, size, m, rotation=(math.pi / 2, 0, 0),
              align="CENTER", extrude=0.004):
    data = bpy.data.curves.new(name, "FONT")
    data.body = body
    data.size = size
    data.align_x = align
    data.align_y = "CENTER"
    data.extrude = extrude
    data.bevel_depth = 0.0015
    data.bevel_resolution = 1
    font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    if os.path.exists(font_path):
        data.font = bpy.data.fonts.load(font_path)
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = rotation
    put_material(obj, m)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.convert(target="MESH")
    obj = bpy.context.object
    obj.name = name
    return obj


def noise_grid(size, cells, rng):
    return [[rng.random() for _ in range(cells)] for _ in range(cells)]


def sample_tile(grid, u, v):
    n = len(grid)
    x, y = (u % 1.0) * n, (v % 1.0) * n
    ix, iy = int(x), int(y)
    fx, fy = x - ix, y - iy
    fx = fx * fx * (3 - 2 * fx)
    fy = fy * fy * (3 - 2 * fy)
    a, b = grid[iy][ix], grid[iy][(ix + 1) % n]
    c, d = grid[(iy + 1) % n][ix], grid[(iy + 1) % n][(ix + 1) % n]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def regolith_texture():
    rng = random.Random(82173)
    grids = [noise_grid(512, n, rng) for n in (9, 27, 91)]
    width = height = 512
    image = bpy.data.images.new("Semi-arid regolith • baked color", width, height,
                                alpha=False, float_buffer=False)
    pixels = [0.0] * (width * height * 4)
    for y in range(height):
        v = y / height
        for x in range(width):
            u = x / width
            low = sample_tile(grids[0], u, v)
            mid = sample_tile(grids[1], u, v)
            fine = sample_tile(grids[2], u, v)
            # Keep broad color drift subtle: large dark patches looked like
            # painted pools at simulator overview scale. The fine noise still
            # breaks up the soil without competing with the architecture.
            value = (low - 0.5) * 0.045 + (mid - 0.5) * 0.045 + (fine - 0.5) * 0.028
            i = (y * width + x) * 4
            pixels[i:i + 4] = (max(0.0, 0.43 + value),
                               max(0.0, 0.17 + value * 0.50),
                               max(0.0, 0.065 + value * 0.24), 1.0)
    image.pixels.foreach_set(pixels)
    image.pack()
    return image


def ground_material(image):
    m = bpy.data.materials.new("Lateritic soil | baked semi-arid texture")
    m.diffuse_color = (0.40, 0.17, 0.08, 1)
    m.use_nodes = True
    nodes = m.node_tree.nodes
    shader = nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = 0.94
    tex = nodes.new("ShaderNodeTexImage")
    tex.name = "Packed regolith color"
    tex.image = image
    tex.interpolation = "Linear"
    m.node_tree.links.new(tex.outputs["Color"], shader.inputs["Base Color"])
    return m


def terrain_surface(m):
    nx, ny = 64, 48
    verts, faces = [], []
    for j in range(ny + 1):
        y = -15 + 30 * j / ny
        for i in range(nx + 1):
            x = -20 + 40 * i / nx
            edge = max(abs(x) / 20, abs(y) / 15)
            ripple = 0.040 * math.sin(x * 0.68 + y * 0.32) * math.cos(y * 0.53)
            ripple += 0.022 * math.sin(x * 1.7 - y * 1.15)
            rim = max(0.0, edge - 0.55) ** 1.5 * 0.34
            height = 0.96 + ripple + rim
            # Keep the central compound pad nearly level beneath buildings.
            flat = max(0.0, 1.0 - max(abs(x) / 15.2, abs(y) / 9.5))
            height = height * (1 - flat) + 0.96 * flat
            # Keep the visual regolith just above the hidden flat-site collider.
            # The renderer can otherwise expose the collider's blue material
            # anywhere the rolling surface dips below its y=0.96 contact plane.
            height = max(0.97, height)
            verts.append((x, y, height))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            b = a + 1
            d = a + (nx + 1)
            c = d + 1
            faces.append((a, b, c, d))
    mesh = bpy.data.meshes.new("Diorama terrain grid")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("Caatinga ground | softly rolling laterite", mesh)
    bpy.context.collection.objects.link(obj)
    put_material(obj, m)
    uv = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        for loop_index in poly.loop_indices:
            vi = mesh.loops[loop_index].vertex_index
            x, y, _ = verts[vi]
            uv.data[loop_index].uv = ((x + 20) / 40, (y + 15) / 30)
    for poly in mesh.polygons:
        poly.use_smooth = True
    return obj


def module(name, center, footprint, height, wall, trim, roof, label):
    x, y = center
    w, d = footprint
    z0 = 0.91
    box(f"{name} | raised foundation", (x, y, z0 + 0.16),
        (w + 0.28, d + 0.25, 0.32), foundation)
    box(f"{name} | insulated modular shell", (x, y, z0 + 0.32 + height / 2),
        (w, d, height), wall, 0.09)
    front = y - d / 2 - 0.06
    box(f"{name} | lower belt", (x, y, z0 + 0.55), (w + 0.04, d + 0.10, 0.16), trim)
    box(f"{name} | roof cap", (x, y, z0 + 0.32 + height + 0.12),
        (w + 0.34, d + 0.34, 0.24), roof, 0.06)
    # Distinct ribs make the modular construction read at normal zoom.
    for side in (-1, 1):
        xx = x + side * (w / 2 - 0.12)
        box(f"{name} | corner frame {side}",
            (xx, front - 0.03, z0 + 0.32 + height / 2),
            (0.13, 0.11, height - 0.08), trim, 0.025)
    for i in range(1, int(w // 1.35) + 1):
        xx = x - w / 2 + i * w / (int(w // 1.35) + 1)
        box(f"{name} | facade rib {i}", (xx, front - 0.025, z0 + 0.32 + height / 2),
            (0.055, 0.07, height - 0.12), trim, 0.015)
    # Front windows with deep trim and a readable cool tint.
    window_count = max(1, int(w // 2.4))
    for i in range(window_count):
        xx = x - (window_count - 1) * 1.28 / 2 + i * 1.28
        zc = z0 + 1.94
        box(f"{name} | window frame {i+1}", (xx, front - 0.045, zc),
            (1.12, 0.12, 0.86), trim, 0.07)
        box(f"{name} | glazed window {i+1}", (xx, front - 0.115, zc),
            (0.91, 0.045, 0.62), glass_blue, 0.025)
        box(f"{name} | window mullion {i+1}", (xx, front - 0.148, zc),
            (0.035, 0.03, 0.61), silver, 0.008)
    # Main door, recessed frame, access step and lamp.
    dx = x + w * 0.31
    box(f"{name} | door surround", (dx, front - 0.065, z0 + 1.42),
        (1.18, 0.16, 2.48), trim, 0.035)
    box(f"{name} | pressure door", (dx, front - 0.16, z0 + 1.40),
        (0.91, 0.08, 2.20), red_orange, 0.045)
    box(f"{name} | door window", (dx, front - 0.212, z0 + 1.88),
        (0.36, 0.025, 0.55), glass_blue, 0.02)
    cylinder(f"{name} | door porthole bezel", (dx, front - 0.24, z0 + 1.87),
             0.24, 0.035, silver, vertices=32, rotation=(math.pi / 2, 0, 0))
    cylinder(f"{name} | door porthole glass", (dx, front - 0.264, z0 + 1.87),
             0.17, 0.025, glass_blue, vertices=32, rotation=(math.pi / 2, 0, 0))
    box(f"{name} | entry landing", (dx, front - 0.72, z0 + 0.16),
        (1.75, 1.12, 0.16), silver, 0.035)
    # High-contrast facility plaque on the front wall.
    plaque_y = front - 0.10
    box(f"{name} | identity plaque", (x - w * 0.20, plaque_y, z0 + height - 0.48),
        (min(w * 0.52, 3.9), 0.10, 0.54), graphite, 0.025)
    text_mesh(f"{name} | identity lettering", label,
              (x - w * 0.20, plaque_y - 0.062, z0 + height - 0.48),
              min(0.31, 2.6 / max(len(label), 8) * 7), ivory,
              extrude=0.002)
    # Roof vents and a small service cabinet.
    for i in range(3):
        xx = x - w * 0.24 + i * w * 0.22
        box(f"{name} | rooftop vent {i+1}",
            (xx, y + d * 0.19, z0 + 0.32 + height + 0.36),
            (0.65, 0.56, 0.26), silver, 0.035)
        box(f"{name} | vent grille {i+1}",
            (xx, y + d * 0.19 - 0.29, z0 + 0.32 + height + 0.36),
            (0.44, 0.025, 0.12), graphite, 0.01)
    return {"x": x, "y": y, "w": w, "d": d, "h": height,
            "z0": z0, "front": front, "door_x": dx}


def greenhouse(center):
    x, y = center
    w, d = 6.4, 5.6
    floor = 0.94
    base_z = floor + 0.12
    base = box("BioHabitat | low raised curb", (x, y, base_z),
               (w + 0.32, d + 0.28, 0.24), foundation, 0.06)
    box("BioHabitat | interior floor", (x, y, floor + 0.25),
        (w, d, 0.10), concrete, 0.025)
    # Arched polycarbonate tunnel: a single thin shell with deep blue-green ribs.
    arch_w, arch_h = w / 2, 2.65
    cross = 32
    longitudinal = 8
    verts, faces = [], []
    for j in range(longitudinal + 1):
        yy = y - d / 2 + d * j / longitudinal
        for i in range(cross + 1):
            t = math.pi * i / cross
            xx = x + arch_w * math.cos(t)
            zz = floor + 0.34 + arch_h * math.sin(t)
            verts.append((xx, yy, zz))
    for j in range(longitudinal):
        for i in range(cross):
            a = j * (cross + 1) + i
            b = a + 1
            c = b + cross + 1
            dd = a + cross + 1
            faces.append((a, b, c, dd))
    mesh = bpy.data.meshes.new("BioHabitat curved glazing")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    shell = bpy.data.objects.new("BioHabitat | translucent arched envelope", mesh)
    bpy.context.collection.objects.link(shell)
    put_material(shell, greenhouse_glass)
    for poly in mesh.polygons:
        poly.use_smooth = True
    for j in range(7):
        yy = y - d * 0.48 + d * 0.16 * j
        pts = []
        for i in range(25):
            t = math.pi * i / 24
            pts.append((x + (arch_w - 0.05) * math.cos(t), yy,
                        floor + 0.34 + (arch_h - 0.04) * math.sin(t)))
        curve_tube(f"BioHabitat | galvanized arch rib {j+1}", pts, 0.075, teal_frame)
    # Ground sill and glazed entrance on the front-facing end.
    front = y - d / 2 - 0.03
    for side in (-1, 1):
        xx = x + side * (arch_w - 0.12)
        box(f"BioHabitat | door jamb {side}", (xx, front, floor + 1.35),
            (0.17, 0.20, 2.7), teal_frame, 0.03)
    box("BioHabitat | double airlock door", (x, front - 0.025, floor + 1.29),
        (1.72, 0.06, 2.52), deep_glass, 0.035)
    box("BioHabitat | threshold", (x, front - 0.5, floor + 0.10),
        (2.4, 0.9, 0.18), silver, 0.035)
    box("BioHabitat | name panel", (x, front - 0.09, floor + 2.72),
        (3.2, 0.11, 0.62), graphite, 0.025)
    text_mesh("BioHabitat | name", "BIOHABITAT",
              (x, front - 0.155, floor + 2.72), 0.34, mint)
    # Aquaponic growing benches and leafy plants.
    for row, xx in enumerate((x - 1.55, x, x + 1.55)):
        box(f"Aquaponics bench {row+1} | frame", (xx, y + 0.18, floor + 0.92),
            (0.14, 3.7, 1.20), silver, 0.025)
        box(f"Aquaponics bench {row+1} | trough", (xx, y + 0.18, floor + 1.56),
            (0.78, 4.0, 0.20), white, 0.07)
        box(f"Aquaponics bench {row+1} | dark water channel",
            (xx, y + 0.18, floor + 1.68), (0.60, 3.78, 0.035), deep_glass, 0.015)
        for k in range(8):
            py = y - 1.45 + k * 0.45
            leafy_plant(f"Hydroponic greens {row+1}-{k+1}",
                        (xx + random.uniform(-0.18, 0.18), py, floor + 1.71),
                        scale=random.uniform(0.72, 1.0))
    # Reuse tank, plumbing and monitoring panel at the back.
    cylinder("BioHabitat | aquaculture tank", (x + 2.43, y + 1.93, floor + 0.78),
             0.53, 1.10, deep_glass, vertices=28, bevel=0.04)
    for i in range(4):
        sphere(f"BioHabitat | fish {i+1}",
               (x + 2.39 + random.uniform(-0.25, 0.25),
                y + 1.93 + random.uniform(-0.22, 0.22),
                floor + 0.45 + i * 0.16), (0.13, 0.07, 0.065), gold, 12, 8)
    box("BioHabitat | sensor console", (x - 2.45, y + 2.05, floor + 1.1),
        (0.46, 0.38, 1.15), white)
    box("BioHabitat | console screen", (x - 2.45, y + 1.84, floor + 1.34),
        (0.32, 0.025, 0.24), mint, 0.015)
    curve_tube("BioHabitat | nutrient return line", [
        (x + 2.42, y + 1.8, floor + 1.42),
        (x + 2.0, y + 1.8, floor + 1.72),
        (x + 1.55, y + 1.55, floor + 1.72),
        (x + 0.2, y + 1.55, floor + 1.72)], 0.045, yellow)
    return base


def leafy_plant(name, base, scale=1.0):
    x, y, z = base
    height = 0.5 * scale
    cylinder(f"{name} | stem", (x, y, z + height * 0.44),
             0.045 * scale, height * 0.78, leaf_stem, vertices=8, bevel=0.005)
    for i in range(5):
        angle = i * 2.399 + random.uniform(-0.12, 0.12)
        reach = random.uniform(0.18, 0.33) * scale
        zz = z + random.uniform(0.20, 0.52) * scale
        loc = (x + math.cos(angle) * reach * 0.58,
               y + math.sin(angle) * reach * 0.58,
               zz)
        leaf = sphere(f"{name} | leaf {i+1}", loc,
                      (0.075 * scale, 0.17 * scale, 0.055 * scale),
                      greens[random.randrange(len(greens))], 10, 6)
        leaf.rotation_euler[2] = angle


def xeric_cactus(name, base, height, m):
    x, y, z = base
    radius = random.uniform(0.14, 0.22)
    cylinder(f"{name} | main stem", (x, y, z + height / 2), radius, height,
             m, vertices=12, bevel=0.03)
    for side in (-1, 1):
        arm_z = z + height * random.uniform(0.45, 0.68)
        xx = x + side * random.uniform(0.32, 0.46)
        beam(f"{name} | branch {side}", (x, y, arm_z),
             (xx, y, arm_z + 0.06), radius * 0.62, m, vertices=9)
        beam(f"{name} | branch tip {side}", (xx, y, arm_z + 0.06),
             (xx, y, arm_z + height * 0.22), radius * 0.62, m, vertices=9)
    for i in range(4):
        zpin = z + height * (0.22 + 0.16 * i)
        beam(f"{name} | pale spine {i}",
             (x - radius * 1.1, y - 0.02, zpin),
             (x - radius * 1.55, y - 0.02, zpin + 0.08), 0.012, straw, 6)


def boulder(name, location, scale, m):
    obj = sphere(name, location, scale, m, segments=12, rings=7)
    obj.rotation_euler = (random.uniform(-0.3, 0.3),
                          random.uniform(-0.4, 0.4),
                          random.uniform(0, math.tau))
    return obj


def solar_panel(name, center, size=(2.35, 1.38), tilt=0.38):
    x, y, z = center
    rot = (tilt, 0, 0)
    box(f"{name} | alloy tray", (x, y, z), (size[0], size[1], 0.12),
        silver, 0.035, rot)
    box(f"{name} | photovoltaic glass", (x, y, z + 0.085),
        (size[0] - 0.12, size[1] - 0.12, 0.035), solar_blue, 0.015, rot)
    # Fine silver cell grid sits just proud of the blue glass.
    for i in range(1, 5):
        xx = x - size[0] / 2 + i * size[0] / 5
        box(f"{name} | vertical cell divider {i}", (xx, y, z + 0.11),
            (0.018, size[1] - 0.14, 0.018), solar_grid, 0.004, rot)
    for j in range(1, 3):
        yy = y - size[1] / 2 + j * size[1] / 3
        box(f"{name} | horizontal cell divider {j}", (x, yy, z + 0.11),
            (size[0] - 0.14, 0.018, 0.018), solar_grid, 0.004, rot)
    # Two inclined rails with triangulated legs.
    for xx in (x - size[0] * 0.38, x + size[0] * 0.38):
        near = (xx, y - size[1] * 0.40, z - 0.06)
        far = (xx, y + size[1] * 0.42, z - 0.06 + size[1] * math.sin(tilt))
        beam(f"{name} | support rail", near, far, 0.045, graphite)
        beam(f"{name} | front leg", near, (xx, y - size[1] * 0.40, 1.06),
             0.055, yellow)
        beam(f"{name} | rear leg", far, (xx, y + size[1] * 0.42, 1.06),
             0.055, yellow)


def utility_rover(center):
    x, y = center
    z = 1.0
    box("Field rover | lower chassis", (x, y, z + 0.68),
        (2.9, 1.55, 0.32), graphite, 0.16)
    box("Field rover | orange instrument deck", (x, y + 0.05, z + 0.90),
        (2.45, 1.35, 0.16), red_orange, 0.07)
    box("Field rover | battery hatch", (x - 0.55, y - 0.02, z + 1.015),
        (0.78, 0.85, 0.07), silver, 0.025)
    box("Field rover | sample case", (x + 0.78, y + 0.02, z + 1.22),
        (0.70, 0.78, 0.43), yellow, 0.07)
    for side in (-1, 1):
        for j, yy in enumerate((y - 0.63, y, y + 0.63)):
            xx = x + side * 1.40
            cylinder(f"Field rover | wheel {side}-{j+1}", (xx, yy, z + 0.48),
                     0.40, 0.22, tire, vertices=20,
                     rotation=(0, math.pi / 2, 0), bevel=0.045)
            cylinder(f"Field rover | hub {side}-{j+1}",
                     (xx + side * 0.125, yy, z + 0.48), 0.17, 0.035,
                     silver, vertices=16, rotation=(0, math.pi / 2, 0), bevel=0.01)
            for lug in range(8):
                angle = lug * math.tau / 8
                box(f"Field rover | tread {side}-{j+1}-{lug}",
                    (xx + side * 0.02, yy + math.cos(angle) * 0.40,
                     z + 0.48 + math.sin(angle) * 0.40),
                    (0.23, 0.12, 0.10), tire, 0.018)
    beam("Field rover | camera mast", (x - 0.95, y - 0.4, z + 0.98),
         (x - 0.95, y - 0.4, z + 2.08), 0.04, silver)
    box("Field rover | panoramic camera", (x - 0.95, y - 0.4, z + 2.12),
        (0.34, 0.28, 0.24), graphite, 0.05)
    sphere("Field rover | camera lens", (x - 0.95, y - 0.56, z + 2.13),
           (0.09, 0.055, 0.09), glass_blue, 12, 8)
    text_mesh("Field rover | MARTE label", "HM-03",
              (x, y - 0.785, z + 0.89), 0.22, ivory,
              extrude=0.002)


def astronaut(name, base, facing=-1):
    x, y, z = base
    orange = suit_orange
    # 1.74 m simplified EVA training figure, posed to read at overview scale.
    box(f"{name} | torso", (x, y, z + 1.14), (0.52, 0.35, 0.66), orange, 0.16)
    box(f"{name} | life-support pack", (x, y + 0.22, z + 1.20),
        (0.43, 0.26, 0.57), silver, 0.08)
    sphere(f"{name} | helmet shell", (x, y, z + 1.68),
           (0.25, 0.24, 0.25), ivory, 16, 10)
    sphere(f"{name} | dark visor", (x, y - 0.205 * facing, z + 1.69),
           (0.17, 0.06, 0.13), graphite, 16, 8)
    for side in (-1, 1):
        hip = (x + side * 0.17, y, z + 0.80)
        knee = (x + side * 0.22, y - 0.04, z + 0.45)
        ankle = (x + side * 0.22, y - 0.05, z + 0.16)
        beam(f"{name} | thigh {side}", hip, knee, 0.12, orange, 12)
        beam(f"{name} | lower leg {side}", knee, ankle, 0.10, orange, 12)
        box(f"{name} | boot {side}", (ankle[0], ankle[1] - 0.05 * facing,
                                        z + 0.10), (0.28, 0.36, 0.18), graphite, 0.06)
        shoulder = (x + side * 0.28, y, z + 1.35)
        elbow = (x + side * 0.42, y - 0.02, z + 1.12)
        hand = (x + side * 0.36, y - 0.07 * facing, z + 0.94)
        beam(f"{name} | upper arm {side}", shoulder, elbow, 0.105, orange, 12)
        beam(f"{name} | forearm {side}", elbow, hand, 0.09, orange, 12)
        sphere(f"{name} | glove {side}", hand, (0.095, 0.095, 0.10), ivory, 10, 7)
    box(f"{name} | chest insignia", (x, y - 0.188 * facing, z + 1.2),
        (0.24, 0.035, 0.12), ivory, 0.025)


def comms_mast(center):
    x, y = center
    ground = 0.96
    beam("Comms mast | central pole", (x, y, ground), (x, y, 8.2), 0.085, silver, 12)
    for dx, dy in ((-0.65, -0.55), (0.65, -0.55), (0, 0.70)):
        beam("Comms mast | tripod leg", (x + dx, y + dy, ground + 0.08),
             (x, y, 3.7), 0.055, graphite, 10)
    for zz in (2.0, 4.2, 6.0, 7.5):
        cylinder(f"Comms mast | collar {zz}", (x, y, zz), 0.14, 0.12, yellow,
                 vertices=12, bevel=0.01)
    # Small dish with a feed arm, oriented toward the open sky.
    sphere("Comms mast | dish reflector", (x + 0.55, y - 0.05, 5.55),
           (0.83, 0.14, 0.72), white, 20, 12)
    cylinder("Comms mast | dish hub", (x + 0.53, y - 0.02, 5.52),
             0.14, 0.40, silver, vertices=16, rotation=(0, math.pi / 2, 0))
    beam("Comms mast | dish feed arm", (x + 0.48, y - 0.05, 5.52),
         (x + 0.93, y - 0.05, 5.52), 0.035, graphite)
    cylinder("Comms mast | whip antenna", (x - 0.6, y, 7.15),
             0.025, 1.5, yellow, vertices=8)
    # Crosswind sensor and a four-cup anemometer.
    beam("Weather mast | cross arm", (x - 0.45, y, 7.05),
         (x + 0.45, y, 7.05), 0.035, silver)
    for i in range(4):
        angle = math.tau * i / 4
        sphere(f"Weather station | wind cup {i+1}",
               (x + 0.36 * math.cos(angle), y + 0.36 * math.sin(angle), 7.32),
               (0.12, 0.12, 0.10), ivory, 10, 6)
    box("Weather station | radiation shield", (x - 0.48, y, 6.2),
        (0.35, 0.30, 0.44), white, 0.035)


def water_system(center):
    x, y = center
    ground = 0.93
    for i, (xx, radius, height, m) in enumerate((
            (x, 0.78, 2.55, white), (x + 1.72, 0.54, 1.85, blue_tank))):
        cylinder(f"Rainwater storage | tank {i+1}",
                 (xx, y, ground + height / 2), radius, height, m,
                 vertices=32, bevel=0.07)
        cylinder(f"Rainwater storage | tank {i+1} top", (xx, y, ground + height),
                 radius * 0.86, 0.15, silver, vertices=32, bevel=0.025)
        for dz in (0.34, height * 0.48, height * 0.82):
            tor = bpy.ops.mesh.primitive_torus_add(major_radius=radius * 1.005,
                                                   minor_radius=0.035,
                                                   major_segments=24,
                                                   minor_segments=6,
                                                   location=(xx, y, ground + dz))
            obj = bpy.context.object
            obj.name = f"Rainwater storage | tank {i+1} reinforcing band"
            put_material(obj, silver)
    cylinder("Water system | filter canister", (x - 1.35, y - 0.48, ground + 0.86),
             0.23, 1.55, teal_frame, vertices=16, bevel=0.025)
    for z in (ground + 0.38, ground + 1.42):
        curve_tube("Water system | distribution pipe",
                   [(x - 1.35, y - 0.48, z), (x - 0.88, y - 0.48, z),
                    (x - 0.78, y - 0.48, z + 0.18),
                    (x, y - 0.48, z + 0.18),
                    (x + 1.72, y - 0.48, z + 0.18)], 0.06, silver)
    box("Water system | pump control", (x - 2.05, y - 0.38, ground + 0.75),
        (0.56, 0.42, 1.15), ivory, 0.04)
    box("Water system | status panel", (x - 2.05, y - 0.62, ground + 0.94),
        (0.34, 0.025, 0.28), mint, 0.015)


def path_tiles(points, width=0.95):
    for idx, (a, b) in enumerate(zip(points, points[1:])):
        start, end = Vector(a), Vector(b)
        delta = end - start
        length = delta.length
        angle = math.atan2(delta.y, delta.x)
        count = max(1, int(length / 0.72))
        for j in range(count):
            t = (j + 0.5) / count
            pos = start.lerp(end, t)
            box(f"Walkway | paver {idx}-{j}", (pos.x, pos.y, 0.995),
                (length / count - 0.06, width, 0.12),
                paver_a if (idx + j) % 2 else paver_b, 0.045,
                rotation=(0, 0, angle))


def create_site():
    clear_scene()
    # Core finishes.
    global foundation, concrete, silver, graphite, ivory, white, yellow
    global red_orange, glass_blue, deep_glass, greenhouse_glass, teal_frame
    global mint, solar_blue, solar_grid, tire, suit_orange, straw, leaf_stem
    global greens, gold, blue_tank, paver_a, paver_b
    foundation = material("Basalt composite plinth", (0.055, 0.075, 0.09), 0.55, 0.38)
    concrete = material("Warm concrete", (0.53, 0.50, 0.43), 0.08, 0.84)
    paver_a = material("Walkway sandstone", (0.72, 0.52, 0.31), 0.02, 0.84)
    paver_b = material("Walkway light aggregate", (0.84, 0.68, 0.45), 0.02, 0.84)
    silver = material("Brushed aluminium", (0.47, 0.57, 0.62), 0.72, 0.31)
    graphite = material("Charcoal graphite", (0.035, 0.065, 0.08), 0.32, 0.5)
    ivory = material("Warm ivory", (0.90, 0.84, 0.69), 0.03, 0.63)
    white = material("Solar white composite", (0.78, 0.80, 0.76), 0.12, 0.42)
    yellow = material("Habitat yellow", (0.94, 0.56, 0.10), 0.12, 0.48)
    red_orange = material("Mission orange", (0.78, 0.17, 0.075), 0.14, 0.48)
    glass_blue = material("Cool blue glazing", (0.12, 0.39, 0.50), 0.20, 0.22, 0.82)
    deep_glass = material("Deep aquaponic water", (0.018, 0.20, 0.25), 0.15, 0.20, 0.92)
    greenhouse_glass = material("BioHabitat polycarbonate", (0.40, 0.76, 0.75),
                                0.10, 0.24, 0.25)
    teal_frame = material("Greenhouse teal frames", (0.045, 0.25, 0.29), 0.62, 0.36)
    mint = material("BioHabitat mint lettering", (0.40, 0.91, 0.75), 0.18, 0.34,
                    emission=(0.16, 0.55, 0.39), emission_strength=0.22)
    solar_blue = material("Blue-black photovoltaic glass", (0.018, 0.065, 0.16),
                          0.66, 0.24)
    solar_grid = material("Solar cell silver busbars", (0.55, 0.72, 0.78), 0.8, 0.25)
    tire = material("Dusty rubber", (0.042, 0.048, 0.05), 0.02, 0.88)
    suit_orange = material("EVA training suit", (0.92, 0.22, 0.065), 0.04, 0.64)
    straw = material("Cactus spines", (0.82, 0.71, 0.48), 0.0, 0.84)
    leaf_stem = material("Hydroponic stems", (0.12, 0.34, 0.17), 0.0, 0.78)
    greens = [material("Leaf green", (0.10, 0.42, 0.20), 0.0, 0.78),
              material("Leaf lime", (0.31, 0.56, 0.12), 0.0, 0.78),
              material("Leaf dark green", (0.045, 0.25, 0.12), 0.0, 0.80)]
    gold = material("Fish orange", (0.98, 0.40, 0.08), 0.03, 0.48)
    blue_tank = material("Reused water tank blue", (0.15, 0.38, 0.48), 0.17, 0.53)
    boulder_mats = [material("Basalt brown", (0.19, 0.13, 0.10), 0.04, 0.92),
                    material("Rust stone", (0.36, 0.16, 0.085), 0.0, 0.95),
                    material("Dark lava rock", (0.12, 0.105, 0.09), 0.06, 0.94)]
    dry_green = material("Caatinga cactus", (0.13, 0.31, 0.19), 0.0, 0.82)
    brush_mats = [material("Drought shrub olive", (0.29, 0.31, 0.14), 0.0, 0.9),
                  material("Drought shrub sage", (0.40, 0.40, 0.23), 0.0, 0.9)]
    soil_img = regolith_texture()
    soil = ground_material(soil_img)

    # A museum-quality dark cutaway plinth, lightly chamfered all around.
    box("Diorama | machined basalt lower plinth", (0, 0, 0.39), (40, 30, 0.78),
        foundation, 0.34)
    box("Diorama | brass hairline", (0, 0, 0.798), (39.35, 29.35, 0.08),
        yellow, 0.10)
    box("Diorama | edge guard", (0, 0, 0.84), (39.0, 29.0, 0.09),
        graphite, 0.09)
    terrain_surface(soil)
    # Low foundation pad for the operating compound.
    box("Station yard | low concrete apron", (-1.4, 0.5, 0.92),
        (22.4, 12.5, 0.20), concrete, 0.30)

    # Three linked working modules clustered around the real station footprint.
    lab = module("MarsLab", (-7.9, 1.45), (4.6, 4.4), 2.75,
                 yellow, red_orange, silver, "MARS LAB")
    habitat = module("Crew habitat", (-1.8, 1.10), (7.2, 5.6), 3.15,
                     ivory, yellow, graphite, "HABITAT MARTE")
    ops = module("Operations module", (5.2, 1.65), (4.4, 4.35), 2.8,
                 white, red_orange, silver, "OPERATIONS")

    # Short glazed passage between the crew space and MarsLab.
    box("Link passage | lower deck", (-5.05, 0.15, 1.27), (1.85, 2.45, 0.28),
        silver, 0.05)
    box("Link passage | insulated walls", (-5.05, 0.15, 2.15),
        (1.75, 2.28, 1.48), glass_blue, 0.08)
    box("Link passage | roof", (-5.05, 0.15, 2.94), (1.98, 2.48, 0.18),
        white, 0.045)
    for xx in (-5.78, -4.32):
        box("Link passage | frame mullion", (xx, 0.15, 2.15),
            (0.10, 2.38, 1.61), teal_frame, 0.02)

    # A rounded outer airlock vestibule projects from the main entry.
    front = habitat["front"]
    hx = habitat["door_x"]
    cylinder("Crew habitat | cylindrical airlock shell",
             (hx, front - 0.52, 2.17), 0.93, 1.28, red_orange,
             vertices=32, rotation=(math.pi / 2, 0, 0), bevel=0.04)
    cylinder("Crew habitat | airlock outer ring",
             (hx, front - 1.18, 2.17), 0.79, 0.08, yellow,
             vertices=32, rotation=(math.pi / 2, 0, 0), bevel=0.025)
    cylinder("Crew habitat | airlock porthole",
             (hx, front - 1.235, 2.17), 0.54, 0.04, deep_glass,
             vertices=32, rotation=(math.pi / 2, 0, 0), bevel=0.015)
    for i in range(8):
        angle = i * math.tau / 8
        sphere(f"Crew habitat | airlock fastener {i+1}",
               (hx + 0.68 * math.cos(angle), front - 1.285,
                2.17 + 0.68 * math.sin(angle)), (0.035, 0.025, 0.035), ivory, 8, 5)
    # Entry canopy and visible status lamp.
    box("Crew habitat | entrance canopy", (hx, front - 0.78, 3.62),
        (2.15, 1.25, 0.15), yellow, 0.06)
    box("Crew habitat | entrance beacon", (hx, front - 0.90, 3.76),
        (0.32, 0.12, 0.08), mint, 0.025)

    # BioHabitat greenhouse at west end; its aqua shell keeps crops visible.
    greenhouse((-12.2, 1.2))
    # Rain capture gutters and downpipes on the module roofs.
    for info, mat_obj in ((habitat, habitat), (lab, lab), (ops, ops)):
        x, y, w, d, h, z0 = (mat_obj[k] for k in ("x", "y", "w", "d", "h", "z0"))
        gutter_z = z0 + 0.32 + h + 0.23
        edge_y = y - d * 0.50 - 0.13
        curve_tube(f"{info} | rain gutter", [
            (x - w * 0.48, edge_y, gutter_z), (x + w * 0.48, edge_y, gutter_z)],
            0.055, silver)
        for xx in (x - w * 0.44, x + w * 0.44):
            curve_tube(f"{info} | downpipe", [
                (xx, edge_y, gutter_z), (xx, edge_y, 1.75),
                (xx + (0.32 if xx > x else -0.32), edge_y - 0.1, 1.18)],
                0.05, silver)

    # Rainwater tanks and reuse plumbing beside the service module.
    water_system((-8.2, 5.4))

    # Solar field: four tilted arrays with fine busbars and real supports.
    for row in range(2):
        for col in range(2):
            xx = 9.0 + col * 2.85
            yy = -7.5 + row * 2.15
            top_z = 2.12 + row * 0.02
            solar_panel(f"Solar field | panel {row*2+col+1}",
                        (xx, yy, top_z), tilt=0.34)
    box("Solar field | inverter cabinet", (8.15, -4.5, 1.63),
        (0.82, 0.66, 1.30), white, 0.07)
    box("Solar field | inverter status", (8.15, -4.85, 1.79),
        (0.45, 0.025, 0.22), mint, 0.015)
    for idx in range(3):
        box(f"Solar field | cable duct {idx+1}", (8.25 + idx*2.5, -4.08, 1.07),
            (2.0, 0.12, 0.13), graphite, 0.04)

    # Communications and weather instrumentation.
    comms_mast((15.2, 5.3))
    cylinder("Mast | concrete footing", (15.2, 5.3, 1.00), 0.72, 0.24,
             concrete, vertices=24, bevel=0.04)
    box("Mast | equipment sign", (15.2, 4.75, 2.25),
        (1.55, 0.11, 0.48), graphite, 0.025)
    text_mesh("Mast | sign", "COMMS / WX", (15.2, 4.675, 2.25),
              0.20, ivory, extrude=0.002)

    # Small Brazilian flag, the only national marker in the compound.
    beam("Flag | pole", (13.7, -4.4, 1.0), (13.7, -4.4, 5.25), 0.045, silver)
    box("Flag | green field", (14.45, -4.4, 4.65), (1.45, 0.035, 0.85),
        material("Flag green", (0.03, 0.42, 0.20), 0.0, 0.78), 0.01)
    # A gold lozenge and blue globe on the cloth face.
    diamond = box("Flag | gold lozenge", (14.45, -4.428, 4.65),
                  (0.87, 0.025, 0.61), yellow, 0.01,
                  rotation=(0, 0, math.pi / 4))
    sphere("Flag | blue globe", (14.45, -4.455, 4.65),
           (0.22, 0.04, 0.22), solar_blue, 16, 10)

    # Gridded paver path from the entry across the compound.
    path_tiles([(-0.2, -2.7), (-0.2, -4.7), (-0.1, -6.0),
                (-2.1, -7.1), (-5.6, -6.9), (-8.1, -4.2),
                (-11.5, -2.8)], width=1.15)
    path_tiles([(1.8, -3.0), (3.1, -5.7), (5.8, -6.2),
                (8.0, -5.5), (8.7, -4.3)], width=0.92)
    path_tiles([(-1.2, -1.8), (-3.1, -3.3), (-5.2, -4.0)], width=0.80)

    # Field rover parked at the open entrance, turned toward the trail.
    utility_rover((2.2, -9.4))

    # Two analog-astronaut scale figures anchor the human scale.
    astronaut("Analog astronaut A", (-1.75, -3.85, 1.00), facing=-1)
    astronaut("Analog astronaut B", (-4.15, -5.35, 1.00), facing=1)

    # Fenced research plot, intentionally open at the south access road.
    for side, x in (("west", -17.8), ("east", 17.8)):
        for i in range(8):
            yy = -3.0 + i * 2.2
            cylinder(f"Perimeter fence | {side} post {i+1}",
                     (x, yy, 1.45), 0.065, 1.18, silver, vertices=10, bevel=0.01)
        for z in (1.18, 1.53, 1.84):
            curve_tube(f"Perimeter fence | {side} rail {z}",
                       [(x, -3.1, z), (x, 12.5, z)], 0.025, graphite)
    for i in range(15):
        xx = -17.8 + i * 2.55
        if -3.2 < xx < 6.2:
            continue
        cylinder(f"Perimeter fence | north post {i+1}",
                 (xx, 12.2, 1.45), 0.065, 1.18, silver, vertices=10, bevel=0.01)
    for z in (1.18, 1.53, 1.84):
        curve_tube(f"Perimeter fence | north rail {z}",
                   [(-17.8, 12.2, z), (-3.3, 12.2, z)], 0.025, graphite)
        curve_tube(f"Perimeter fence | north rail east {z}",
                   [(6.4, 12.2, z), (17.8, 12.2, z)], 0.025, graphite)

    # Caatinga xeric plants and dark basalt outcrops around the compound edge.
    plant_positions = [(-17.0, -10.5), (-15.8, -7.9), (-17.0, -0.1),
                       (-16.3, 8.6), (-13.9, 10.0), (-10.4, 10.9),
                       (-6.4, 10.8), (-2.5, 10.9), (2.3, 10.5),
                       (6.9, 10.8), (10.4, 9.7), (13.5, 10.2),
                       (16.8, 9.4), (17.0, 2.0), (16.6, -2.5),
                       (15.9, -9.3), (7.1, -11.6), (-7.3, -11.4),
                       (-13.4, -9.4), (11.5, 5.2)]
    for i, (x, y) in enumerate(plant_positions):
        if i % 3 == 0:
            xeric_cactus(f"Mandacaru / xique-xique {i+1}", (x, y, 0.95),
                         random.uniform(1.15, 2.1), dry_green)
        else:
            shrub_mat = brush_mats[i % 2]
            for j in range(4):
                dx, dy = random.uniform(-0.55, 0.55), random.uniform(-0.5, 0.5)
                sphere(f"Caatinga thorn scrub {i+1}-{j+1}",
                       (x + dx, y + dy, 1.18 + random.uniform(0, 0.20)),
                       (random.uniform(0.22, 0.48), random.uniform(0.18, 0.36),
                        random.uniform(0.18, 0.35)), shrub_mat, 10, 6)
    for i, (x, y, s) in enumerate(((-18.0, 7.2, 1.5), (-15.1, 12.4, 1.2),
                                    (-11.1, 12.1, 1.0), (4.4, 12.3, 1.3),
                                    (8.8, 12.1, 0.9), (17.9, 8.1, 1.55),
                                    (18.0, -10.2, 1.2), (-18.0, -11.8, 1.25),
                                    (6.3, -12.5, 0.9), (-7.5, 12.0, 0.8))):
        boulder(f"Basalt outcrop {i+1}", (x, y, 0.94 + s * 0.30),
                (s, s * 0.72, s * 0.52), boulder_mats[i % len(boulder_mats)])

    # Geological sample markers and a small meteorology placard.
    for i, x in enumerate((-14.4, -9.8, 14.8)):
        cylinder(f"Sample station | marker {i+1}", (x, -8.8, 1.08),
                 0.24, 0.20, yellow, vertices=16, bevel=0.03)
        text_mesh(f"Sample station | id {i+1}", f"S-{i+1}",
                  (x, -8.99, 1.10), 0.14, graphite, extrude=0.001)

    # Exhibit plaque on the front vertical face of the plinth.
    box("Plinth | engraved identity plaque", (0, -15.06, 0.42),
        (13.6, 0.11, 0.46), graphite, 0.035)
    text_mesh("Plinth | title", "HABITAT MARTE  /  CAICARA DO RIO DO VENTO",
              (0, -15.135, 0.53), 0.31, ivory, extrude=0.002)
    text_mesh("Plinth | subtitle", "RIO GRANDE DO NORTE  •  BRAZIL  •  VISUAL STUDY",
              (0, -15.135, 0.29), 0.18, mint, extrude=0.001)




def realistic_module(name, center, footprint, height, wall_mat, trim_mat,
                     ground=0.96, front_y=None):
    """Quiet, field-buildable insulated module; Blender-native Z-up."""
    x, y = center
    w, d = footprint
    zbase = ground
    if front_y is None:
        front_y = y - d / 2
    box(f"{name} | shallow concrete footing", (x, y, zbase + 0.12),
        (w + 0.16, d + 0.16, 0.22), concrete, 0.035)
    box(f"{name} | insulated sandwich-panel shell",
        (x, y, zbase + 0.22 + height / 2), (w, d, height),
        wall_mat, 0.075)
    box(f"{name} | roof edge", (x, y, zbase + 0.22 + height + 0.035),
        (w + 0.04, d + 0.04, 0.07), roof_mat, 0.025)

    # Narrow, flush corner trims and realistic divided glazing.
    for side in (-1, 1):
        box(f"{name} | corner extrusion",
            (x + side * (w / 2 - 0.035), front_y - 0.015,
             zbase + 0.22 + height / 2),
            (0.07, 0.035, height - 0.06), trim_mat, 0.012)
    for index, xx in enumerate((x - w * 0.23, x + w * 0.12)):
        box(f"{name} | window gasket {index+1}",
            (xx, front_y - 0.028, zbase + 1.78),
            (1.42, 0.08, 0.82), graphite, 0.035)
        box(f"{name} | insulated glazing {index+1}",
            (xx, front_y - 0.075, zbase + 1.78),
            (1.29, 0.022, 0.69), window_mat, 0.015)
        box(f"{name} | window mullion {index+1}",
            (xx, front_y - 0.09, zbase + 1.78),
            (0.035, 0.018, 0.65), silver, 0.006)

    door_x = x + w * 0.34
    box(f"{name} | door frame", (door_x, front_y - 0.035, zbase + 1.34),
        (1.05, 0.09, 2.25), trim_mat, 0.025)
    box(f"{name} | insulated external door",
        (door_x, front_y - 0.09, zbase + 1.34),
        (0.90, 0.065, 2.12), door_mat, 0.025)
    box(f"{name} | sill", (door_x, front_y - 0.48, zbase + 0.13),
        (1.25, 0.82, 0.12), concrete, 0.025)

    # Passive rain collection and modest rooftop ventilation equipment.
    curve_tube(f"{name} | roof gutter",
        [(x - w * 0.46, front_y - 0.06, zbase + 0.27 + height),
         (x + w * 0.46, front_y - 0.06, zbase + 0.27 + height)],
        0.025, silver)
    for side in (-1, 1):
        xx = x + side * w * 0.44
        curve_tube(f"{name} | downpipe",
            [(xx, front_y - 0.06, zbase + height + 0.2),
             (xx, front_y - 0.06, zbase + 0.58),
             (xx + side * 0.18, front_y - 0.10, zbase + 0.26)],
            0.025, silver)
    hvac_x = x - w * 0.27
    box(f"{name} | packaged HVAC condenser",
        (hvac_x, y + d * 0.22, zbase + height + 0.30),
        (1.15, 0.78, 0.42), hvac_mat, 0.055)
    for i in range(7):
        xx = hvac_x - 0.40 + i * 0.13
        box(f"{name} | condenser grille {i+1}",
            (xx, y + d * 0.22 - 0.40, zbase + height + 0.30),
            (0.025, 0.025, 0.25), graphite, 0.008)
    return {"x": x, "y": y, "w": w, "d": d, "h": height,
            "front_y": front_y, "door_x": door_x, "ground": ground}


def greenhouse_field(center, ground=0.96):
    """Compact research greenhouse with glazing, crop rows and service aisle."""
    x, y = center
    width, length = 6.0, 7.8
    z0 = ground
    box("Greenhouse | concrete perimeter curb", (x, y, z0 + 0.11),
        (width + 0.22, length + 0.22, 0.20), concrete, 0.035)
    box("Greenhouse | floor slab", (x, y, z0 + 0.22),
        (width, length, 0.06), floor_mat, 0.018)

    # Translucent polycarbonate panels are carried by a galvanized hoop frame.
    arch_w, arch_h = width / 2, 2.45
    for station in range(7):
        yy = y - length * 0.48 + station * length * 0.16
        pts = []
        for i in range(25):
            theta = math.pi * i / 24
            pts.append((x + (arch_w - 0.08) * math.cos(theta), yy,
                        z0 + 0.26 + arch_h * math.sin(theta)))
        curve_tube(f"Greenhouse | galvanized hoop {station+1}",
                   pts, 0.035, silver)
    for side in (-1, 1):
        xx = x + side * (arch_w - 0.06)
        curve_tube(f"Greenhouse | lower longitudinal rail {side}",
                   [(xx, y - length / 2, z0 + 0.72),
                    (xx, y + length / 2, z0 + 0.72)], 0.025, silver)
    # A continuous arched polycarbonate envelope follows the hoop frame.
    cross_steps, station_steps = 24, 6
    shell_verts, shell_faces = [], []
    for station in range(station_steps + 1):
        yy = y - length / 2 + length * station / station_steps
        for cross in range(cross_steps + 1):
            theta = math.pi * cross / cross_steps
            shell_verts.append((x + (arch_w - 0.035) * math.cos(theta),
                                yy,
                                z0 + 0.27 + (arch_h - 0.015) * math.sin(theta)))
    for station in range(station_steps):
        for cross in range(cross_steps):
            a = station * (cross_steps + 1) + cross
            b = a + 1
            d = (station + 1) * (cross_steps + 1) + cross
            c = d + 1
            # Reverse the sweep order so the shell normals face outward. The
            # original winding pointed into the crop bay; renderers that cull
            # back faces then dropped the glazing in exterior views.
            shell_faces.append((d, c, b, a))
    shell_mesh = bpy.data.meshes.new("Continuous arched polycarbonate shell")
    shell_mesh.from_pydata(shell_verts, [], shell_faces)
    shell_mesh.update()
    shell = bpy.data.objects.new("Greenhouse | continuous polycarbonate shell", shell_mesh)
    bpy.context.collection.objects.link(shell)
    put_material(shell, greenhouse_glass)
    for face in shell_mesh.polygons:
        face.use_smooth = True

    # Close the low side gaps below the arch spring line. The sheets overlap
    # the concrete curb and meet the longitudinal shell edges for a sealed
    # envelope rather than an open-bottom canopy.
    side_x = arch_w - 0.035
    for side, label in ((-1, "west"), (1, "east")):
        outer_x = x + side * (side_x + 0.006)
        side_mesh = bpy.data.meshes.new(f"Greenhouse {label} sill glazing")
        side_vertices = [
            (outer_x, y - length / 2, z0 + 0.025),
            (outer_x, y + length / 2, z0 + 0.025),
            (outer_x, y + length / 2, z0 + 0.27),
            (outer_x, y - length / 2, z0 + 0.27),
        ]
        side_face = (0, 1, 2, 3) if side > 0 else (3, 2, 1, 0)
        side_mesh.from_pydata(side_vertices, [], [side_face])
        side_mesh.update()
        side_panel = bpy.data.objects.new(
            f"Greenhouse | sealed {label} lower glazing", side_mesh)
        bpy.context.collection.objects.link(side_panel)
        put_material(side_panel, greenhouse_glass)

    # Transparent end walls close the rear and the arch above/around the
    # glazed double entry. The door leaves sit just outside the front panel,
    # forming a closed, double-glazed pressure transition.
    for end_y, label in ((y - length / 2 - 0.012, "front"),
                         (y + length / 2 + 0.012, "rear")):
        profile = [
            (x + side_x, end_y, z0 + 0.025),
            (x + side_x, end_y, z0 + 0.27),
        ]
        profile.extend(
            (x + side_x * math.cos(math.pi * i / cross_steps),
             end_y,
             z0 + 0.27 + (arch_h - 0.015) * math.sin(math.pi * i / cross_steps))
            for i in range(1, cross_steps)
        )
        profile.extend([
            (x - side_x, end_y, z0 + 0.27),
            (x - side_x, end_y, z0 + 0.025),
        ])
        center = (x, end_y, z0 + 1.47)
        end_vertices = profile + [center]
        center_index = len(profile)
        end_faces = [
            (center_index, i, (i + 1) % len(profile))
            for i in range(len(profile))
        ]
        if label == "rear":
            end_faces = [tuple(reversed(face)) for face in end_faces]
        end_mesh = bpy.data.meshes.new(f"Greenhouse {label} end glazing")
        end_mesh.from_pydata(end_vertices, [], end_faces)
        end_mesh.update()
        end_panel = bpy.data.objects.new(
            f"Greenhouse | sealed {label} end glazing", end_mesh)
        bpy.context.collection.objects.link(end_panel)
        put_material(end_panel, greenhouse_glass)

    front = y - length / 2 - 0.025
    for xx in (x - 0.53, x + 0.53):
        box("Greenhouse | entrance jamb", (xx, front, z0 + 1.23),
            (0.08, 0.12, 2.18), silver, 0.012)
    # The entry remains a glazed, framed threshold so the end-on view reads as
    # a greenhouse instead of a dark opaque panel. Two narrow leaves preserve
    # a plausible service-door layout and leave the crop aisle visible.
    for side in (-1, 1):
        leaf_x = x + side * 0.235
        box(f"Greenhouse | glazed entry leaf {side}",
            (leaf_x, front - 0.025, z0 + 1.19),
            (0.43, 0.026, 1.88), greenhouse_door_glass, 0.006)
        for edge in (-1, 1):
            box(f"Greenhouse | entry leaf stile {side}-{edge}",
                (leaf_x + edge * 0.205, front - 0.048, z0 + 1.19),
                (0.026, 0.035, 1.94), silver, 0.005)
        for rail_z in (0.25, 1.12):
            box(f"Greenhouse | entry leaf rail {side}-{rail_z}",
                (leaf_x, front - 0.048, z0 + rail_z),
                (0.41, 0.035, 0.026), silver, 0.005)
    box("Greenhouse | entry head", (x, front - 0.025, z0 + 2.30),
        (1.14, 0.12, 0.08), silver, 0.012)

    # Three raised growing benches with drip channels and restrained crop forms.
    for row, xx in enumerate((x - 1.65, x, x + 1.65)):
        for side in (-1, 1):
            px = xx + side * 0.33
            for yy in (y - 2.65, y + 2.35):
                beam(f"Crop bench {row+1} | leg", (px, yy, z0 + 0.25),
                     (px, yy, z0 + 0.95), 0.025, dark_metal)
        box(f"Crop bench {row+1} | insulated trough",
            (xx, y - 0.05, z0 + 0.98), (0.78, 5.35, 0.18),
            trough_mat, 0.035)
        box(f"Crop bench {row+1} | nutrient channel",
            (xx, y - 0.05, z0 + 1.085), (0.58, 5.10, 0.035),
            water_mat, 0.012)
        for plant in range(11):
            py = y - 2.35 + plant * 0.45
            sphere(f"Greenhouse | crop canopy {row+1}-{plant+1}",
                   (xx + random.uniform(-0.08, 0.08), py, z0 + 1.30),
                   (0.20, 0.24, 0.15),
                   crop_mats[plant % len(crop_mats)], 14, 8)
    box("Greenhouse | service manifold cabinet",
        (x + 2.52, y + 2.95, z0 + 0.92), (0.65, 0.55, 1.15),
        utility_white, 0.045)
    return {"x": x, "y": y, "width": width, "length": length}


def pv_module(name, center, tilt=math.radians(10.0)):
    """One full-size framed silicon PV module on a low fixed rack."""
    x, y, z = center
    width, depth = 1.82, 1.08
    rot = (tilt, 0.0, 0.0)
    box(f"{name} | aluminium perimeter frame", (x, y, z),
        (width, depth, 0.055), silver, 0.025, rot)
    box(f"{name} | tempered PV laminate", (x, y, z + 0.034),
        (width - 0.075, depth - 0.075, 0.016), solar_blue, 0.008, rot)
    for col in range(1, 6):
        xx = x - width / 2 + width * col / 6
        box(f"{name} | cell busbar {col}", (xx, y, z + 0.046),
            (0.009, depth - 0.09, 0.008), solar_grid, 0.002, rot)
    for row in (1, 2):
        yy = y - depth / 2 + depth * row / 3
        box(f"{name} | cell division {row}", (x, yy, z + 0.046),
            (width - 0.09, 0.009, 0.008), solar_grid, 0.002, rot)
    for xx in (x - width * 0.35, x + width * 0.35):
        beam(f"{name} | rear rail",
             (xx, y - depth * 0.38, z - 0.05),
             (xx, y + depth * 0.38, z + depth * math.sin(tilt) - 0.05),
             0.022, dark_metal, 8)
        beam(f"{name} | front leg", (xx, y - depth * 0.38, 1.02),
             (xx, y - depth * 0.38, z - 0.03), 0.026, dark_metal, 8)
        rear_z = z + depth * math.sin(tilt) - 0.03
        beam(f"{name} | rear leg", (xx, y + depth * 0.38, 1.02),
             (xx, y + depth * 0.38, rear_z), 0.026, dark_metal, 8)


def life_support_plant(center, ground=0.96):
    """Visual ECLSS skid: water treatment, air revitalization and thermal hardware."""
    x, y = center
    z = ground
    box("ECLSS | equipment skid", (x, y, z + 0.10),
        (7.2, 2.7, 0.18), concrete, 0.035)
    # Weather hood and modular equipment cabinets.
    for i, xx in enumerate((x - 2.35, x - 0.55, x + 1.25)):
        box(f"ECLSS | sealed service cabinet {i+1}",
            (xx, y, z + 1.00), (1.50, 1.55, 1.70),
            utility_white, 0.065)
        box(f"ECLSS | recessed ventilation face {i+1}",
            (xx, y - 0.79, z + 1.00), (0.80, 0.035, 0.66),
            dark_metal, 0.012)
        for vane in range(8):
            zz = z + 0.72 + vane * 0.08
            box(f"ECLSS | air grille {i+1}-{vane+1}",
                (xx, y - 0.82, zz), (0.68, 0.025, 0.018),
                silver, 0.004)
        box(f"ECLSS | inspection display {i+1}",
            (xx + 0.46, y - 0.81, z + 1.33), (0.18, 0.025, 0.22),
            status_glass, 0.008)
        for foot_x in (xx - 0.52, xx + 0.52):
            box(f"ECLSS | cabinet foot", (foot_x, y, z + 0.20),
                (0.10, 0.12, 0.25), dark_metal, 0.015)

    # Low pressure gas vessels for oxygen reserve and CO2 processing.
    for i, xx in enumerate((x + 2.55, x + 3.36)):
        cylinder(f"ECLSS | gas receiver {i+1}",
                 (xx, y + 0.10, z + 1.10), 0.32, 1.55,
                 tank_paint, vertices=32, bevel=0.035)
        cylinder(f"ECLSS | receiver head {i+1}",
                 (xx, y + 0.10, z + 1.91), 0.27, 0.12,
                 silver, vertices=32, bevel=0.02)
        cylinder(f"ECLSS | isolation valve {i+1}",
                 (xx, y + 0.10, z + 2.03), 0.07, 0.18,
                 brass_mat, vertices=12, bevel=0.01)
    # Two opaque potable/grey-water tanks with welded support bands.
    for i, xx in enumerate((x - 5.15, x - 4.05)):
        cylinder(f"Water train | vertical storage vessel {i+1}",
                 (xx, y + 0.05, z + 1.18), 0.48, 2.05,
                 tank_paint if i == 0 else water_mat,
                 vertices=40, bevel=0.035)
        for zz in (z + 0.48, z + 1.18, z + 1.88):
            cylinder(f"Water train | vessel band {i+1}",
                     (xx, y + 0.05, zz), 0.49, 0.055,
                     silver, vertices=40, bevel=0.008)
        cylinder(f"Water train | bolted service cap {i+1}",
                 (xx, y + 0.05, z + 2.23), 0.25, 0.10,
                 silver, vertices=24, bevel=0.015)

    # Process piping is kept low and grouped along the skid edge.
    for i, mat in enumerate((water_pipe_blue, grey_pipe, oxygen_pipe_red)):
        zz = z + 0.43 + i * 0.17
        curve_tube(f"ECLSS | service manifold {i+1}",
            [(x - 4.7, y - 1.04, zz), (x - 2.7, y - 1.04, zz),
             (x - 2.7, y - 0.93, zz + 0.25),
             (x - 1.3, y - 0.93, zz + 0.25),
             (x - 1.3, y - 0.93, zz),
             (x + 2.1, y - 0.93, zz)], 0.035, mat)
    # Plate heat exchanger / dry-cooler array, isolated from crew envelope.
    box("Thermal control | radiator rack", (x + 2.28, y + 1.42, z + 1.35),
        (2.15, 0.18, 1.35), dark_metal, 0.025)
    for vane in range(13):
        zz = z + 0.78 + vane * 0.095
        box(f"Thermal control | radiator tube {vane+1}",
            (x + 2.28, y + 1.30, zz), (1.90, 0.04, 0.026),
            silver, 0.008)
    beam("Thermal control | radiator support A",
         (x + 1.55, y + 1.48, z + 0.55),
         (x + 1.55, y + 1.48, z + 2.12), 0.026, dark_metal, 8)
    beam("Thermal control | radiator support B",
         (x + 3.02, y + 1.48, z + 0.55),
         (x + 3.02, y + 1.48, z + 2.12), 0.026, dark_metal, 8)


def create_realistic_site():
    """Engineering-study site, grounded and restrained rather than a display diorama."""
    clear_scene()
    global concrete, silver, graphite, ivory, white, yellow, red_orange
    global glass_blue, deep_glass, greenhouse_glass, solar_blue, solar_grid
    global tire, paver_a, paver_b, foundation, window_mat, roof_mat, wall_mat
    global door_mat, hvac_mat, utility_white, dark_metal, floor_mat, trough_mat
    global water_mat, tank_paint, brass_mat, status_glass, water_pipe_blue
    global grey_pipe, oxygen_pipe_red, crop_mats, greenhouse_door_glass

    concrete = material("Cast concrete and sealed yard", (0.42, 0.40, 0.36), 0.0, 0.92)
    silver = material("Galvanized steel and aluminium", (0.52, 0.55, 0.54), 0.62, 0.38)
    graphite = material("EPDM seals and graphite coating", (0.055, 0.062, 0.061), 0.05, 0.82)
    ivory = material("Weathered insulation cladding", (0.72, 0.69, 0.61), 0.02, 0.78)
    white = material("Powder coated equipment housing", (0.73, 0.75, 0.72), 0.12, 0.51)
    yellow = material("Sun-faded safety yellow", (0.70, 0.43, 0.13), 0.03, 0.72)
    red_orange = material("Door and service marking", (0.57, 0.23, 0.12), 0.03, 0.71)
    glass_blue = material("Neutral insulated glazing", (0.18, 0.24, 0.27), 0.24, 0.20, 0.78)
    deep_glass = material("Water sight glass", (0.075, 0.18, 0.19), 0.15, 0.22, 0.92)
    greenhouse_glass = material("Clear low-iron greenhouse polycarbonate",
                                (0.72, 0.86, 0.88), 0.0, 0.12, 0.10)
    greenhouse_door_glass = material("Clear greenhouse entry glazing",
                                     (0.72, 0.84, 0.86), 0.0, 0.14, 0.12)
    solar_blue = material("PV silicon laminate", (0.015, 0.028, 0.055), 0.58, 0.23)
    solar_grid = material("PV busbars", (0.42, 0.47, 0.51), 0.78, 0.28)
    tire = material("Rubber", (0.035, 0.038, 0.036), 0.0, 0.92)
    paver_a = material("Fine gravel", (0.34, 0.24, 0.17), 0.0, 0.98)
    paver_b = material("Aggregate flecks", (0.48, 0.34, 0.23), 0.0, 0.98)
    foundation = material("Site foundations", (0.34, 0.34, 0.31), 0.04, 0.9)
    window_mat = material("Low emissivity double glazing", (0.12, 0.18, 0.21), 0.15, 0.18, 0.82)
    roof_mat = material("Light reflective roof membrane", (0.62, 0.63, 0.60), 0.04, 0.70)
    wall_mat = ivory
    door_mat = material("Utility door enamel", (0.46, 0.25, 0.15), 0.06, 0.67)
    hvac_mat = material("HVAC galvanized casing", (0.56, 0.58, 0.56), 0.22, 0.56)
    utility_white = material("Service equipment enclosure", (0.68, 0.70, 0.67), 0.12, 0.57)
    dark_metal = material("Dark coated structural steel", (0.12, 0.14, 0.14), 0.47, 0.58)
    floor_mat = material("Greenhouse sealed floor", (0.35, 0.36, 0.33), 0.02, 0.85)
    trough_mat = material("Hydroponic trough polymer", (0.63, 0.65, 0.60), 0.02, 0.63)
    water_mat = material("Potable water equipment", (0.18, 0.31, 0.37), 0.12, 0.54)
    tank_paint = material("Opaque stainless process tanks", (0.60, 0.62, 0.59), 0.48, 0.37)
    brass_mat = material("Valve bronze", (0.45, 0.32, 0.13), 0.67, 0.35)
    status_glass = material("Equipment status lens", (0.10, 0.24, 0.21), 0.2, 0.2)
    water_pipe_blue = material("Service pipe | water", (0.13, 0.28, 0.36), 0.34, 0.48)
    grey_pipe = material("Service pipe | grey water", (0.31, 0.34, 0.32), 0.35, 0.52)
    oxygen_pipe_red = material("Service pipe | oxygen", (0.51, 0.22, 0.16), 0.25, 0.54)
    crop_mats = [material("Leaf crop | olive", (0.17, 0.27, 0.13), 0.0, 0.9),
                 material("Leaf crop | muted green", (0.25, 0.34, 0.17), 0.0, 0.9),
                 material("Leaf crop | dark green", (0.10, 0.20, 0.12), 0.0, 0.92)]
    soil = ground_material(regolith_texture())
    terrain_surface(soil)

    # A modest vehicle apron and compact service paths sit directly on the soil.
    box("Station yard | equipment and access apron", (-1.3, -0.3, 1.00),
        (22.6, 13.0, 0.12), concrete, 0.12)

    lab = realistic_module("Research laboratory", (-7.8, 0.6), (4.4, 3.8), 2.65,
                           ivory, yellow)
    habitat = realistic_module("Crew habitat", (-1.3, 0.6), (6.0, 4.0), 2.72,
                              ivory, yellow)
    operations = realistic_module("Operations module", (5.0, 0.6), (3.8, 3.8), 2.60,
                                 white, yellow)
    # A short insulated corridor keeps the modules functionally connected.
    box("Intermodule passage | floor", (-4.55, -0.25, 1.15),
        (2.05, 1.65, 0.20), concrete, 0.035)
    box("Intermodule passage | insulated body", (-4.55, -0.25, 2.00),
        (1.85, 1.42, 1.55), ivory, 0.06)
    box("Intermodule passage | roof", (-4.55, -0.25, 2.82),
        (1.98, 1.55, 0.10), roof_mat, 0.02)
    # Pressure transition vestibule and canopy, with a real external stair.
    hx, front = habitat["door_x"], habitat["front_y"]
    box("Crew entry | vestibule", (hx, front - 0.70, 1.78),
        (1.65, 1.08, 1.95), wall_mat, 0.10)
    box("Crew entry | airlock door", (hx, front - 1.25, 1.73),
        (0.83, 0.07, 2.03), door_mat, 0.035)
    for step in range(3):
        box(f"Crew entry | stair tread {step+1}",
            (hx, front - 1.12 - 0.28 * step, 1.03 + step * 0.10),
            (1.35, 0.35, 0.10), concrete, 0.02)
    box("Crew entry | rain and sun canopy",
        (hx, front - 0.82, 2.82), (1.95, 1.10, 0.12), roof_mat, 0.03)

    greenhouse_field((-13.6, 0.65))
    # Exterior ECLSS skid makes the closed-loop systems visible and locatable.
    life_support_plant((0.55, 6.3))
    # Low planted shade cloth / gravel work areas, not decorative paving.
    for path_i, (x, y, length) in enumerate(((-10.5, -5.7, 5.7), (-3.0, -5.7, 5.0),
                                            (4.4, -5.7, 4.6), (10.6, -3.0, 5.2))):
        box(f"Access route | compacted lateritic gravel {path_i+1}",
            (x + length / 2, y, 0.985), (length, 0.92, 0.035), paver_a, 0.015)

    # 12 × ~1.96 m² modules, 23.8 m² total collecting area, low fixed racks.
    # The 24 m² aggregate used by the Modelica system is a rounded study value.
    for row in range(2):
        for col in range(6):
            xx = 7.75 + col * 1.99
            yy = -9.2 + row * 1.46
            pv_module(f"Solar field | module {row*6+col+1:02d}",
                      (xx, yy, 2.07), tilt=math.radians(9.0))
    # Inverter / battery enclosure adjacent to the array edge.
    box("PV system | inverter and charge controller cabinet",
        (7.15, -5.5, 1.72), (1.05, 0.85, 1.40), utility_white, 0.06)
    box("PV system | lithium battery cabinet",
        (8.62, -5.5, 1.72), (1.30, 0.92, 1.40), utility_white, 0.06)
    for cabinet_x in (7.15, 8.62):
        for vane in range(5):
            box(f"PV system | ventilation slot {cabinet_x}-{vane}",
                (cabinet_x, -5.94, 1.40 + vane * 0.13),
                (0.52, 0.018, 0.022), graphite, 0.005)
    curve_tube("PV system | buried cable duct", [
        (7.6, -6.0, 1.02), (7.6, -4.95, 1.02), (4.0, -4.95, 1.02),
        (4.0, -0.75, 1.02)], 0.045, dark_metal)

    # Communications / met mast with credible instruments and a small reflector.
    mast_x, mast_y = 15.8, 4.2
    beam("Comms mast | sectional mast",
         (mast_x, mast_y, 0.98), (mast_x, mast_y, 7.4), 0.035, silver, 12)
    for dx, dy in ((-0.55, -0.42), (0.55, -0.42), (0.0, 0.56)):
        beam("Comms mast | guy support",
             (mast_x + dx, mast_y + dy, 1.03),
             (mast_x, mast_y, 4.6), 0.021, dark_metal, 8)
    beam("Weather instruments | cross arm",
         (mast_x - 0.52, mast_y, 6.6),
         (mast_x + 0.52, mast_y, 6.6), 0.018, silver, 8)
    for cup in range(3):
        angle = cup * math.tau / 3
        beam(f"Weather instruments | anemometer arm {cup+1}",
             (mast_x, mast_y, 6.83),
             (mast_x + 0.22 * math.cos(angle), mast_y + 0.22 * math.sin(angle), 6.83),
             0.012, silver, 8)
        sphere(f"Weather instruments | cup {cup+1}",
               (mast_x + 0.22 * math.cos(angle), mast_y + 0.22 * math.sin(angle), 6.83),
               (0.055, 0.055, 0.045), ivory, 10, 6)
    box("Weather instruments | radiation shield",
        (mast_x - 0.42, mast_y, 5.85), (0.21, 0.22, 0.32), white, 0.025)
    sphere("Communications | small point-to-point dish",
           (mast_x + 0.48, mast_y, 5.18), (0.49, 0.10, 0.43), white, 24, 16)
    beam("Communications | dish feed",
         (mast_x + 0.32, mast_y - 0.04, 5.18),
         (mast_x + 0.72, mast_y - 0.04, 5.18), 0.018, graphite, 8)

    # Sparse Caatinga vegetation and weathered rock at the compound perimeter.
    xeric = material("Xeric drought tolerant plant", (0.18, 0.25, 0.14), 0.0, 0.93)
    stone = material("Weathered local rock", (0.22, 0.16, 0.12), 0.0, 0.96)
    for i, (xx, yy) in enumerate(((-17.0,-9.8),(-15.2,-5.4),(-16.8,8.8),
                                  (-12.4,10.6),(-7.3,10.7),(-1.2,10.4),
                                  (4.0,10.8),(9.5,9.8),(15.6,9.4),
                                  (17.7,1.4),(16.0,-5.8),(13.4,-10.5),
                                  (-9.4,-10.8),(0.2,-11.4))):
        h = random.uniform(0.55, 1.25)
        cylinder(f"Caatinga | xeric stem {i+1}", (xx, yy, 0.97 + h/2),
                 0.10, h, xeric, vertices=10, bevel=0.025)
        for arm in (-1, 1):
            beam(f"Caatinga | branch {i+1}-{arm}",
                 (xx, yy, 0.97 + h*0.58),
                 (xx + arm*0.30, yy + random.uniform(-0.12,0.12), 0.97+h*0.74),
                 0.065, xeric, 8)
        if i % 2 == 0:
            sphere(f"Local stone | {i+1}",
                   (xx + 0.62, yy + 0.20, 1.10),
                   (0.42, 0.31, 0.21), stone, 12, 8)

    # No static prop vehicle or crew figures: the USD scene composes the
    # Summer Space School four-wheel skid rover, its power systems, and camera.



def point_camera(camera, target):
    direction = Vector(target) - camera.location
    camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def studio_setup():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 48
    scene.render.resolution_x = 1800
    scene.render.resolution_y = 1350
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    scene.render.resolution_percentage = 85
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes.get("Background")
    background.inputs["Color"].default_value = (0.22, 0.29, 0.42, 1.0)
    background.inputs["Strength"].default_value = 0.72
    scene.view_settings.view_transform = "AgX"

    # Keep presentation-only camera and softboxes out of the exported selection.
    camera_data = bpy.data.cameras.new("Presentation camera")
    camera = bpy.data.objects.new("Presentation camera", camera_data)
    bpy.context.collection.objects.link(camera)
    camera.location = (39, -50, 40)
    camera_data.type = "ORTHO"
    camera_data.ortho_scale = 51
    point_camera(camera, (0, 0, 3.8))
    scene.camera = camera

    def area(name, location, energy, size, color, target):
        data = bpy.data.lights.new(name, "AREA")
        obj = bpy.data.objects.new(name, data)
        bpy.context.collection.objects.link(obj)
        obj.location = location
        data.energy = energy
        data.shape = "DISK"
        data.size = size
        data.color = color
        point_camera(obj, target)

    area("Key | warm desert morning", (2, -30, 44), 9000, 24,
         (1.0, 0.77, 0.55), (0, 0, 0))
    area("Fill | cool sky", (-28, -3, 24), 5200, 20,
         (0.52, 0.74, 1.0), (0, 0, 2))
    area("Rim | late sun", (18, 23, 31), 9500, 19,
         (1.0, 0.48, 0.23), (0, 2, 1))

    scene.render.filepath = str(RENDER)
    scene.cycles.device = "CPU"
    # Leave the editable Blender file with the presentation camera selected.
    bpy.ops.object.select_all(action="DESELECT")
    camera.select_set(True)
    bpy.context.view_layer.objects.active = camera
    for screen in bpy.data.screens:
        for area_ in screen.areas:
            if area_.type == "VIEW_3D":
                area_.spaces.active.region_3d.view_distance = 46
                area_.spaces.active.region_3d.view_location = (0, 0, 3.5)
                area_.spaces.active.region_3d.view_rotation = camera.rotation_euler.to_quaternion()


def selectable_part(obj):
    """Return the reviewable top-level equipment group for a Blender object."""
    name = obj.name.lower()
    if name.startswith("caatinga ground") or name.startswith("caatinga |") or \
            name.startswith("local stone") or name.startswith("basalt outcrop"):
        return "terrain"
    if name.startswith("crew habitat") or name.startswith("crew entry"):
        return "crew_habitat"
    if name.startswith("research laboratory"):
        return "research_laboratory"
    if name.startswith("operations module"):
        return "operations_module"
    if name.startswith("greenhouse |") or name.startswith("crop bench"):
        return "greenhouse"
    if name.startswith("eclss |") or name.startswith("water train |") or \
            name.startswith("thermal control |"):
        return "life_support_plant"
    if name.startswith("solar field |") or name.startswith("pv system |"):
        return "solar_array"
    if name.startswith("comms mast |") or name.startswith("weather instruments |") or \
            name.startswith("communications |"):
        return "communications"
    return "site_infrastructure"


def create_selectable_part_collections():
    """Give major site systems stable, selectable asset boundaries."""
    groups = {}
    for obj in list(bpy.context.scene.objects):
        if obj.type not in {"MESH", "CURVE", "FONT"}:
            continue
        key = selectable_part(obj)
        collection = groups.get(key)
        if collection is None:
            collection = bpy.data.collections.new(f"HabitatMarte_{key}")
            bpy.context.scene.collection.children.link(collection)
            groups[key] = collection
        for old in list(obj.users_collection):
            old.objects.unlink(obj)
        collection.objects.link(obj)
    return groups


def export_glb():
    bpy.ops.object.select_all(action="DESELECT")
    for obj in bpy.context.scene.objects:
        if obj.type in {"MESH", "CURVE", "FONT"}:
            obj.select_set(True)
    mesh_obj = next((o for o in bpy.context.selected_objects if o.type == "MESH"), None)
    if mesh_obj:
        bpy.context.view_layer.objects.active = mesh_obj
    bpy.ops.object.convert(target="MESH")
    bpy.ops.export_scene.gltf(
        filepath=str(ASSET),
        export_format="GLB",
        export_yup=True,
        export_apply=True,
        export_cameras=False,
        export_lights=False,
        export_animations=False,
        export_materials="EXPORT",
        export_image_format="AUTO",
        use_selection=True,
    )
    groups = create_selectable_part_collections()
    PARTS.mkdir(parents=True, exist_ok=True)
    for key, collection in sorted(groups.items()):
        objects = [obj for obj in collection.objects if obj.type == "MESH"]
        if not objects:
            continue
        bpy.ops.object.select_all(action="DESELECT")
        for obj in objects:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = objects[0]
        bpy.ops.export_scene.gltf(
            filepath=str(PARTS / f"{key}.glb"),
            export_format="GLB",
            export_yup=True,
            export_apply=True,
            export_cameras=False,
            export_lights=False,
            export_animations=False,
            export_materials="EXPORT",
            export_image_format="AUTO",
            use_selection=True,
        )
        print(f"Selectable site part: {key} ({len(objects)} meshes)")
    bpy.ops.object.select_all(action="DESELECT")


def main():
    for directory in (ASSET.parent, PARTS, BLEND.parent, RENDER.parent):
        directory.mkdir(parents=True, exist_ok=True)
    create_realistic_site()
    studio_setup()
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND))
    export_glb()
    bpy.context.scene.render.filepath = str(RENDER)
    bpy.ops.render.render(write_still=True)
    print(f"Habitat Marte Blender source: {BLEND}")
    print(f"Habitat Marte LunCoSim asset: {ASSET}")
    print(f"Blender presentation render: {RENDER}")


if __name__ == "__main__":
    main()
